from celery import shared_task
from django.utils import timezone
from django.db import transaction
from django.core.cache import cache
from datetime import timedelta
import logging

from ..models import Feed, FeedSource
from ..services.feed_parser import FeedParser
from ..services.feed_validator import FeedValidator

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def update_feed(self, feed_id):
    """Mettre à jour un flux RSS spécifique"""
    try:
        with transaction.atomic():
            feed = Feed.objects.select_for_update().get(id=feed_id)
            
            # Vérifier si le flux doit être mis à jour
            if feed.next_fetch and feed.next_fetch > timezone.now():
                logger.info(f"Flux {feed.title} pas encore prêt pour mise à jour")
                return {
                    'status': 'skipped',
                    'reason': 'not_due_yet',
                    'next_fetch': feed.next_fetch
                }
            
            # Parser le flux
            parser = FeedParser()
            result = parser.parse_feed(
                feed.url,
                etag=feed.etag,
                last_modified=feed.last_modified
            )
            
            if result['status'] == 'not_modified':
                # Pas de nouvelles données
                feed.mark_as_fetched(success=True)
                logger.info(f"Flux {feed.title} - Pas de modifications")
                return {
                    'status': 'not_modified',
                    'articles_count': 0
                }
            
            elif result['status'] == 'success':
                # Mettre à jour les métadonnées du flux
                feed_metadata = result['feed_metadata']
                feed.title = feed_metadata.get('title', feed.title)
                feed.description = feed_metadata.get('description', feed.description)
                feed.language = feed_metadata.get('language', feed.language)
                feed.feed_type = feed_metadata.get('feed_type', feed.feed_type)
                feed.last_modified = result.get('last_modified')
                feed.etag = result.get('etag')
                
                # Marquer comme récupéré avec succès
                feed.mark_as_fetched(success=True)
                
                # TODO: Créer les articles dans l'app articles
                # articles_created = create_articles_from_feed(feed, result['articles'])
                
                logger.info(f"Flux {feed.title} mis à jour - {len(result['articles'])} articles")
                return {
                    'status': 'success',
                    'articles_count': len(result['articles']),
                    'feed_updated': True
                }
            
    except Feed.DoesNotExist:
        logger.error(f"Flux {feed_id} introuvable")
        return {'status': 'error', 'reason': 'feed_not_found'}
    
    except Exception as exc:
        logger.error(f"Erreur lors de la mise à jour du flux {feed_id}: {str(exc)}")
        
        # Marquer le flux comme en erreur
        try:
            feed = Feed.objects.get(id=feed_id)
            feed.mark_as_fetched(success=False, error_message=str(exc))
        except Feed.DoesNotExist:
            pass
        
        # Retry si possible
        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))
        
        return {'status': 'error', 'reason': 'max_retries_exceeded'}


@shared_task
def update_all_feeds():
    """Mettre à jour tous les flux RSS actifs"""
    try:
        # Récupérer tous les flux actifs qui doivent être mis à jour
        now = timezone.now()
        feeds_to_update = Feed.objects.filter(
            is_active=True,
            status__in=['active', 'pending'],
            next_fetch__lte=now
        ).values_list('id', flat=True)
        
        if not feeds_to_update:
            logger.info("Aucun flux à mettre à jour")
            return {'status': 'no_feeds_to_update', 'count': 0}
        
        # Lancer les tâches de mise à jour
        tasks = []
        for feed_id in feeds_to_update:
            task = update_feed.delay(feed_id)
            tasks.append(task)
        
        logger.info(f"Lancé {len(tasks)} tâches de mise à jour de flux")
        return {
            'status': 'tasks_launched',
            'count': len(tasks),
            'task_ids': [task.id for task in tasks]
        }
        
    except Exception as exc:
        logger.error(f"Erreur lors de la mise à jour des flux: {str(exc)}")
        return {'status': 'error', 'reason': str(exc)}


@shared_task
def validate_feed_url(feed_url):
    """Valider une URL de flux RSS"""
    try:
        validator = FeedValidator()
        feed_info = validator.validate_feed_url(feed_url)
        
        if feed_info:
            return {
                'status': 'valid',
                'feed_info': feed_info
            }
        else:
            return {
                'status': 'invalid',
                'reason': 'not_a_valid_feed'
            }
            
    except Exception as exc:
        logger.error(f"Erreur lors de la validation de {feed_url}: {str(exc)}")
        return {
            'status': 'error',
            'reason': str(exc)
        }


@shared_task
def discover_feed_urls(site_url):
    """Découvrir les URLs de flux RSS sur un site"""
    try:
        validator = FeedValidator()
        feed_urls = validator.discover_feed_url(site_url)
        
        return {
            'status': 'success',
            'feed_urls': feed_urls,
            'count': len(feed_urls)
        }
        
    except Exception as exc:
        logger.error(f"Erreur lors de la découverte de flux sur {site_url}: {str(exc)}")
        return {
            'status': 'error',
            'reason': str(exc)
        }


@shared_task
def cleanup_inactive_feeds():
    """Nettoyer les flux inactifs ou en erreur depuis trop longtemps"""
    try:
        # Flux en erreur depuis plus de 7 jours
        error_threshold = timezone.now() - timedelta(days=7)
        inactive_feeds = Feed.objects.filter(
            status='error',
            last_fetch__lt=error_threshold,
            error_count__gte=10
        )
        
        count = inactive_feeds.count()
        inactive_feeds.update(is_active=False)
        
        logger.info(f"Désactivé {count} flux inactifs")
        return {
            'status': 'success',
            'deactivated_count': count
        }
        
    except Exception as exc:
        logger.error(f"Erreur lors du nettoyage des flux: {str(exc)}")
        return {'status': 'error', 'reason': str(exc)}


@shared_task
def update_feed_statistics():
    """Mettre à jour les statistiques des flux"""
    try:
        from django.db.models import Count, Avg
        
        # Statistiques globales
        total_feeds = Feed.objects.count()
        active_feeds = Feed.objects.filter(is_active=True).count()
        error_feeds = Feed.objects.filter(status='error').count()
        
        # Statistiques par catégorie
        category_stats = Feed.objects.values('category__name').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Cache les statistiques
        stats = {
            'total_feeds': total_feeds,
            'active_feeds': active_feeds,
            'error_feeds': error_feeds,
            'category_stats': list(category_stats),
            'updated_at': timezone.now().isoformat()
        }
        
        cache.set('feed_statistics', stats, timeout=3600)  # 1 heure
        
        logger.info("Statistiques des flux mises à jour")
        return {
            'status': 'success',
            'stats': stats
        }
        
    except Exception as exc:
        logger.error(f"Erreur lors de la mise à jour des statistiques: {str(exc)}")
        return {'status': 'error', 'reason': str(exc)} 