from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.contrib.auth import get_user_model

User = get_user_model()


def send_chat_notification(user_id, conversation_id, sender_username, message_preview):
    """
    Envoyer une notification de chat à un utilisateur spécifique
    
    Args:
        user_id: ID de l'utilisateur destinataire
        conversation_id: ID de la conversation
        sender_username: Nom d'utilisateur de l'expéditeur
        message_preview: Aperçu du message
    """
    channel_layer = get_channel_layer()
    
    async_to_sync(channel_layer.group_send)(
        f'user_{user_id}',
        {
            'type': 'chat_notification',
            'conversation_id': str(conversation_id),
            'sender': sender_username,
            'message_preview': message_preview[:100] + '...' if len(message_preview) > 100 else message_preview
        }
    )


def send_notification_to_user(user_id, notification_data):
    """
    Envoyer une notification personnalisée à un utilisateur
    
    Args:
        user_id: ID de l'utilisateur destinataire
        notification_data: Données de la notification
    """
    channel_layer = get_channel_layer()
    
    async_to_sync(channel_layer.group_send)(
        f'user_{user_id}',
        {
            'type': 'notification_message',
            'notification': notification_data
        }
    )


def send_notification_to_conversation(conversation_id, notification_data):
    """
    Envoyer une notification à tous les participants d'une conversation
    
    Args:
        conversation_id: ID de la conversation
        notification_data: Données de la notification
    """
    channel_layer = get_channel_layer()
    
    async_to_sync(channel_layer.group_send)(
        f'chat_{conversation_id}',
        {
            'type': 'system_notification',
            'notification': notification_data
        }
    )


def broadcast_system_notification(notification_data):
    """
    Diffuser une notification système à tous les utilisateurs connectés
    
    Args:
        notification_data: Données de la notification
    """
    channel_layer = get_channel_layer()
    
    # Note: Cette fonction nécessiterait un groupe global
    # Pour l'instant, on peut l'implémenter différemment
    # selon les besoins spécifiques
    pass 