import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from mptt.models import MPTTModel, TreeForeignKey
from mptt.managers import TreeManager

User = get_user_model()


class Category(MPTTModel):
    """
    Modèle principal pour les catégories hiérarchiques
    Utilise MPTT pour une gestion efficace de l'arborescence
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name="Nom de la catégorie")
    slug = models.SlugField(
        max_length=255, 
        unique=True, 
        verbose_name="Slug URL",
        help_text="Identifiant unique pour l'URL"
    )
    description = models.TextField(blank=True, verbose_name="Description")
    
    # Hiérarchie MPTT
    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name="Catégorie parente"
    )
    
    # Métadonnées
    icon = models.CharField(max_length=50, blank=True, verbose_name="Icône")
    color = models.CharField(
        max_length=7, 
        default='#007bff', 
        verbose_name="Couleur",
        help_text="Couleur hexadécimale (#RRGGBB)"
    )
    image = models.URLField(blank=True, verbose_name="Image de la catégorie")
    
    # Configuration
    is_active = models.BooleanField(default=True, verbose_name="Catégorie active")
    is_public = models.BooleanField(default=True, verbose_name="Catégorie publique")
    sort_order = models.PositiveIntegerField(
        default=0, 
        verbose_name="Ordre de tri",
        help_text="Ordre d'affichage dans les listes"
    )
    
    # Statistiques
    feeds_count = models.PositiveIntegerField(default=0, verbose_name="Nombre de flux")
    articles_count = models.PositiveIntegerField(default=0, verbose_name="Nombre d'articles")
    subcategories_count = models.PositiveIntegerField(default=0, verbose_name="Nombre de sous-catégories")
    
    # Métadonnées système
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_main_categories',
        verbose_name="Créé par"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    # Champs MPTT (gérés automatiquement)
    lft = models.PositiveIntegerField(editable=False, db_index=True)
    rght = models.PositiveIntegerField(editable=False, db_index=True)
    tree_id = models.PositiveIntegerField(editable=False, db_index=True)
    level = models.PositiveIntegerField(editable=False, db_index=True)
    
    objects = TreeManager()
    
    class Meta:
        db_table = 'categories_category'
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'
        ordering = ['sort_order', 'name']
        indexes = [
            models.Index(fields=['is_active', 'is_public']),
            models.Index(fields=['created_by', 'is_active']),
            models.Index(fields=['slug']),
        ]
    
    class MPTTMeta:
        order_insertion_by = ['sort_order', 'name']
    
    def __str__(self):
        return f"{'  ' * self.level}{self.name}"
    
    def get_absolute_url(self):
        return f"/categories/{self.slug}/"
    
    @property
    def full_path(self):
        """Retourne le chemin complet de la catégorie"""
        ancestors = self.get_ancestors(include_self=True)
        return ' > '.join([cat.name for cat in ancestors])
    
    @property
    def depth_display(self):
        """Retourne l'affichage de la profondeur"""
        return '  ' * self.level + self.name
    
    @property
    def is_root(self):
        """Vérifie si la catégorie est une racine"""
        return self.parent is None
    
    @property
    def is_leaf(self):
        """Vérifie si la catégorie est une feuille (pas d'enfants)"""
        return self.get_descendant_count() == 0
    
    def get_all_children(self, include_self=True):
        """Récupère tous les enfants récursivement"""
        if include_self:
            return self.get_descendants(include_self=True)
        return self.get_descendants(include_self=False)
    
    def get_all_parents(self, include_self=True):
        """Récupère tous les parents récursivement"""
        if include_self:
            return self.get_ancestors(include_self=True)
        return self.get_ancestors(include_self=False)
    
    def update_counts(self):
        """Met à jour les compteurs de la catégorie"""
        from apps.feeds.models import Feed
        from apps.articles.models import Article
        
        # Compter les flux directs
        self.feeds_count = Feed.objects.filter(category=self).count()
        
        # Compter les articles directs
        self.articles_count = Article.objects.filter(categories=self).count()
        
        # Compter les sous-catégories
        self.subcategories_count = self.get_descendant_count()
        
        self.save(update_fields=['feeds_count', 'articles_count', 'subcategories_count'])
    
    def get_total_feeds_count(self):
        """Retourne le nombre total de flux (incluant les sous-catégories)"""
        from apps.feeds.models import Feed
        
        # Flux directs
        direct_count = Feed.objects.filter(category=self).count()
        
        # Flux des sous-catégories
        descendant_categories = self.get_descendants(include_self=False)
        descendant_count = Feed.objects.filter(category__in=descendant_categories).count()
        
        return direct_count + descendant_count
    
    def get_total_articles_count(self):
        """Retourne le nombre total d'articles (incluant les sous-catégories)"""
        from apps.articles.models import Article
        
        # Articles directs
        direct_count = Article.objects.filter(categories=self).count()
        
        # Articles des sous-catégories
        descendant_categories = self.get_descendants(include_self=False)
        descendant_count = Article.objects.filter(categories__in=descendant_categories).count()
        
        return direct_count + descendant_count


class CategoryHierarchy(models.Model):
    """
    Modèle pour gérer les relations hiérarchiques complexes entre catégories
    Permet des relations multiples et des cycles contrôlés
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    parent = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='hierarchy_parents',
        verbose_name="Catégorie parente"
    )
    child = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='hierarchy_children',
        verbose_name="Catégorie enfant"
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=[
            ('hierarchy', 'Hiérarchie'),
            ('related', 'Liée'),
            ('cross_reference', 'Référence croisée'),
        ],
        default='hierarchy',
        verbose_name="Type de relation"
    )
    weight = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        verbose_name="Poids de la relation"
    )
    is_bidirectional = models.BooleanField(
        default=False,
        verbose_name="Relation bidirectionnelle"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    
    class Meta:
        db_table = 'categories_category_hierarchy'
        verbose_name = 'Relation hiérarchique'
        verbose_name_plural = 'Relations hiérarchiques'
        unique_together = ['parent', 'child', 'relationship_type']
        indexes = [
            models.Index(fields=['parent', 'relationship_type']),
            models.Index(fields=['child', 'relationship_type']),
        ]
    
    def __str__(self):
        return f"{self.parent.name} -> {self.child.name} ({self.get_relationship_type_display()})"


class CategoryPermission(models.Model):
    """
    Modèle pour gérer les permissions sur les catégories
    """
    PERMISSION_TYPES = [
        ('view', 'Voir'),
        ('edit', 'Modifier'),
        ('delete', 'Supprimer'),
        ('manage', 'Gérer'),
        ('publish', 'Publier'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='permissions',
        verbose_name="Catégorie"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='category_permissions',
        verbose_name="Utilisateur"
    )
    permission_type = models.CharField(
        max_length=20,
        choices=PERMISSION_TYPES,
        verbose_name="Type de permission"
    )
    granted = models.BooleanField(
        default=True,
        verbose_name="Permission accordée"
    )
    granted_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='granted_category_permissions',
        verbose_name="Accordé par"
    )
    granted_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'octroi")
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date d'expiration"
    )
    
    class Meta:
        db_table = 'categories_category_permission'
        verbose_name = 'Permission de catégorie'
        verbose_name_plural = 'Permissions de catégorie'
        unique_together = ['category', 'user', 'permission_type']
        indexes = [
            models.Index(fields=['category', 'permission_type']),
            models.Index(fields=['user', 'permission_type']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        status = "accordée" if self.granted else "refusée"
        return f"Permission {self.get_permission_type_display()} {status} à {self.user.username} sur {self.category.name}"
    
    @property
    def is_expired(self):
        """Vérifie si la permission a expiré"""
        if self.expires_at is None:
            return False
        return timezone.now() > self.expires_at
    
    @property
    def is_valid(self):
        """Vérifie si la permission est valide"""
        return self.granted and not self.is_expired


class CategoryTag(models.Model):
    """
    Modèle pour les tags associés aux catégories
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='tags',
        verbose_name="Catégorie"
    )
    name = models.CharField(max_length=100, verbose_name="Nom du tag")
    value = models.CharField(
        max_length=255, 
        blank=True, 
        verbose_name="Valeur du tag"
    )
    tag_type = models.CharField(
        max_length=50,
        default='general',
        verbose_name="Type de tag"
    )
    is_public = models.BooleanField(
        default=True,
        verbose_name="Tag public"
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_category_tags',
        verbose_name="Créé par"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    
    class Meta:
        db_table = 'categories_category_tag'
        verbose_name = 'Tag de catégorie'
        verbose_name_plural = 'Tags de catégorie'
        unique_together = ['category', 'name', 'tag_type']
        indexes = [
            models.Index(fields=['category', 'tag_type']),
            models.Index(fields=['name', 'tag_type']),
            models.Index(fields=['is_public']),
        ]
    
    def __str__(self):
        if self.value:
            return f"{self.name}: {self.value}"
        return self.name


class CategoryCollection(models.Model):
    """
    Modèle pour associer des catégories à des collections
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='collection_memberships',
        verbose_name="Catégorie"
    )
    collection = models.ForeignKey(
        'collections.Collection',
        on_delete=models.CASCADE,
        related_name='category_memberships',
        verbose_name="Collection"
    )
    added_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='added_categories',
        verbose_name="Ajouté par"
    )
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Date d'ajout")
    is_featured = models.BooleanField(
        default=False,
        verbose_name="Catégorie mise en avant"
    )
    notes = models.TextField(
        blank=True,
        verbose_name="Notes"
    )
    
    class Meta:
        db_table = 'categories_category_collection'
        verbose_name = 'Catégorie dans collection'
        verbose_name_plural = 'Catégories dans collections'
        unique_together = ['category', 'collection']
        indexes = [
            models.Index(fields=['collection', 'added_at']),
            models.Index(fields=['category', 'collection']),
        ]
    
    def __str__(self):
        return f"{self.category.name} dans {self.collection.name}"
