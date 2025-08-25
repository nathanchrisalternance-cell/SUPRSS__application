import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.feeds.models import Feed, FeedCategory
from apps.collections.models import Collection

User = get_user_model()


class Article(models.Model):
    """
    Modèle principal pour stocker les articles RSS de manière persistante
    """
    STATUS_CHOICES = [
        ('draft', 'Brouillon'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
        ('deleted', 'Supprimé'),
    ]
    
    CONTENT_TYPE_CHOICES = [
        ('text', 'Texte'),
        ('html', 'HTML'),
        ('markdown', 'Markdown'),
        ('rich_text', 'Rich Text'),
    ]
    
    # Identifiants
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    guid = models.CharField(max_length=500, unique=True, help_text="GUID unique de l'article RSS")
    external_id = models.CharField(max_length=255, blank=True, null=True, help_text="ID externe si disponible")
    
    # Métadonnées de base
    title = models.CharField(max_length=500, help_text="Titre de l'article")
    description = models.TextField(blank=True, null=True, help_text="Description/résumé de l'article")
    content = models.TextField(blank=True, null=True, help_text="Contenu complet de l'article")
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='html')
    
    # Liens
    link = models.URLField(max_length=1000, help_text="Lien vers l'article original")
    image_url = models.URLField(max_length=1000, blank=True, null=True, help_text="URL de l'image principale")
    audio_url = models.URLField(max_length=1000, blank=True, null=True, help_text="URL de l'audio si podcast")
    video_url = models.URLField(max_length=1000, blank=True, null=True, help_text="URL de la vidéo si disponible")
    
    # Auteur et source
    author = models.CharField(max_length=255, blank=True, null=True, help_text="Nom de l'auteur")
    author_email = models.EmailField(blank=True, null=True, help_text="Email de l'auteur")
    author_url = models.URLField(max_length=1000, blank=True, null=True, help_text="URL de l'auteur")
    
    # Dates
    published_date = models.DateTimeField(help_text="Date de publication originale")
    updated_date = models.DateTimeField(blank=True, null=True, help_text="Date de dernière modification")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Date de création en base")
    updated_at = models.DateTimeField(auto_now=True, help_text="Date de dernière mise à jour")
    
    # Relations
    feed = models.ForeignKey(Feed, on_delete=models.CASCADE, related_name='articles', help_text="Flux RSS source")
    categories = models.ManyToManyField(FeedCategory, blank=True, related_name='articles', help_text="Catégories de l'article")
    
    # Statut et métadonnées
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='published')
    language = models.CharField(max_length=10, blank=True, null=True, help_text="Langue de l'article")
    tags = models.JSONField(default=list, blank=True, help_text="Tags associés à l'article")
    
    # Métadonnées techniques
    word_count = models.PositiveIntegerField(default=0, help_text="Nombre de mots dans le contenu")
    reading_time = models.PositiveIntegerField(default=0, help_text="Temps de lecture estimé en minutes")
    is_encrypted = models.BooleanField(default=False, help_text="L'article est-il chiffré ?")
    
    # Statistiques
    view_count = models.PositiveIntegerField(default=0, help_text="Nombre de vues")
    share_count = models.PositiveIntegerField(default=0, help_text="Nombre de partages")
    comment_count = models.PositiveIntegerField(default=0, help_text="Nombre de commentaires")
    
    class Meta:
        db_table = 'articles_article'
        verbose_name = 'Article'
        verbose_name_plural = 'Articles'
        ordering = ['-published_date', '-created_at']
        indexes = [
            models.Index(fields=['published_date']),
            models.Index(fields=['created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['feed']),
            models.Index(fields=['guid']),
            models.Index(fields=['title']),
        ]
    
    def __str__(self):
        return f"{self.title[:50]}... ({self.feed.title})"
    
    def save(self, *args, **kwargs):
        # Calculer le nombre de mots et le temps de lecture
        if self.content:
            self.word_count = len(self.content.split())
            self.reading_time = max(1, self.word_count // 200)  # 200 mots par minute
        super().save(*args, **kwargs)
    
    @property
    def is_recent(self):
        """Vérifie si l'article a été publié dans les dernières 24h"""
        return self.published_date >= timezone.now() - timezone.timedelta(days=1)
    
    @property
    def is_popular(self):
        """Vérifie si l'article est populaire (plus de 100 vues)"""
        return self.view_count > 100


class ArticleContent(models.Model):
    """
    Modèle pour stocker différentes versions du contenu d'un article
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='content_versions')
    content_type = models.CharField(max_length=20, choices=Article.CONTENT_TYPE_CHOICES)
    content = models.TextField()
    language = models.CharField(max_length=10, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_primary = models.BooleanField(default=False, help_text="Version principale du contenu")
    
    class Meta:
        db_table = 'articles_article_content'
        verbose_name = 'Version de contenu'
        verbose_name_plural = 'Versions de contenu'
        unique_together = ['article', 'content_type', 'language']
    
    def __str__(self):
        return f"{self.article.title} - {self.content_type} ({self.language})"


class ArticleInteraction(models.Model):
    """
    Modèle pour gérer les interactions utilisateur avec les articles
    """
    INTERACTION_TYPES = [
        ('view', 'Vue'),
        ('read', 'Lu'),
        ('favorite', 'Favori'),
        ('bookmark', 'Marque-page'),
        ('share', 'Partage'),
        ('like', 'J\'aime'),
        ('dislike', 'Je n\'aime pas'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='article_interactions')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='user_interactions')
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    value = models.BooleanField(default=True, help_text="Valeur de l'interaction (True/False)")
    metadata = models.JSONField(default=dict, blank=True, help_text="Métadonnées supplémentaires")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'articles_article_interaction'
        verbose_name = 'Interaction utilisateur'
        verbose_name_plural = 'Interactions utilisateur'
        unique_together = ['user', 'article', 'interaction_type']
        indexes = [
            models.Index(fields=['user', 'interaction_type']),
            models.Index(fields=['article', 'interaction_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.interaction_type} - {self.article.title[:30]}"


class ArticleComment(models.Model):
    """
    Modèle pour les commentaires sur les articles
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='article_comments')
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, related_name='replies')
    content = models.TextField()
    is_public = models.BooleanField(default=True, help_text="Le commentaire est-il public ?")
    is_moderated = models.BooleanField(default=False, help_text="Le commentaire a-t-il été modéré ?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'articles_article_comment'
        verbose_name = 'Commentaire'
        verbose_name_plural = 'Commentaires'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['article', 'created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['parent_comment']),
        ]
    
    def __str__(self):
        return f"Commentaire de {self.user.username} sur {self.article.title[:30]}"
    
    @property
    def reply_count(self):
        """Nombre de réponses à ce commentaire"""
        return self.replies.count()


class ArticleShare(models.Model):
    """
    Modèle pour gérer le partage d'articles
    """
    SHARE_TYPES = [
        ('collection', 'Collection'),
        ('email', 'Email'),
        ('social', 'Réseau social'),
        ('link', 'Lien direct'),
        ('export', 'Export'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='shares')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='article_shares')
    share_type = models.CharField(max_length=20, choices=SHARE_TYPES)
    target = models.CharField(max_length=255, blank=True, null=True, help_text="Cible du partage (email, collection, etc.)")
    metadata = models.JSONField(default=dict, blank=True, help_text="Métadonnées du partage")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'articles_article_share'
        verbose_name = 'Partage d\'article'
        verbose_name_plural = 'Partages d\'articles'
        indexes = [
            models.Index(fields=['article', 'share_type']),
            models.Index(fields=['user', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} a partagé {self.article.title[:30]} via {self.share_type}"


class ArticleCollection(models.Model):
    """
    Modèle pour associer des articles à des collections
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='collection_memberships')
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='article_memberships')
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='added_articles')
    added_at = models.DateTimeField(auto_now_add=True)
    is_featured = models.BooleanField(default=False, help_text="Article mis en avant dans la collection")
    notes = models.TextField(blank=True, null=True, help_text="Notes personnelles sur l'article")
    
    class Meta:
        db_table = 'articles_article_collection'
        verbose_name = 'Article dans collection'
        verbose_name_plural = 'Articles dans collections'
        unique_together = ['article', 'collection']
        indexes = [
            models.Index(fields=['collection', 'added_at']),
            models.Index(fields=['article', 'collection']),
        ]
    
    def __str__(self):
        return f"{self.article.title[:30]} dans {self.collection.name}"
