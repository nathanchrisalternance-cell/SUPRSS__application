from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Category, CategoryHierarchy, CategoryPermission, 
    CategoryTag, CategoryCollection
)

User = get_user_model()


class UserMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les informations utilisateur"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        ref_name = "CategoryUserMinimal"


class CategoryMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les catégories"""
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon', 'color']
        ref_name = "CategoryMinimal"


class CategoryListSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la liste des catégories"""
    
    parent = CategoryMinimalSerializer(read_only=True)
    created_by = UserMinimalSerializer(read_only=True)
    full_path = serializers.CharField(read_only=True)
    depth_display = serializers.CharField(read_only=True)
    is_root = serializers.BooleanField(read_only=True)
    is_leaf = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'parent', 'icon', 'color',
            'image', 'is_active', 'is_public', 'sort_order',
            'feeds_count', 'articles_count', 'subcategories_count',
            'created_by', 'created_at', 'updated_at',
            'full_path', 'depth_display', 'is_root', 'is_leaf'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'feeds_count', 
            'articles_count', 'subcategories_count', 'full_path', 
            'depth_display', 'is_root', 'is_leaf'
        ]


class CategoryDetailSerializer(serializers.ModelSerializer):
    """Sérialiseur détaillé pour une catégorie"""
    
    parent = CategoryMinimalSerializer(read_only=True)
    children = CategoryMinimalSerializer(many=True, read_only=True)
    created_by = UserMinimalSerializer(read_only=True)
    full_path = serializers.CharField(read_only=True)
    depth_display = serializers.CharField(read_only=True)
    is_root = serializers.BooleanField(read_only=True)
    is_leaf = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'parent', 'children',
            'icon', 'color', 'image', 'is_active', 'is_public', 'sort_order',
            'feeds_count', 'articles_count', 'subcategories_count',
            'created_by', 'created_at', 'updated_at',
            'full_path', 'depth_display', 'is_root', 'is_leaf'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'feeds_count', 
            'articles_count', 'subcategories_count', 'full_path', 
            'depth_display', 'is_root', 'is_leaf'
        ]


class CategoryCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de catégories"""
    parent = serializers.CharField()
    
    class Meta:
        model = Category
        fields = [
            'name', 'slug', 'description', 'parent', 'icon', 'color',
            'image', 'is_active', 'is_public', 'sort_order'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que le slug est unique
        if Category.objects.filter(slug=data.get('slug')).exists():
            raise serializers.ValidationError("Une catégorie avec ce slug existe déjà.")
        
        # Vérifier que la catégorie parente est active
        parent = data.get('parent')
        if parent and not parent.is_active:
            raise serializers.ValidationError("La catégorie parente doit être active.")
        else:
            data['parent'] = None
        return data


class CategoryUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour de catégories"""
    
    class Meta:
        model = Category
        fields = [
            'name', 'slug', 'description', 'parent', 'icon', 'color',
            'image', 'is_active', 'is_public', 'sort_order'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que le slug reste unique
        if data.get('slug') and Category.objects.filter(slug=data['slug']).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Une catégorie avec ce slug existe déjà.")
        
        # Vérifier que la catégorie parente est active
        parent = data.get('parent')
        if parent and not parent.is_active:
            raise serializers.ValidationError("La catégorie parente doit être active.")
        
        # Empêcher qu'une catégorie devienne son propre parent
        if parent and parent.pk == self.instance.pk:
            raise serializers.ValidationError("Une catégorie ne peut pas être son propre parent.")
        
        # Empêcher qu'une catégorie devienne l'enfant d'un de ses descendants
        if parent and self.instance.is_descendant_of(parent):
            raise serializers.ValidationError("Une catégorie ne peut pas être l'enfant d'un de ses descendants.")
        
        return data


class CategoryTreeSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'arbre des catégories"""
    
    children = serializers.SerializerMethodField()
    full_path = serializers.CharField(read_only=True)
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'icon', 'color',
            'is_active', 'is_public', 'sort_order', 'children', 'full_path'
        ]
    
    def get_children(self, obj):
        """Récupère les enfants de la catégorie"""
        children = obj.get_children().filter(is_active=True)
        return CategoryTreeSerializer(children, many=True, context=self.context).data


class CategoryHierarchySerializer(serializers.ModelSerializer):
    """Sérialiseur pour les relations hiérarchiques"""
    
    parent = CategoryMinimalSerializer(read_only=True)
    child = CategoryMinimalSerializer(read_only=True)
    
    class Meta:
        model = CategoryHierarchy
        fields = [
            'id', 'parent', 'child', 'relationship_type', 'weight',
            'is_bidirectional', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CategoryHierarchyCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de relations hiérarchiques"""
    
    class Meta:
        model = CategoryHierarchy
        fields = [
            'parent', 'child', 'relationship_type', 'weight', 'is_bidirectional'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        parent = data.get('parent')
        child = data.get('child')
        
        # Empêcher qu'une catégorie soit liée à elle-même
        if parent == child:
            raise serializers.ValidationError("Une catégorie ne peut pas être liée à elle-même.")
        
        # Vérifier que les catégories sont actives
        if not parent.is_active:
            raise serializers.ValidationError("La catégorie parente doit être active.")
        
        if not child.is_active:
            raise serializers.ValidationError("La catégorie enfant doit être active.")
        
        return data


class CategoryPermissionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les permissions de catégories"""
    
    category = CategoryMinimalSerializer(read_only=True)
    user = UserMinimalSerializer(read_only=True)
    granted_by = UserMinimalSerializer(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    is_valid = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = CategoryPermission
        fields = [
            'id', 'category', 'user', 'permission_type', 'granted',
            'granted_by', 'granted_at', 'expires_at', 'is_expired', 'is_valid'
        ]
        read_only_fields = ['id', 'granted_by', 'granted_at', 'is_expired', 'is_valid']


class CategoryPermissionCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de permissions"""
    
    class Meta:
        model = CategoryPermission
        fields = [
            'category', 'user', 'permission_type', 'granted', 'expires_at'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que la catégorie est active
        if not data['category'].is_active:
            raise serializers.ValidationError("La catégorie doit être active.")
        
        # Vérifier que l'utilisateur n'a pas déjà cette permission
        existing_permission = CategoryPermission.objects.filter(
            category=data['category'],
            user=data['user'],
            permission_type=data['permission_type']
        ).first()
        
        if existing_permission:
            raise serializers.ValidationError("Cette permission existe déjà pour cet utilisateur.")
        
        return data


class CategoryTagSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les tags de catégories"""
    
    category = CategoryMinimalSerializer(read_only=True)
    created_by = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = CategoryTag
        fields = [
            'id', 'category', 'name', 'value', 'tag_type', 'is_public',
            'created_by', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']


class CategoryTagCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de tags"""
    
    class Meta:
        model = CategoryTag
        fields = ['name', 'value', 'tag_type', 'is_public']
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que le tag n'existe pas déjà pour cette catégorie
        category = self.context.get('category')
        if category:
            existing_tag = CategoryTag.objects.filter(
                category=category,
                name=data['name'],
                tag_type=data.get('tag_type', 'general')
            ).first()
            
            if existing_tag:
                raise serializers.ValidationError("Ce tag existe déjà pour cette catégorie.")
        
        return data


class CategoryCollectionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'association catégorie-collection"""
    
    category = CategoryMinimalSerializer(read_only=True)
    added_by = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = CategoryCollection
        fields = [
            'id', 'category', 'added_by', 'added_at', 'is_featured', 'notes'
        ]
        read_only_fields = ['id', 'added_by', 'added_at']


class CategoryCollectionCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'ajout de catégories aux collections"""
    
    class Meta:
        model = CategoryCollection
        fields = ['is_featured', 'notes']


class CategorySearchSerializer(serializers.Serializer):
    """Sérialiseur pour la recherche de catégories"""
    
    query = serializers.CharField(max_length=255, required=False, help_text="Recherche par nom ou description")
    parent = serializers.UUIDField(required=False, help_text="ID de la catégorie parente")
    is_active = serializers.BooleanField(required=False, help_text="Catégories actives uniquement")
    is_public = serializers.BooleanField(required=False, help_text="Catégories publiques uniquement")
    created_by = serializers.UUIDField(required=False, help_text="ID du créateur")
    has_feeds = serializers.BooleanField(required=False, help_text="Catégories avec des flux")
    has_articles = serializers.BooleanField(required=False, help_text="Catégories avec des articles")
    level = serializers.IntegerField(required=False, help_text="Niveau dans la hiérarchie")
    ordering = serializers.ChoiceField(
        choices=[
            ('name', 'Nom'),
            ('sort_order', 'Ordre de tri'),
            ('created_at', 'Date de création'),
            ('feeds_count', 'Nombre de flux'),
            ('articles_count', 'Nombre d\'articles'),
        ],
        default='sort_order',
        required=False
    )
    page = serializers.IntegerField(min_value=1, default=1, required=False)
    page_size = serializers.IntegerField(min_value=1, max_value=100, default=50, required=False)


class CategoryStatsSerializer(serializers.Serializer):
    """Sérialiseur pour les statistiques des catégories"""
    
    total_categories = serializers.IntegerField()
    root_categories_count = serializers.IntegerField()
    leaf_categories_count = serializers.IntegerField()
    active_categories_count = serializers.IntegerField()
    public_categories_count = serializers.IntegerField()
    categories_by_level = serializers.DictField()
    top_categories_by_feeds = serializers.ListField()
    top_categories_by_articles = serializers.ListField()
    categories_by_creator = serializers.DictField()


class CategoryExportSerializer(serializers.Serializer):
    """Sérialiseur pour l'export de catégories"""
    
    format = serializers.ChoiceField(choices=['json', 'csv', 'xml'], default='json')
    include_hierarchy = serializers.BooleanField(default=True)
    include_permissions = serializers.BooleanField(default=False)
    include_tags = serializers.BooleanField(default=True)
    include_statistics = serializers.BooleanField(default=True)
    categories = serializers.ListField(child=serializers.UUIDField(), required=False)
    levels = serializers.ListField(child=serializers.IntegerField(), required=False)
    is_active = serializers.BooleanField(required=False)
    is_public = serializers.BooleanField(required=False)


class CategoryImportSerializer(serializers.Serializer):
    """Sérialiseur pour l'import de catégories"""
    
    format = serializers.ChoiceField(choices=['json', 'csv', 'xml'], default='json')
    data = serializers.JSONField(required=True)
    update_existing = serializers.BooleanField(default=False)
    create_hierarchy = serializers.BooleanField(default=True)
    default_creator = serializers.UUIDField(required=False)
    default_is_active = serializers.BooleanField(default=True)
    default_is_public = serializers.BooleanField(default=True) 