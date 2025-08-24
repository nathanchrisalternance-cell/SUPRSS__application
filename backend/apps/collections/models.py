import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import RegexValidator
from django.urls import reverse


class Collection(models.Model):
    """Modèle pour les collections de flux RSS"""
    
    VISIBILITY_CHOICES = [
        ('private', 'Privée'),
        ('shared', 'Partagée'),
        ('public', 'Publique'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name="Nom de la collection")
    slug = models.SlugField(
        max_length=255, 
        unique=True, 
        verbose_name="Slug URL",
        validators=[
            RegexValidator(
                regex=r'^[a-z0-9-_]+$',
                message='Le slug ne peut contenir que des lettres minuscules, chiffres, tirets et underscores.'
            )
        ]
    )
    description = models.TextField(blank=True, verbose_name="Description")
    
    # Propriétaire et visibilité
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_collections',
        verbose_name="Créé par"
    )
    visibility = models.CharField(
        max_length=20, 
        choices=VISIBILITY_CHOICES, 
        default='private',
        verbose_name="Visibilité"
    )
    
    # Configuration de la collection
    is_active = models.BooleanField(default=True, verbose_name="Collection active")
    allow_public_access = models.BooleanField(default=False, verbose_name="Accès public autorisé")
    require_approval = models.BooleanField(default=False, verbose_name="Approbation requise pour rejoindre")
    
    # Paramètres d'affichage
    color = models.CharField(
        max_length=7, 
        default='#007bff', 
        verbose_name="Couleur de la collection",
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='La couleur doit être au format hexadécimal (#RRGGBB).'
            )
        ]
    )
    icon = models.CharField(max_length=50, blank=True, verbose_name="Icône")
    cover_image = models.URLField(blank=True, verbose_name="Image de couverture")
    
    # Statistiques
    feeds_count = models.PositiveIntegerField(default=0, verbose_name="Nombre de flux")
    articles_count = models.PositiveIntegerField(default=0, verbose_name="Nombre d'articles")
    members_count = models.PositiveIntegerField(default=1, verbose_name="Nombre de membres")
    last_activity = models.DateTimeField(null=True, blank=True, verbose_name="Dernière activité")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        verbose_name = "Collection"
        verbose_name_plural = "Collections"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['created_by', 'visibility']),
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'visibility']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_visibility_display()})"
    
    def get_absolute_url(self):
        return reverse('collections:detail', kwargs={'slug': self.slug})
    
    def is_owner(self, user):
        """Vérifier si l'utilisateur est le propriétaire"""
        return self.created_by == user
    
    def is_member(self, user):
        """Vérifier si l'utilisateur est membre"""
        if self.is_owner(user):
            return True
        return self.members.filter(user=user, status='accepted').exists()
    
    def can_access(self, user):
        """Vérifier si l'utilisateur peut accéder à la collection"""
        if self.visibility == 'public' or self.allow_public_access:
            return True
        if not user.is_authenticated:
            return False
        return self.is_member(user)
    
    def can_edit(self, user):
        """Vérifier si l'utilisateur peut modifier la collection"""
        if not user.is_authenticated:
            return False
        if self.is_owner(user):
            return True
        try:
            member = self.members.get(user=user, status='accepted')
            return member.can_edit_collection
        except CollectionMember.DoesNotExist:
            return False
    
    def can_add_feeds(self, user):
        """Vérifier si l'utilisateur peut ajouter des flux"""
        if not user.is_authenticated:
            return False
        if self.is_owner(user):
            return True
        try:
            member = self.members.get(user=user, status='accepted')
            return member.can_add_feeds
        except CollectionMember.DoesNotExist:
            return False
    
    def can_manage_members(self, user):
        """Vérifier si l'utilisateur peut gérer les membres"""
        if not user.is_authenticated:
            return False
        if self.is_owner(user):
            return True
        try:
            member = self.members.get(user=user, status='accepted')
            return member.can_manage_members
        except CollectionMember.DoesNotExist:
            return False
    
    def update_stats(self):
        """Mettre à jour les statistiques de la collection"""
        self.members_count = self.members.filter(status='accepted').count() + 1  # +1 pour le propriétaire
        # TODO: Ajouter le calcul des flux et articles quand les modèles seront créés
        self.last_activity = timezone.now()
        self.save(update_fields=['members_count', 'feeds_count', 'articles_count', 'last_activity'])


class CollectionMember(models.Model):
    """Modèle pour les membres d'une collection"""
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Accepté'),
        ('rejected', 'Rejeté'),
        ('left', 'A quitté'),
        ('removed', 'Supprimé'),
    ]
    
    ROLE_CHOICES = [
        ('member', 'Membre'),
        ('moderator', 'Modérateur'),
        ('admin', 'Administrateur'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    collection = models.ForeignKey(
        Collection, 
        on_delete=models.CASCADE, 
        related_name='members',
        verbose_name="Collection"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='collection_memberships',
        verbose_name="Utilisateur"
    )
    
    # Statut et rôle
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name="Statut"
    )
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='member',
        verbose_name="Rôle"
    )
    
    # Permissions détaillées
    can_read = models.BooleanField(default=True, verbose_name="Peut lire")
    can_add_feeds = models.BooleanField(default=False, verbose_name="Peut ajouter des flux")
    can_edit_feeds = models.BooleanField(default=False, verbose_name="Peut modifier les flux")
    can_delete_feeds = models.BooleanField(default=False, verbose_name="Peut supprimer des flux")
    can_comment = models.BooleanField(default=True, verbose_name="Peut commenter")
    can_edit_collection = models.BooleanField(default=False, verbose_name="Peut modifier la collection")
    can_manage_members = models.BooleanField(default=False, verbose_name="Peut gérer les membres")
    
    # Informations d'invitation
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_invitations',
        verbose_name="Invité par"
    )
    invitation_message = models.TextField(blank=True, verbose_name="Message d'invitation")
    
    # Métadonnées
    joined_at = models.DateTimeField(null=True, blank=True, verbose_name="Date d'adhésion")
    left_at = models.DateTimeField(null=True, blank=True, verbose_name="Date de départ")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        verbose_name = "Membre de collection"
        verbose_name_plural = "Membres de collection"
        unique_together = ['collection', 'user']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['collection', 'status']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.collection.name} ({self.get_status_display()})"
    
    def accept(self):
        """Accepter l'invitation"""
        self.status = 'accepted'
        self.joined_at = timezone.now()
        self.save()
        self.collection.update_stats()
    
    def reject(self):
        """Rejeter l'invitation"""
        self.status = 'rejected'
        self.save()
    
    def leave(self):
        """Quitter la collection"""
        self.status = 'left'
        self.left_at = timezone.now()
        self.save()
        self.collection.update_stats()
    
    def remove(self):
        """Supprimer le membre"""
        self.status = 'removed'
        self.left_at = timezone.now()
        self.save()
        self.collection.update_stats()
    
    def set_permissions_by_role(self):
        """Définir les permissions selon le rôle"""
        if self.role == 'admin':
            self.can_read = True
            self.can_add_feeds = True
            self.can_edit_feeds = True
            self.can_delete_feeds = True
            self.can_comment = True
            self.can_edit_collection = True
            self.can_manage_members = True
        elif self.role == 'moderator':
            self.can_read = True
            self.can_add_feeds = True
            self.can_edit_feeds = True
            self.can_delete_feeds = False
            self.can_comment = True
            self.can_edit_collection = False
            self.can_manage_members = True
        else:  # member
            self.can_read = True
            self.can_add_feeds = False
            self.can_edit_feeds = False
            self.can_delete_feeds = False
            self.can_comment = True
            self.can_edit_collection = False
            self.can_manage_members = False


class CollectionInvitation(models.Model):
    """Modèle pour les invitations à rejoindre une collection"""
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('accepted', 'Acceptée'),
        ('rejected', 'Rejetée'),
        ('expired', 'Expirée'),
        ('cancelled', 'Annulée'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    collection = models.ForeignKey(
        Collection, 
        on_delete=models.CASCADE, 
        related_name='invitations',
        verbose_name="Collection"
    )
    
    # Destinataire de l'invitation
    email = models.EmailField(verbose_name="Email du destinataire")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='received_invitations',
        verbose_name="Utilisateur destinataire"
    )
    
    # Expéditeur
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_collection_invitations',
        verbose_name="Invité par"
    )
    
    # Détails de l'invitation
    message = models.TextField(blank=True, verbose_name="Message personnalisé")
    proposed_role = models.CharField(
        max_length=20, 
        choices=CollectionMember.ROLE_CHOICES, 
        default='member',
        verbose_name="Rôle proposé"
    )
    
    # Statut et validité
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name="Statut"
    )
    token = models.UUIDField(unique=True, default=uuid.uuid4, verbose_name="Token d'invitation")
    expires_at = models.DateTimeField(verbose_name="Expire le")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    responded_at = models.DateTimeField(null=True, blank=True, verbose_name="Date de réponse")
    
    class Meta:
        verbose_name = "Invitation de collection"
        verbose_name_plural = "Invitations de collection"
        unique_together = ['collection', 'email']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['email', 'status']),
            models.Index(fields=['collection', 'status']),
        ]
    
    def __str__(self):
        return f"Invitation pour {self.email} - {self.collection.name}"
    
    def is_expired(self):
        """Vérifier si l'invitation a expiré"""
        return self.expires_at <= timezone.now()
    
    def is_valid(self):
        """Vérifier si l'invitation est valide"""
        return self.status == 'pending' and not self.is_expired()
    
    def accept(self, user=None):
        """Accepter l'invitation"""
        if not self.is_valid():
            raise ValueError("L'invitation n'est pas valide")
        
        # Si aucun utilisateur n'est fourni, utiliser self.user
        target_user = user or self.user
        if not target_user:
            raise ValueError("Aucun utilisateur spécifié pour accepter l'invitation")
        
        # Créer ou mettre à jour le membre
        member, created = CollectionMember.objects.get_or_create(
            collection=self.collection,
            user=target_user,
            defaults={
                'role': self.proposed_role,
                'invited_by': self.invited_by,
                'invitation_message': self.message,
            }
        )
        
        if not created:
            # Si le membre existe déjà, mettre à jour son statut
            member.status = 'accepted'
            member.role = self.proposed_role
            member.joined_at = timezone.now()
            member.save()
        else:
            member.accept()
        
        # Mettre à jour l'invitation
        self.status = 'accepted'
        self.user = target_user
        self.responded_at = timezone.now()
        self.save()
        
        return member
    
    def reject(self):
        """Rejeter l'invitation"""
        self.status = 'rejected'
        self.responded_at = timezone.now()
        self.save()
    
    def cancel(self):
        """Annuler l'invitation"""
        self.status = 'cancelled'
        self.save()
    
    def save(self, *args, **kwargs):
        # Définir la date d'expiration par défaut (7 jours)
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(days=7)
        
        # Marquer comme expirée si nécessaire
        if self.status == 'pending' and self.is_expired():
            self.status = 'expired'
        
        super().save(*args, **kwargs)
