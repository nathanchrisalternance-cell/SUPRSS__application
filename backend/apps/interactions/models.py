import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

User = get_user_model()


class UserInteraction(models.Model):
    """
    Modèle de base pour toutes les interactions utilisateur
    Permet une approche générique pour différents types de contenu
    """
    INTERACTION_TYPES = [
        # Interactions de base
        ('view', 'Vue'),
        ('read', 'Lu'),
        ('like', 'J\'aime'),
        ('dislike', 'Je n\'aime pas'),
        ('favorite', 'Favori'),
        ('bookmark', 'Marque-page'),
        ('share', 'Partage'),
        ('save', 'Sauvegarde'),
        
        # Interactions de contenu
        ('comment', 'Commentaire'),
        ('rate', 'Évaluation'),
        ('flag', 'Signaler'),
        ('follow', 'Suivre'),
        ('subscribe', 'S\'abonner'),
        
        # Interactions sociales
        ('mention', 'Mention'),
        ('tag', 'Tagger'),
        ('invite', 'Inviter'),
        ('join', 'Rejoindre'),
        ('leave', 'Quitter'),
        
        # Interactions de modération
        ('moderate', 'Modérer'),
        ('approve', 'Approuver'),
        ('reject', 'Rejeter'),
        ('ban', 'Bannir'),
        ('warn', 'Avertir'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interactions')
    
    # Contenu générique (peut être un article, collection, catégorie, etc.)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    value = models.BooleanField(default=True, help_text="Valeur de l'interaction (True/False)")
    
    # Métadonnées supplémentaires
    metadata = models.JSONField(default=dict, blank=True, help_text="Métadonnées supplémentaires")
    ip_address = models.GenericIPAddressField(blank=True, null=True, help_text="Adresse IP de l'utilisateur")
    user_agent = models.TextField(blank=True, help_text="User-Agent du navigateur")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'interactions_user_interaction'
        verbose_name = 'Interaction utilisateur'
        verbose_name_plural = 'Interactions utilisateur'
        unique_together = ['user', 'content_type', 'object_id', 'interaction_type']
        indexes = [
            models.Index(fields=['user', 'interaction_type']),
            models.Index(fields=['content_type', 'object_id', 'interaction_type']),
            models.Index(fields=['created_at']),
            models.Index(fields=['interaction_type', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_interaction_type_display()} - {self.content_object}"
    
    def save(self, *args, **kwargs):
        # Mettre à jour le timestamp de modification
        self.updated_at = timezone.now()
        super().save(*args, **kwargs)


class UserRating(models.Model):
    """
    Modèle pour les évaluations numériques (notes, scores)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    
    # Contenu générique
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Évaluation
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Note de 1 à 5"
    )
    
    # Métadonnées
    review = models.TextField(blank=True, help_text="Avis détaillé (optionnel)")
    is_public = models.BooleanField(default=True, help_text="L'évaluation est-elle publique ?")
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'interactions_user_rating'
        verbose_name = 'Évaluation utilisateur'
        verbose_name_plural = 'Évaluations utilisateur'
        unique_together = ['user', 'content_type', 'object_id']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['rating']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.rating}/5 - {self.content_object}"


class UserBookmark(models.Model):
    """
    Modèle pour les marques-pages et favoris organisés
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    
    # Contenu générique
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Organisation
    folder = models.CharField(max_length=100, blank=True, help_text="Dossier de rangement")
    tags = models.JSONField(default=list, blank=True, help_text="Tags pour organiser")
    notes = models.TextField(blank=True, help_text="Notes personnelles")
    is_public = models.BooleanField(default=False, help_text="Le marque-page est-il public ?")
    
    # Métadonnées
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'interactions_user_bookmark'
        verbose_name = 'Marque-page utilisateur'
        verbose_name_plural = 'Marques-pages utilisateur'
        unique_together = ['user', 'content_type', 'object_id']
        indexes = [
            models.Index(fields=['user', 'folder']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['content_type', 'object_id']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.content_object} - {self.folder or 'Sans dossier'}"


class UserActivity(models.Model):
    """
    Modèle pour tracer l'activité des utilisateurs
    """
    ACTIVITY_TYPES = [
        # Activités de contenu
        ('article_read', 'Article lu'),
        ('article_liked', 'Article aimé'),
        ('article_shared', 'Article partagé'),
        ('comment_posted', 'Commentaire posté'),
        ('rating_given', 'Évaluation donnée'),
        
        # Activités de gestion
        ('feed_added', 'Flux ajouté'),
        ('collection_created', 'Collection créée'),
        ('category_created', 'Catégorie créée'),
        
        # Activités sociales
        ('user_followed', 'Utilisateur suivi'),
        ('invitation_sent', 'Invitation envoyée'),
        ('invitation_accepted', 'Invitation acceptée'),
        
        # Activités système
        ('login', 'Connexion'),
        ('logout', 'Déconnexion'),
        ('password_changed', 'Mot de passe changé'),
        ('profile_updated', 'Profil mis à jour'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    
    # Type d'activité
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)
    
    # Contenu associé (optionnel)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, blank=True, null=True)
    object_id = models.UUIDField(blank=True, null=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Détails de l'activité
    description = models.TextField(help_text="Description de l'activité")
    metadata = models.JSONField(default=dict, blank=True)
    
    # Contexte
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    session_key = models.CharField(max_length=40, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'interactions_user_activity'
        verbose_name = 'Activité utilisateur'
        verbose_name_plural = 'Activités utilisateur'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'activity_type']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['activity_type', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} - {self.created_at}"


class UserFollow(models.Model):
    """
    Modèle pour les relations de suivi entre utilisateurs
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    
    # Métadonnées
    is_mutual = models.BooleanField(default=False, help_text="Suivi mutuel")
    notifications_enabled = models.BooleanField(default=True, help_text="Notifications activées")
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'interactions_user_follow'
        verbose_name = 'Suivi utilisateur'
        verbose_name_plural = 'Suivis utilisateur'
        unique_together = ['follower', 'followed']
        indexes = [
            models.Index(fields=['follower', 'created_at']),
            models.Index(fields=['followed', 'created_at']),
            models.Index(fields=['is_mutual']),
        ]
    
    def __str__(self):
        return f"{self.follower.username} suit {self.followed.username}"
    
    def save(self, *args, **kwargs):
        # Vérifier si c'est un suivi mutuel
        if UserFollow.objects.filter(follower=self.followed, followed=self.follower).exists():
            self.is_mutual = True
            # Mettre à jour l'autre relation
            other_follow = UserFollow.objects.get(follower=self.followed, followed=self.follower)
            other_follow.is_mutual = True
            other_follow.save()
        
        super().save(*args, **kwargs)


class UserTag(models.Model):
    """
    Modèle pour les tags personnalisés des utilisateurs
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='personal_tags')
    
    # Contenu générique
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Tag
    tag = models.CharField(max_length=50, help_text="Tag personnalisé")
    color = models.CharField(max_length=7, blank=True, help_text="Couleur du tag (#RRGGBB)")
    
    # Métadonnées
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'interactions_user_tag'
        verbose_name = 'Tag utilisateur'
        verbose_name_plural = 'Tags utilisateur'
        unique_together = ['user', 'content_type', 'object_id', 'tag']
        indexes = [
            models.Index(fields=['user', 'tag']),
            models.Index(fields=['content_type', 'object_id']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.tag} - {self.content_object}"


class InteractionAnalytics(models.Model):
    """
    Modèle pour les analytics et statistiques des interactions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Contenu générique
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.UUIDField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Statistiques
    total_views = models.PositiveIntegerField(default=0)
    total_reads = models.PositiveIntegerField(default=0)
    total_likes = models.PositiveIntegerField(default=0)
    total_dislikes = models.PositiveIntegerField(default=0)
    total_favorites = models.PositiveIntegerField(default=0)
    total_bookmarks = models.PositiveIntegerField(default=0)
    total_shares = models.PositiveIntegerField(default=0)
    total_comments = models.PositiveIntegerField(default=0)
    total_ratings = models.PositiveIntegerField(default=0)
    
    # Scores moyens
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    
    # Métadonnées
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'interactions_analytics'
        verbose_name = 'Analytics d\'interaction'
        verbose_name_plural = 'Analytics d\'interactions'
        unique_together = ['content_type', 'object_id']
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['total_views']),
            models.Index(fields=['average_rating']),
        ]
    
    def __str__(self):
        return f"Analytics pour {self.content_object}"
    
    def update_stats(self):
        """Mettre à jour les statistiques basées sur les interactions réelles"""
        from .models import UserInteraction, UserRating
        
        # Compter les interactions
        interactions = UserInteraction.objects.filter(
            content_type=self.content_type,
            object_id=self.object_id
        )
        
        self.total_views = interactions.filter(interaction_type='view').count()
        self.total_reads = interactions.filter(interaction_type='read').count()
        self.total_likes = interactions.filter(interaction_type='like', value=True).count()
        self.total_dislikes = interactions.filter(interaction_type='dislike', value=True).count()
        self.total_favorites = interactions.filter(interaction_type='favorite', value=True).count()
        self.total_bookmarks = interactions.filter(interaction_type='bookmark', value=True).count()
        self.total_shares = interactions.filter(interaction_type='share').count()
        self.total_comments = interactions.filter(interaction_type='comment').count()
        
        # Calculer la note moyenne
        ratings = UserRating.objects.filter(
            content_type=self.content_type,
            object_id=self.object_id
        )
        if ratings.exists():
            self.total_ratings = ratings.count()
            self.average_rating = ratings.aggregate(avg=models.Avg('rating'))['avg']
        else:
            self.total_ratings = 0
            self.average_rating = 0.00
        
        self.save()
