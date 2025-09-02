import uuid
import hashlib
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from django.urls import reverse


class FeedCategory(models.Model):
    """Catégorie pour organiser les flux RSS"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name="Nom")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="Slug")
    description = models.TextField(blank=True, verbose_name="Description")
    color = models.CharField(
        max_length=7, 
        default='#6c757d', 
        verbose_name="Couleur",
        help_text="Couleur hexadécimale (#RRGGBB)"
    )
    icon = models.CharField(max_length=50, blank=True, verbose_name="Icône")
    
    # Hiérarchie
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='children',
        verbose_name="Catégorie parente"
    )
    
    # Métadonnées
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_categories',
        verbose_name="Créé par"
    )
    is_active = models.BooleanField(default=True, verbose_name="Active")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        verbose_name = "Catégorie de flux"
        verbose_name_plural = "Catégories de flux"
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['parent', 'is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('feeds:category-detail', kwargs={'slug': self.slug})
    
    def get_full_path(self):
        """Obtenir le chemin complet de la catégorie"""
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name
    
    def get_descendants(self):
        """Obtenir tous les descendants de la catégorie"""
        descendants = []
        for child in self.children.all():
            descendants.append(child)
            descendants.extend(child.get_descendants())
        return descendants
    
    def get_ancestors(self):
        """Obtenir tous les ancêtres de la catégorie"""
        ancestors = []
        if self.parent:
            ancestors.append(self.parent)
            ancestors.extend(self.parent.get_ancestors())
        return ancestors
    
    def update_counts(self):
        """Mettre à jour les compteurs de la catégorie (version simplifiée)
        Compat: ne persiste rien sur ce modèle, retourne juste le nombre de feeds.
        """
        from apps.feeds.models import Feed
        
        # Compter les flux directs
        feeds_count = Feed.objects.filter(category=self).count()
        return feeds_count



class FeedSource(models.Model):
    """Source d'un flux RSS (site web, blog, etc.)"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name="Nom du site")
    url = models.URLField(
        max_length=500, 
        verbose_name="URL du site",
        validators=[URLValidator()]
    )
    description = models.TextField(blank=True, verbose_name="Description")
    
    # Informations du site
    language = models.CharField(max_length=10, blank=True, verbose_name="Langue")
    country = models.CharField(max_length=2, blank=True, verbose_name="Pays")
    timezone = models.CharField(max_length=50, blank=True, verbose_name="Fuseau horaire")
    
    # Métadonnées techniques
    last_checked = models.DateTimeField(null=True, blank=True, verbose_name="Dernière vérification")
    is_active = models.BooleanField(default=True, verbose_name="Source active")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        verbose_name = "Source de flux"
        verbose_name_plural = "Sources de flux"
        ordering = ['name']
        indexes = [
            models.Index(fields=['url']),
            models.Index(fields=['is_active', 'last_checked']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('feeds:source-detail', kwargs={'pk': self.id})


class Feed(models.Model):
    """Flux RSS principal"""
    
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('error', 'Erreur'),
        ('pending', 'En attente'),
    ]
    
    UPDATE_FREQUENCY_CHOICES = [
        (5, '5 minutes'),
        (15, '15 minutes'),
        (30, '30 minutes'),
        (60, '1 heure'),
        (180, '3 heures'),
        (360, '6 heures'),
        (720, '12 heures'),
        (1440, '1 jour'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200, verbose_name="Titre du flux")
    url = models.URLField(
        max_length=500, 
        verbose_name="URL du flux RSS",
        validators=[URLValidator()]
    )
    description = models.TextField(blank=True, verbose_name="Description")
    
    # Relations
    source = models.ForeignKey(
        FeedSource,
        on_delete=models.CASCADE,
        related_name='feeds',
        verbose_name="Source"
    )
    category = models.ForeignKey(
        FeedCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feeds',
        verbose_name="Catégorie"
    )
    collections = models.ManyToManyField(
        'collections.Collection',
        through='FeedCollection',
        related_name='feeds',
        verbose_name="Collections"
    )
    
    # Configuration
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name="Statut"
    )
    update_frequency = models.IntegerField(
        choices=UPDATE_FREQUENCY_CHOICES,
        default=60,
        verbose_name="Fréquence de mise à jour (minutes)"
    )
    max_articles = models.PositiveIntegerField(
        default=100,
        verbose_name="Nombre maximum d'articles à conserver"
    )
    
    # Métadonnées RSS
    feed_type = models.CharField(max_length=20, blank=True, verbose_name="Type de flux")
    language = models.CharField(max_length=10, blank=True, verbose_name="Langue")
    last_modified = models.DateTimeField(null=True, blank=True, verbose_name="Dernière modification")
    etag = models.CharField(max_length=255, blank=True, verbose_name="ETag")
    
    # Statistiques
    articles_count = models.PositiveIntegerField(default=0, verbose_name="Nombre d'articles")
    last_fetch = models.DateTimeField(null=True, blank=True, verbose_name="Dernière récupération")
    next_fetch = models.DateTimeField(null=True, blank=True, verbose_name="Prochaine récupération")
    error_count = models.PositiveIntegerField(default=0, verbose_name="Nombre d'erreurs")
    last_error = models.TextField(blank=True, verbose_name="Dernière erreur")
    
    # Métadonnées
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_feeds',
        verbose_name="Créé par"
    )
    is_active = models.BooleanField(default=True, verbose_name="Flux actif")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    class Meta:
        verbose_name = "Flux RSS"
        verbose_name_plural = "Flux RSS"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['url']),
            models.Index(fields=['status', 'is_active']),
            models.Index(fields=['next_fetch']),
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('feeds:feed-detail', kwargs={'pk': self.id})
    
    def clean(self):
        """Validation personnalisée"""
        if self.url:
            # Vérifier que l'URL n'est pas déjà utilisée
            existing = Feed.objects.filter(url=self.url)
            if self.pk:
                existing = existing.exclude(pk=self.pk)
            if existing.exists():
                raise ValidationError("Un flux avec cette URL existe déjà.")
    
    def update_next_fetch(self):
        """Mettre à jour la prochaine date de récupération"""
        if self.update_frequency:
            self.next_fetch = timezone.now() + timezone.timedelta(minutes=self.update_frequency)
            self.save(update_fields=['next_fetch'])
    
    def mark_as_fetched(self, success=True, error_message=""):
        """Marquer le flux comme récupéré"""
        self.last_fetch = timezone.now()
        if success:
            self.status = 'active'
            self.error_count = 0
            self.last_error = ""
        else:
            self.status = 'error'
            self.error_count += 1
            self.last_error = error_message
        self.update_next_fetch()
        self.save()
    
    def get_collections_count(self):
        """Obtenir le nombre de collections utilisant ce flux"""
        return self.collections.count()


class FeedCollection(models.Model):
    """Relation many-to-many entre Feed et Collection avec métadonnées"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    feed = models.ForeignKey(Feed, on_delete=models.CASCADE, verbose_name="Flux")
    collection = models.ForeignKey(
        'collections.Collection', 
        on_delete=models.CASCADE, 
        verbose_name="Collection"
    )
    
    # Configuration spécifique à la collection
    is_active = models.BooleanField(default=True, verbose_name="Actif dans la collection")
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='added_feeds',
        verbose_name="Ajouté par"
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'ajout")
    
    class Meta:
        verbose_name = "Flux dans collection"
        verbose_name_plural = "Flux dans collections"
        unique_together = ['feed', 'collection']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.feed.title} dans {self.collection.name}"


class FeedSubscription(models.Model):
    """Abonnement d'un utilisateur à un flux"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feed_subscriptions',
        verbose_name="Utilisateur"
    )
    feed = models.ForeignKey(
        Feed,
        on_delete=models.CASCADE,
        related_name='subscriptions',
        verbose_name="Flux"
    )
    
    # Préférences de l'utilisateur
    is_active = models.BooleanField(default=True, verbose_name="Abonnement actif")
    notify_on_new_articles = models.BooleanField(default=True, verbose_name="Notifications")
    auto_mark_read = models.BooleanField(default=False, verbose_name="Marquer automatiquement comme lu")
    
    # Métadonnées
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'abonnement")
    last_read = models.DateTimeField(null=True, blank=True, verbose_name="Dernière lecture")
    
    class Meta:
        verbose_name = "Abonnement au flux"
        verbose_name_plural = "Abonnements aux flux"
        unique_together = ['user', 'feed']
        ordering = ['-subscribed_at']
    
    def __str__(self):
        return f"{self.user.username} → {self.feed.title}"
