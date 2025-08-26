import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Conversation(models.Model):
    """Conversation simple entre utilisateurs"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, blank=True, verbose_name="Nom de la conversation")
    
    # Participants
    participants = models.ManyToManyField(User, related_name='conversations')
    
    # Créateur
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='created_conversations'
    )
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Conversation"
        verbose_name_plural = "Conversations"
        ordering = ['-last_message_at', '-created_at']
    
    def __str__(self):
        if self.name:
            return self.name
        participants = self.participants.all()
        if participants.count() == 2:
            other_user = participants.exclude(id=self.created_by.id).first()
            return f"Conversation avec {other_user.username if other_user else 'Utilisateur'}"
        return f"Conversation {self.id}"


class Message(models.Model):
    """Message simple dans une conversation"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sent_messages'
    )
    
    # Contenu
    content = models.TextField(verbose_name="Contenu du message")
    
    # Statut
    is_read = models.BooleanField(default=False, verbose_name="Message lu")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Message"
        verbose_name_plural = "Messages"
        ordering = ['created_at']
    
    def __str__(self):
        return f"Message de {self.sender.username} dans {self.conversation}"
    
    def save(self, *args, **kwargs):
        """Mettre à jour la conversation lors de l'envoi d'un message"""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new:
            # Mettre à jour la date du dernier message
            self.conversation.last_message_at = timezone.now()
            self.conversation.save(update_fields=['last_message_at'])


class ConversationMember(models.Model):
    """Membre d'une conversation avec statut de lecture"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='memberships'
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='conversation_memberships'
    )
    
    # Statut
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    last_read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Membre de conversation"
        verbose_name_plural = "Membres de conversation"
        unique_together = ['conversation', 'user']
    
    def __str__(self):
        return f"{self.user.username} dans {self.conversation}"
