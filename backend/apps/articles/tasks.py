import logging
from celery import shared_task
from django.db.models import Q, Count, Sum, Avg
from django.utils import timezone
from django.core.cache import cache
from datetime import timedelta
import json

from .models import (
    Article, ArticleContent, ArticleInteraction, 
    ArticleComment, ArticleShare, ArticleCollection
)
from apps.feeds.models import Feed, FeedCategory
from apps.collections.models import Collection

logger = logging.getLogger(__name__)


@shared_task(bind=True, name='articles.cleanup_old_articles')
def cleanup_old_articles(self, days_to_keep=365):
    """
    Nettoyer les anciens articles pour libérer de l'espace
    """
    try:
        cutoff_date = timezone.now() - timedelta(days=days_to_keep)
        
        # Articles à supprimer (plus anciens que la date limite)
        old_articles = Article.objects.filter(
            published_date__lt=cutoff_date,
            status__in=['archived', 'deleted']
        )
        
        count = old_articles.count()
        logger.info(f"Suppression de {count} anciens articles...")
        
        # Supprimer les articles et leurs contenus associés
        for article in old_articles.iterator():
            # Supprimer les interactions
            ArticleInteraction.objects.filter(article=article).delete()
            
            # Supprimer les commentaires
            ArticleComment.objects.filter(article=article).delete()
            
            # Supprimer les partages
            ArticleShare.objects.filter(article=article).delete()
            
            # Supprimer les associations avec les collections
            ArticleCollection.objects.filter(article=article).delete()
            
            # Supprimer les versions de contenu
            ArticleContent.objects.filter(article=article).delete()
            
            # Supprimer l'article
            article.delete()
        
        logger.info(f"Suppression terminée. {count} articles supprimés.")
        
        # Invalider le cache des statistiques
        cache.delete('article_stats_global')
        
        return f"Suppression terminée. {count} articles supprimés."
        
    except Exception as exc:
        logger.error(f"Erreur lors du nettoyage des articles: {exc}")
        raise self.retry(countdown=60, max_retries=3)


@shared_task(bind=True, name='articles.update_article_statistics')
def update_article_statistics(self):
    """
    Mettre à jour les statistiques globales des articles
    """
    try:
        logger.info("Mise à jour des statistiques des articles...")
        
        # Statistiques globales
        total_articles = Article.objects.count()
        total_words = Article.objects.aggregate(total=Sum('word_count'))['total'] or 0
        total_reading_time = Article.objects.aggregate(total=Sum('reading_time'))['total'] or 0
        average_reading_time = Article.objects.aggregate(avg=Avg('reading_time'))['avg'] or 0
        
        # Articles par statut
        articles_by_status = dict(Article.objects.values_list('status').annotate(count=Count('id')))
        
        # Articles par langue
        articles_by_language = dict(Article.objects.exclude(language__isnull=True).values_list('language').annotate(count=Count('id')))
        
        # Articles récents (7 derniers jours)
        recent_articles_count = Article.objects.filter(
            published_date__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        # Articles populaires (plus de 100 vues)
        popular_articles_count = Article.objects.filter(view_count__gt=100).count()
        
        # Top flux par nombre d'articles
        top_feeds = list(Article.objects.values('feed__title').annotate(
            count=Count('id')
        ).order_by('-count')[:10])
        
        # Top catégories par nombre d'articles
        top_categories = list(Article.objects.values('categories__name').annotate(
            count=Count('id')
        ).order_by('-count')[:10])
        
        # Tendances de lecture (30 derniers jours)
        reading_trends = []
        for i in range(30):
            date = timezone.now() - timedelta(days=i)
            count = Article.objects.filter(
                user_interactions__interaction_type='read',
                user_interactions__created_at__date=date.date()
            ).count()
            reading_trends.append({
                'date': date.date().isoformat(),
                'count': count
            })
        
        stats_data = {
            'total_articles': total_articles,
            'total_words': total_words,
            'total_reading_time': total_reading_time,
            'average_reading_time': round(average_reading_time, 1),
            'articles_by_status': articles_by_status,
            'articles_by_language': articles_by_language,
            'recent_articles_count': recent_articles_count,
            'popular_articles_count': popular_articles_count,
            'top_feeds': top_feeds,
            'top_categories': top_categories,
            'reading_trends': reading_trends,
            'last_updated': timezone.now().isoformat()
        }
        
        # Mettre en cache les statistiques
        cache.set('article_stats_global', stats_data, timeout=3600)  # 1 heure
        
        logger.info("Statistiques des articles mises à jour avec succès.")
        
        return f"Statistiques mises à jour: {total_articles} articles, {total_words} mots"
        
    except Exception as exc:
        logger.error(f"Erreur lors de la mise à jour des statistiques: {exc}")
        raise self.retry(countdown=300, max_retries=3)


@shared_task(bind=True, name='articles.cleanup_orphaned_content')
def cleanup_orphaned_content(self):
    """
    Nettoyer le contenu orphelin (versions de contenu sans article)
    """
    try:
        logger.info("Nettoyage du contenu orphelin...")
        
        # Contenu orphelin
        orphaned_content = ArticleContent.objects.filter(article__isnull=True)
        count = orphaned_content.count()
        
        if count > 0:
            orphaned_content.delete()
            logger.info(f"{count} versions de contenu orphelines supprimées.")
        else:
            logger.info("Aucun contenu orphelin trouvé.")
        
        return f"Nettoyage terminé. {count} éléments supprimés."
        
    except Exception as exc:
        logger.error(f"Erreur lors du nettoyage du contenu orphelin: {exc}")
        raise self.retry(countdown=300, max_retries=3)


@shared_task(bind=True, name='articles.optimize_article_database')
def optimize_article_database(self):
    """
    Optimiser la base de données des articles
    """
    try:
        logger.info("Optimisation de la base de données des articles...")
        
        # Mettre à jour les compteurs d'articles des flux
        feeds = Feed.objects.all()
        for feed in feeds:
            article_count = feed.articles.count()
            if feed.article_count != article_count:
                feed.article_count = article_count
                feed.save(update_fields=['article_count'])
        
        # Mettre à jour les compteurs d'articles des catégories
        categories = FeedCategory.objects.all()
        for category in categories:
            article_count = category.articles.count()
            if category.article_count != article_count:
                category.article_count = article_count
                category.save(update_fields=['article_count'])
        
        # Mettre à jour les compteurs d'articles des collections
        collections = Collection.objects.all()
        for collection in collections:
            article_count = collection.article_memberships.count()
            if collection.article_count != article_count:
                collection.article_count = article_count
                collection.save(update_fields=['article_count'])
        
        # Mettre à jour les compteurs d'interactions des articles
        articles = Article.objects.all()
        for article in articles:
            # Compteur de vues
            view_count = article.user_interactions.filter(interaction_type='view').count()
            if article.view_count != view_count:
                article.view_count = view_count
                article.save(update_fields=['view_count'])
            
            # Compteur de partages
            share_count = article.shares.count()
            if article.share_count != share_count:
                article.share_count = share_count
                article.save(update_fields=['share_count'])
            
            # Compteur de commentaires
            comment_count = article.comments.count()
            if article.comment_count != comment_count:
                article.comment_count = comment_count
                article.save(update_fields=['comment_count'])
        
        logger.info("Optimisation de la base de données terminée.")
        
        # Invalider tous les caches
        cache.clear()
        
        return "Optimisation de la base de données terminée."
        
    except Exception as exc:
        logger.error(f"Erreur lors de l'optimisation: {exc}")
        raise self.retry(countdown=600, max_retries=3)


@shared_task(bind=True, name='articles.export_articles_batch')
def export_articles_batch(self, export_data):
    """
    Exporter un lot d'articles en arrière-plan
    """
    try:
        logger.info("Export d'articles en cours...")
        
        format_type = export_data.get('format', 'json')
        article_ids = export_data.get('article_ids', [])
        include_content = export_data.get('include_content', True)
        include_metadata = export_data.get('include_metadata', True)
        
        # Récupérer les articles
        articles = Article.objects.filter(id__in=article_ids)
        
        if format_type == 'json':
            # Préparer les données JSON
            export_result = []
            for article in articles:
                article_data = {
                    'id': str(article.id),
                    'title': article.title,
                    'description': article.description,
                    'link': article.link,
                    'author': article.author,
                    'published_date': article.published_date.isoformat(),
                    'feed': article.feed.title,
                    'categories': [cat.name for cat in article.categories.all()]
                }
                
                if include_content:
                    article_data['content'] = article.content
                
                if include_metadata:
                    article_data.update({
                        'guid': article.guid,
                        'external_id': article.external_id,
                        'language': article.language,
                        'tags': article.tags,
                        'word_count': article.word_count,
                        'reading_time': article.reading_time
                    })
                
                export_result.append(article_data)
            
            # Mettre en cache le résultat d'export
            cache_key = f'export_articles_{self.request.id}'
            cache.set(cache_key, export_result, timeout=3600)  # 1 heure
            
            logger.info(f"Export JSON terminé: {len(export_result)} articles")
            
            return {
                'status': 'success',
                'format': 'json',
                'count': len(export_result),
                'cache_key': cache_key
            }
        
        elif format_type == 'csv':
            # Logique pour l'export CSV
            logger.info("Export CSV en cours de développement")
            return {'status': 'Export CSV en cours de développement'}
        
        elif format_type == 'opml':
            # Logique pour l'export OPML
            logger.info("Export OPML en cours de développement")
            return {'status': 'Export OPML en cours de développement'}
        
        else:
            raise ValueError(f"Format d'export non supporté: {format_type}")
        
    except Exception as exc:
        logger.error(f"Erreur lors de l'export: {exc}")
        raise self.retry(countdown=300, max_retries=3)


@shared_task(bind=True, name='articles.import_articles_batch')
def import_articles_batch(self, import_data):
    """
    Importer un lot d'articles en arrière-plan
    """
    try:
        logger.info("Import d'articles en cours...")
        
        format_type = import_data.get('format', 'json')
        data = import_data.get('data')
        user_id = import_data.get('user_id')
        collection_id = import_data.get('collection_id')
        
        if not data or not user_id:
            raise ValueError("Données d'import manquantes")
        
        imported_count = 0
        errors = []
        
        if format_type == 'json':
            # Importer depuis JSON
            for item in data:
                try:
                    # Vérifier si l'article existe déjà
                    existing_article = Article.objects.filter(
                        Q(guid=item.get('guid')) | Q(link=item.get('link'))
                    ).first()
                    
                    if existing_article:
                        # Mettre à jour l'article existant
                        existing_article.title = item.get('title', existing_article.title)
                        existing_article.description = item.get('description', existing_article.description)
                        existing_article.content = item.get('content', existing_article.content)
                        existing_article.save()
                        imported_count += 1
                    else:
                        # Créer un nouvel article
                        # Note: Ici on aurait besoin de plus de logique pour créer un article complet
                        # car il faut un flux RSS associé
                        logger.warning(f"Impossible de créer l'article {item.get('title')}: flux RSS requis")
                        errors.append(f"Flux RSS requis pour: {item.get('title')}")
                
                except Exception as e:
                    errors.append(f"Erreur pour {item.get('title', 'Article inconnu')}: {str(e)}")
        
        # Mettre en cache le résultat d'import
        cache_key = f'import_articles_{self.request.id}'
        result = {
            'status': 'success',
            'imported_count': imported_count,
            'errors': errors,
            'timestamp': timezone.now().isoformat()
        }
        cache.set(cache_key, result, timeout=3600)  # 1 heure
        
        logger.info(f"Import terminé: {imported_count} articles importés, {len(errors)} erreurs")
        
        return result
        
    except Exception as exc:
        logger.error(f"Erreur lors de l'import: {exc}")
        raise self.retry(countdown=300, max_retries=3)


@shared_task(bind=True, name='articles.generate_reading_recommendations')
def generate_reading_recommendations(self, user_id):
    """
    Générer des recommandations de lecture pour un utilisateur
    """
    try:
        logger.info(f"Génération de recommandations pour l'utilisateur {user_id}...")
        
        # Récupérer les préférences de l'utilisateur
        user_interactions = ArticleInteraction.objects.filter(user_id=user_id)
        
        # Articles lus par l'utilisateur
        read_articles = user_interactions.filter(
            interaction_type='read',
            value=True
        ).values_list('article_id', flat=True)
        
        # Catégories préférées
        preferred_categories = Article.objects.filter(
            id__in=read_articles
        ).values_list('categories__id', flat=True).distinct()
        
        # Flux préférés
        preferred_feeds = Article.objects.filter(
            id__in=read_articles
        ).values_list('feed_id', flat=True).distinct()
        
        # Générer des recommandations
        recommendations = Article.objects.filter(
            Q(categories__id__in=preferred_categories) |
            Q(feed_id__in=preferred_feeds)
        ).exclude(
            id__in=read_articles
        ).order_by('-published_date')[:20]
        
        # Mettre en cache les recommandations
        cache_key = f'user_recommendations_{user_id}'
        cache.set(cache_key, list(recommendations.values()), timeout=1800)  # 30 minutes
        
        logger.info(f"Recommandations générées: {len(recommendations)} articles")
        
        return f"Recommandations générées: {len(recommendations)} articles"
        
    except Exception as exc:
        logger.error(f"Erreur lors de la génération des recommandations: {exc}")
        raise self.retry(countdown=600, max_retries=3)


@shared_task(bind=True, name='articles.cleanup_expired_cache')
def cleanup_expired_cache(self):
    """
    Nettoyer le cache expiré des articles
    """
    try:
        logger.info("Nettoyage du cache expiré...")
        
        # Supprimer les clés de cache expirées
        # Note: Django gère automatiquement l'expiration, mais on peut nettoyer manuellement
        cache_keys_to_delete = [
            'article_stats_global',
            'article_search_results',
            'user_recommendations_*',
            'export_articles_*',
            'import_articles_*'
        ]
        
        # Ici on pourrait implémenter une logique de nettoyage plus sophistiquée
        # Pour l'instant, on utilise cache.clear() pour nettoyer tout le cache
        
        cache.clear()
        logger.info("Cache nettoyé avec succès.")
        
        return "Cache nettoyé avec succès."
        
    except Exception as exc:
        logger.error(f"Erreur lors du nettoyage du cache: {exc}")
        raise self.retry(countdown=300, max_retries=3) 