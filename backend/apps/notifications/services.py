import logging
from typing import Optional, Dict, Any, List
from django.contrib.auth import get_user_model
from django.utils import timezone
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Notification, NotificationTemplate, NotificationPreference

User = get_user_model()
logger = logging.getLogger(__name__)


class NotificationService:
    """Service pour la gestion des notifications"""
    
    @classmethod
    def send_notification(
        cls,
        user: User,
        title: str,
        message: str,
        notification_type: str = 'system',
        data: Optional[Dict[str, Any]] = None,
        content_object=None,
        template_name: Optional[str] = None,
        template_context: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """
        Envoyer une notification à un utilisateur
        
        Args:
            user: L'utilisateur destinataire
            title: Le titre de la notification
            message: Le message de la notification
            notification_type: Le type de notification
            data: Données supplémentaires (JSON)
            content_object: Objet lié à la notification
            template_name: Nom du modèle à utiliser
            template_context: Contexte pour le modèle
        
        Returns:
            L'objet Notification créé
        """
        try:
            # Vérifier les préférences de l'utilisateur
            if not cls._should_send_notification(user, notification_type):
                logger.info(f"Notification non envoyée pour {user.username} (type: {notification_type}) - préférences désactivées")
                return None
            
            # Utiliser un modèle si spécifié
            if template_name:
                title, message = cls._render_template(template_name, template_context or {})
            
            # Créer la notification
            notification = Notification.objects.create(
                user=user,
                title=title,
                message=message,
                notification_type=notification_type,
                data=data or {},
                content_type=cls._get_content_type(content_object) if content_object else None,
                object_id=cls._get_object_id(content_object) if content_object else None
            )
            
            # Envoyer via WebSocket si activé
            if cls._should_send_websocket(user):
                cls._send_websocket_notification(notification)
            
            # Envoyer par email si activé
            if cls._should_send_email(user):
                cls._send_email_notification(notification)
            
            # Marquer comme envoyée
            notification.mark_as_sent()
            
            logger.info(f"Notification envoyée à {user.username}: {title}")
            return notification
            
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de notification à {user.username}: {str(e)}")
            raise
    
    @classmethod
    def send_bulk_notifications(
        cls,
        users: List[User],
        title: str,
        message: str,
        notification_type: str = 'system',
        data: Optional[Dict[str, Any]] = None,
        content_object=None,
        template_name: Optional[str] = None,
        template_context: Optional[Dict[str, Any]] = None
    ) -> List[Notification]:
        """
        Envoyer des notifications en masse à plusieurs utilisateurs
        
        Args:
            users: Liste des utilisateurs destinataires
            title: Le titre de la notification
            message: Le message de la notification
            notification_type: Le type de notification
            data: Données supplémentaires (JSON)
            content_object: Objet lié à la notification
            template_name: Nom du modèle à utiliser
            template_context: Contexte pour le modèle
        
        Returns:
            Liste des notifications créées
        """
        notifications = []
        
        for user in users:
            try:
                notification = cls.send_notification(
                    user=user,
                    title=title,
                    message=message,
                    notification_type=notification_type,
                    data=data,
                    content_object=content_object,
                    template_name=template_name,
                    template_context=template_context
                )
                if notification:
                    notifications.append(notification)
            except Exception as e:
                logger.error(f"Erreur lors de l'envoi de notification en masse à {user.username}: {str(e)}")
                continue
        
        logger.info(f"{len(notifications)}/{len(users)} notifications envoyées avec succès")
        return notifications
    
    @classmethod
    def send_chat_notification(
        cls,
        user: User,
        sender: User,
        conversation_id: str,
        message_preview: str
    ) -> Optional[Notification]:
        """
        Envoyer une notification de chat
        
        Args:
            user: L'utilisateur destinataire
            sender: L'expéditeur du message
            conversation_id: ID de la conversation
            message_preview: Aperçu du message
        
        Returns:
            L'objet Notification créé ou None
        """
        title = f"Nouveau message de {sender.username}"
        message = message_preview
        
        data = {
            'sender_id': str(sender.id),
            'sender_username': sender.username,
            'conversation_id': conversation_id,
            'message_preview': message_preview
        }
        
        return cls.send_notification(
            user=user,
            title=title,
            message=message,
            notification_type='chat',
            data=data
        )
    
    @classmethod
    def send_system_notification(
        cls,
        user: User,
        title: str,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Optional[Notification]:
        """
        Envoyer une notification système
        
        Args:
            user: L'utilisateur destinataire
            title: Le titre de la notification
            message: Le message de la notification
            data: Données supplémentaires
        
        Returns:
            L'objet Notification créé ou None
        """
        return cls.send_notification(
            user=user,
            title=title,
            message=message,
            notification_type='system',
            data=data
        )
    
    @classmethod
    def send_alert_notification(
        cls,
        user: User,
        title: str,
        message: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Optional[Notification]:
        """
        Envoyer une notification d'alerte
        
        Args:
            user: L'utilisateur destinataire
            title: Le titre de la notification
            message: Le message de la notification
            data: Données supplémentaires
        
        Returns:
            L'objet Notification créé ou None
        """
        return cls.send_notification(
            user=user,
            title=title,
            message=message,
            notification_type='alert',
            data=data
        )
    
    @classmethod
    def mark_notification_read(cls, notification_id: str, user: User) -> bool:
        """
        Marquer une notification comme lue
        
        Args:
            notification_id: ID de la notification
            user: L'utilisateur qui marque la notification comme lue
        
        Returns:
            True si la notification a été marquée comme lue
        """
        try:
            notification = Notification.objects.get(id=notification_id, user=user)
            notification.mark_as_read()
            return True
        except Notification.DoesNotExist:
            return False
    
    @classmethod
    def mark_all_notifications_read(cls, user: User, notification_type: Optional[str] = None) -> int:
        """
        Marquer toutes les notifications d'un utilisateur comme lues
        
        Args:
            user: L'utilisateur
            notification_type: Type de notification (optionnel)
        
        Returns:
            Nombre de notifications marquées comme lues
        """
        queryset = Notification.objects.filter(user=user, is_read=False)
        
        if notification_type:
            queryset = queryset.filter(notification_type=notification_type)
        
        count = queryset.update(is_read=True, updated_at=timezone.now())
        return count
    
    @classmethod
    def delete_read_notifications(cls, user: User, older_than_days: Optional[int] = None) -> int:
        """
        Supprimer les notifications lues d'un utilisateur
        
        Args:
            user: L'utilisateur
            older_than_days: Supprimer seulement les notifications plus anciennes que X jours
        
        Returns:
            Nombre de notifications supprimées
        """
        queryset = Notification.objects.filter(user=user, is_read=True)
        
        if older_than_days:
            cutoff_date = timezone.now() - timezone.timedelta(days=older_than_days)
            queryset = queryset.filter(created_at__lt=cutoff_date)
        
        count = queryset.delete()[0]
        return count
    
    # Méthodes privées
    
    @classmethod
    def _should_send_notification(cls, user: User, notification_type: str) -> bool:
        """Vérifier si une notification doit être envoyée selon les préférences"""
        try:
            preferences = NotificationPreference.objects.get(user=user)
            return preferences.get_preference_for_type(notification_type)
        except NotificationPreference.DoesNotExist:
            # Par défaut, envoyer si pas de préférences
            return True
    
    @classmethod
    def _should_send_websocket(cls, user: User) -> bool:
        """Vérifier si la notification doit être envoyée via WebSocket"""
        try:
            preferences = NotificationPreference.objects.get(user=user)
            return preferences.in_app_notifications
        except NotificationPreference.DoesNotExist:
            return True
    
    @classmethod
    def _should_send_email(cls, user: User) -> bool:
        """Vérifier si la notification doit être envoyée par email"""
        try:
            preferences = NotificationPreference.objects.get(user=user)
            return preferences.email_notifications
        except NotificationPreference.DoesNotExist:
            return True
    
    @classmethod
    def _render_template(cls, template_name: str, context: Dict[str, Any]) -> tuple[str, str]:
        """Rendre un modèle de notification"""
        try:
            template = NotificationTemplate.objects.get(name=template_name, is_active=True)
            return template.render(context)
        except NotificationTemplate.DoesNotExist:
            logger.warning(f"Modèle de notification '{template_name}' non trouvé")
            return "", ""
    
    @classmethod
    def _get_content_type(cls, obj) -> Optional[str]:
        """Obtenir le content type d'un objet"""
        if obj:
            from django.contrib.contenttypes.models import ContentType
            return ContentType.objects.get_for_model(obj)
        return None
    
    @classmethod
    def _get_object_id(cls, obj) -> Optional[str]:
        """Obtenir l'ID d'un objet"""
        if obj and hasattr(obj, 'id'):
            return str(obj.id)
        return None
    
    @classmethod
    def _send_websocket_notification(cls, notification: Notification):
        """Envoyer une notification via WebSocket"""
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'user_{notification.user.id}',
                {
                    'type': 'notification_message',
                    'notification': {
                        'id': str(notification.id),
                        'title': notification.title,
                        'message': notification.message,
                        'notification_type': notification.notification_type,
                        'created_at': notification.created_at.isoformat(),
                        'data': notification.data
                    }
                }
            )
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi WebSocket: {str(e)}")
    
    @classmethod
    def _send_email_notification(cls, notification: Notification):
        """Envoyer une notification par email"""
        try:
            # TODO: Implémenter l'envoi d'email
            # Pour l'instant, on log juste
            logger.info(f"Email notification pour {notification.user.email}: {notification.title}")
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi d'email: {str(e)}") 