from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from mptt.admin import MPTTModelAdmin, DraggableMPTTAdmin
from .models import (
    Category, CategoryHierarchy, CategoryPermission, 
    CategoryTag, CategoryCollection
)


@admin.register(Category)
class CategoryAdmin(DraggableMPTTAdmin):
    """
    Interface d'administration pour les catégories avec support MPTT
    """
    list_display = [
        'tree_actions', 'indented_title', 'slug', 'is_active', 
        'is_public', 'feeds_count', 'articles_count', 'created_by'
    ]
    list_display_links = ['indented_title']
    list_filter = [
        'is_active', 'is_public', 'created_at', 'updated_at'
    ]
    search_fields = ['name', 'description', 'slug']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'feeds_count', 
        'articles_count', 'subcategories_count', 'lft', 'rght', 
        'tree_id', 'level'
    ]
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'slug', 'description', 'parent')
        }),
        ('Apparence', {
            'fields': ('icon', 'color', 'image'),
            'classes': ('collapse',)
        }),
        ('Configuration', {
            'fields': ('is_active', 'is_public', 'sort_order')
        }),
        ('Système', {
            'fields': ('id', 'created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Statistiques', {
            'fields': ('feeds_count', 'articles_count', 'subcategories_count'),
            'classes': ('collapse',)
        }),
        ('MPTT', {
            'fields': ('lft', 'rght', 'tree_id', 'level'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('parent', 'created_by')
    
    actions = ['activate_categories', 'deactivate_categories', 'make_public', 'make_private', 'update_counts']
    
    def activate_categories(self, request, queryset):
        """Activer les catégories sélectionnées"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} catégories ont été activées.')
    activate_categories.short_description = "Activer les catégories"
    
    def deactivate_categories(self, request, queryset):
        """Désactiver les catégories sélectionnées"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} catégories ont été désactivées.')
    deactivate_categories.short_description = "Désactiver les catégories"
    
    def make_public(self, request, queryset):
        """Rendre les catégories sélectionnées publiques"""
        updated = queryset.update(is_public=True)
        self.message_user(request, f'{updated} catégories ont été rendues publiques.')
    make_public.short_description = "Rendre publiques"
    
    def make_private(self, request, queryset):
        """Rendre les catégories sélectionnées privées"""
        updated = queryset.update(is_public=False)
        self.message_user(request, f'{updated} catégories ont été rendues privées.')
    make_private.short_description = "Rendre privées"
    
    def update_counts(self, request, queryset):
        """Mettre à jour les compteurs des catégories sélectionnées"""
        for category in queryset:
            category.update_counts()
        self.message_user(request, f'Les compteurs de {queryset.count()} catégories ont été mis à jour.')
    update_counts.short_description = "Mettre à jour les compteurs"


@admin.register(CategoryHierarchy)
class CategoryHierarchyAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour les relations hiérarchiques
    """
    list_display = [
        'parent', 'child', 'relationship_type', 'weight', 
        'is_bidirectional', 'created_at'
    ]
    list_filter = ['relationship_type', 'is_bidirectional', 'created_at']
    search_fields = ['parent__name', 'child__name']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Relation', {
            'fields': ('parent', 'child', 'relationship_type')
        }),
        ('Configuration', {
            'fields': ('weight', 'is_bidirectional')
        }),
        ('Système', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('parent', 'child')


@admin.register(CategoryPermission)
class CategoryPermissionAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour les permissions de catégories
    """
    list_display = [
        'category', 'user', 'permission_type', 'granted', 
        'granted_by', 'is_expired', 'is_valid', 'granted_at'
    ]
    list_filter = [
        'permission_type', 'granted', 'granted_at', 'expires_at'
    ]
    search_fields = ['category__name', 'user__username', 'granted_by__username']
    readonly_fields = ['id', 'granted_at', 'is_expired', 'is_valid']
    
    fieldsets = (
        ('Permission', {
            'fields': ('category', 'user', 'permission_type', 'granted')
        }),
        ('Octroi', {
            'fields': ('granted_by', 'expires_at')
        }),
        ('Système', {
            'fields': ('id', 'granted_at', 'is_expired', 'is_valid'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('category', 'user', 'granted_by')
    
    actions = ['grant_permissions', 'revoke_permissions', 'extend_permissions']
    
    def grant_permissions(self, request, queryset):
        """Accorder les permissions sélectionnées"""
        updated = queryset.update(granted=True)
        self.message_user(request, f'{updated} permissions ont été accordées.')
    grant_permissions.short_description = "Accorder les permissions"
    
    def revoke_permissions(self, request, queryset):
        """Révoquer les permissions sélectionnées"""
        updated = queryset.update(granted=False)
        self.message_user(request, f'{updated} permissions ont été révoquées.')
    revoke_permissions.short_description = "Révoquer les permissions"
    
    def extend_permissions(self, request, queryset):
        """Étendre les permissions sélectionnées"""
        # Logique pour étendre les permissions
        self.message_user(request, f'Extension des permissions en cours de développement.')
    extend_permissions.short_description = "Étendre les permissions"


@admin.register(CategoryTag)
class CategoryTagAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour les tags de catégories
    """
    list_display = [
        'category', 'name', 'value', 'tag_type', 'is_public', 
        'created_by', 'created_at'
    ]
    list_filter = ['tag_type', 'is_public', 'created_at']
    search_fields = ['category__name', 'name', 'value', 'created_by__username']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Tag', {
            'fields': ('category', 'name', 'value', 'tag_type')
        }),
        ('Configuration', {
            'fields': ('is_public',)
        }),
        ('Système', {
            'fields': ('id', 'created_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('category', 'created_by')
    
    actions = ['make_public', 'make_private']
    
    def make_public(self, request, queryset):
        """Rendre les tags sélectionnés publics"""
        updated = queryset.update(is_public=True)
        self.message_user(request, f'{updated} tags ont été rendus publics.')
    make_public.short_description = "Rendre publics"
    
    def make_private(self, request, queryset):
        """Rendre les tags sélectionnés privés"""
        updated = queryset.update(is_public=False)
        self.message_user(request, f'{updated} tags ont été rendus privés.')
    make_private.short_description = "Rendre privés"


@admin.register(CategoryCollection)
class CategoryCollectionAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour l'association catégories-collections
    """
    list_display = [
        'category', 'collection', 'added_by', 'is_featured', 
        'added_at', 'category_name', 'collection_name'
    ]
    list_filter = ['is_featured', 'added_at']
    search_fields = ['category__name', 'collection__name', 'added_by__username']
    readonly_fields = ['id', 'added_at']
    
    def category_name(self, obj):
        """Affiche le nom de la catégorie"""
        return obj.category.name
    category_name.short_description = 'Catégorie'
    
    def collection_name(self, obj):
        """Affiche le nom de la collection"""
        return obj.collection.name
    collection_name.short_description = 'Collection'
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('category', 'collection', 'added_by')
    
    actions = ['toggle_featured']
    
    def toggle_featured(self, request, queryset):
        """Basculer le statut "mis en avant" des catégories sélectionnées"""
        for obj in queryset:
            obj.is_featured = not obj.is_featured
            obj.save()
        self.message_user(request, f'Le statut "mis en avant" a été basculé pour {queryset.count()} catégories.')
    toggle_featured.short_description = "Basculer le statut 'mis en avant'"
