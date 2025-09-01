from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.utils import timezone

from .models import Notification
from .services import NotificationService

User = get_user_model()


@receiver(post_save, sender=Notification)
def notification_created(sender, instance, created, **kwargs):
    """Signal déclenché quand une notification est créée"""
    if created:
        # Envoyer la notification via WebSocket
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'user_{instance.user.id}',
                {
                    'type': 'notification_message',
                    'notification': {
                        'id': str(instance.id),
                        'title': instance.title,
                        'message': instance.message,
                        'notification_type': instance.notification_type,
                        'created_at': instance.created_at.isoformat(),
                        'data': instance.data
                    }
                }
            )
        except Exception as e:
            # Log l'erreur mais ne pas faire échouer le signal
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Erreur lors de l'envoi WebSocket de la notification {instance.id}: {str(e)}")


# Signal pour les messages de chat (à connecter depuis l'app messaging)
def chat_message_notification(sender, message, **kwargs):
    """Créer une notification pour un nouveau message de chat"""
    try:
        # Récupérer tous les participants de la conversation sauf l'expéditeur
        participants = message.conversation.participants.exclude(id=message.sender.id)
        
        for participant in participants:
            # Vérifier si l'utilisateur est en ligne (WebSocket connecté)
            # Si non, créer une notification
            NotificationService.send_chat_notification(
                user=participant,
                sender=message.sender,
                conversation_id=str(message.conversation.id),
                message_preview=message.content[:100] + "..." if len(message.content) > 100 else message.content
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification de chat: {str(e)}")


# Signal pour les nouvelles collections partagées
def collection_shared_notification(sender, collection, shared_with_users, **kwargs):
    """Créer des notifications pour les utilisateurs avec qui une collection est partagée"""
    try:
        for user in shared_with_users:
            NotificationService.send_notification(
                user=user,
                title=f"Nouvelle collection partagée",
                message=f"La collection '{collection.name}' a été partagée avec vous",
                notification_type='collection_shared',
                data={
                    'collection_id': str(collection.id),
                    'collection_name': collection.name,
                    'shared_by': str(collection.created_by.id)
                }
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification de collection partagée: {str(e)}")


# Signal pour les nouveaux articles recommandés
def article_recommended_notification(sender, article, recommended_to_users, **kwargs):
    """Créer des notifications pour les utilisateurs à qui un article est recommandé"""
    try:
        for user in recommended_to_users:
            NotificationService.send_notification(
                user=user,
                title=f"Nouvel article recommandé",
                message=f"L'article '{article.title}' vous a été recommandé",
                notification_type='article_recommended',
                data={
                    'article_id': str(article.id),
                    'article_title': article.title,
                    'article_url': article.url,
                    'recommended_by': str(article.recommended_by.id) if hasattr(article, 'recommended_by') else None
                }
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification d'article recommandé: {str(e)}")


# Signal pour les mentions d'utilisateur
def user_mentioned_notification(sender, content, mentioned_users, mentioned_by, **kwargs):
    """Créer des notifications pour les utilisateurs mentionnés"""
    try:
        for user in mentioned_users:
            NotificationService.send_notification(
                user=user,
                title=f"Vous avez été mentionné",
                message=f"{mentioned_by.username} vous a mentionné dans un message",
                notification_type='user_mentioned',
                data={
                    'mentioned_by_id': str(mentioned_by.id),
                    'mentioned_by_username': mentioned_by.username,
                    'content': content,
                    'content_type': sender.__class__.__name__
                }
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification de mention: {str(e)}")


# Signal pour les mises à jour de flux
def feed_update_notification(sender, feed, updated_articles_count, **kwargs):
    """Créer des notifications pour les utilisateurs qui suivent un flux mis à jour"""
    try:
        # Récupérer les utilisateurs qui suivent ce flux
        followers = feed.followers.all() if hasattr(feed, 'followers') else []
        
        for user in followers:
            NotificationService.send_notification(
                user=user,
                title=f"Flux mis à jour",
                message=f"Le flux '{feed.title}' a été mis à jour avec {updated_articles_count} nouveaux articles",
                notification_type='feed_update',
                data={
                    'feed_id': str(feed.id),
                    'feed_title': feed.title,
                    'articles_count': updated_articles_count
                }
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification de mise à jour de flux: {str(e)}")


# Signal pour les alertes système
def system_alert_notification(sender, alert_type, message, target_users, **kwargs):
    """Créer des notifications d'alerte système"""
    try:
        for user in target_users:
            NotificationService.send_alert_notification(
                user=user,
                title=f"Alerte système: {alert_type}",
                message=message,
                data={
                    'alert_type': alert_type,
                    'alert_message': message,
                    'timestamp': timezone.now().isoformat()
                }
            )
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Erreur lors de la création de notification d'alerte système: {str(e)}")


# Fonction utilitaire pour connecter les signaux depuis d'autres applications
def connect_notification_signals():
    """Connecter tous les signaux de notification"""
    # Cette fonction peut être appelée depuis d'autres applications
    # pour connecter leurs signaux aux notifications
    pass 