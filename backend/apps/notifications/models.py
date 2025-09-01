import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

User = get_user_model()


class Notification(models.Model):
    """Modèle pour les notifications utilisateur"""
    
    NOTIFICATION_TYPES = [
        ('chat', 'Message de chat'),
        ('system', 'Notification système'),
        ('alert', 'Alerte'),
        ('feed_update', 'Mise à jour de flux'),
        ('collection_shared', 'Collection partagée'),
        ('article_recommended', 'Article recommandé'),
        ('user_mentioned', 'Utilisateur mentionné'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='notifications'
    )
    
    # Contenu de la notification
    title = models.CharField(max_length=255, verbose_name="Titre")
    message = models.TextField(verbose_name="Message")
    notification_type = models.CharField(
        max_length=50, 
        choices=NOTIFICATION_TYPES, 
        default='system'
    )
    
    # Statut
    is_read = models.BooleanField(default=False, verbose_name="Notification lue")
    is_sent = models.BooleanField(default=False, verbose_name="Notification envoyée")
    
    # Données supplémentaires (JSON)
    data = models.JSONField(default=dict, blank=True, verbose_name="Données supplémentaires")
    
    # Liens vers d'autres objets (optionnel)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.UUIDField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', 'notification_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Notification pour {self.user.username}: {self.title}"
    
    def mark_as_read(self):
        """Marquer la notification comme lue"""
        self.is_read = True
        self.save(update_fields=['is_read', 'updated_at'])
    
    def mark_as_sent(self):
        """Marquer la notification comme envoyée"""
        self.is_sent = True
        self.sent_at = timezone.now()
        self.save(update_fields=['is_sent', 'sent_at', 'updated_at'])


class NotificationTemplate(models.Model):
    """Modèle pour les modèles de notifications réutilisables"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, verbose_name="Nom du modèle")
    title_template = models.CharField(max_length=255, verbose_name="Modèle de titre")
    message_template = models.TextField(verbose_name="Modèle de message")
    notification_type = models.CharField(
        max_length=50, 
        choices=Notification.NOTIFICATION_TYPES
    )
    
    # Variables disponibles dans le template
    variables = models.JSONField(
        default=list, 
        blank=True, 
        verbose_name="Variables disponibles"
    )
    
    is_active = models.BooleanField(default=True, verbose_name="Modèle actif")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Modèle de notification"
        verbose_name_plural = "Modèles de notification"
    
    def __str__(self):
        return self.name
    
    def render(self, context_data):
        """Rendre le template avec les données de contexte"""
        from django.template import Template, Context
        
        title = Template(self.title_template).render(Context(context_data))
        message = Template(self.message_template).render(Context(context_data))
        
        return title, message


class NotificationPreference(models.Model):
    """Préférences de notification par utilisateur"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='notification_preferences'
    )
    
    # Préférences par type de notification
    chat_notifications = models.BooleanField(default=True, verbose_name="Notifications de chat")
    system_notifications = models.BooleanField(default=True, verbose_name="Notifications système")
    alert_notifications = models.BooleanField(default=True, verbose_name="Alertes")
    feed_update_notifications = models.BooleanField(default=True, verbose_name="Mises à jour de flux")
    collection_shared_notifications = models.BooleanField(default=True, verbose_name="Collections partagées")
    article_recommended_notifications = models.BooleanField(default=True, verbose_name="Articles recommandés")
    user_mentioned_notifications = models.BooleanField(default=True, verbose_name="Mentions d'utilisateur")
    
    # Préférences de livraison
    email_notifications = models.BooleanField(default=True, verbose_name="Notifications par email")
    push_notifications = models.BooleanField(default=True, verbose_name="Notifications push")
    in_app_notifications = models.BooleanField(default=True, verbose_name="Notifications dans l'app")
    
    # Fréquence
    digest_frequency = models.CharField(
        max_length=20,
        choices=[
            ('immediate', 'Immédiat'),
            ('hourly', 'Toutes les heures'),
            ('daily', 'Quotidien'),
            ('weekly', 'Hebdomadaire'),
        ],
        default='immediate',
        verbose_name="Fréquence de résumé"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Préférence de notification"
        verbose_name_plural = "Préférences de notification"
    
    def __str__(self):
        return f"Préférences de {self.user.username}"
    
    def get_preference_for_type(self, notification_type):
        """Obtenir la préférence pour un type de notification spécifique"""
        preference_map = {
            'chat': self.chat_notifications,
            'system': self.system_notifications,
            'alert': self.alert_notifications,
            'feed_update': self.feed_update_notifications,
            'collection_shared': self.collection_shared_notifications,
            'article_recommended': self.article_recommended_notifications,
            'user_mentioned': self.user_mentioned_notifications,
        }
        return preference_map.get(notification_type, True)
