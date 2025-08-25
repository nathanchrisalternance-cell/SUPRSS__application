from rest_framework import permissions
from django.contrib.auth import get_user_model
from .models import Category, CategoryPermission

User = get_user_model()


class CategoryPermissionMixin:
    """
    Mixin pour les permissions des catégories
    """
    
    def has_category_permission(self, request, view, obj, permission_type='view'):
        """Vérifie les permissions sur une catégorie"""
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie a tous les droits
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type=permission_type
            )
            return permission.is_valid
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            return self.has_category_permission(request, view, obj.parent, permission_type)
        
        # Par défaut, les catégories publiques sont visibles
        if permission_type == 'view' and obj.is_public:
            return True
        
        return False


class CanViewCategory(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut voir la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie peut toujours la voir
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type='view'
            )
            if permission.is_valid:
                return True
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='view'
            ).first()
            if parent_permission and parent_permission.is_valid:
                return True
        
        # Les catégories publiques sont visibles par tous
        return obj.is_public


class CanEditCategory(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut modifier la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie peut toujours la modifier
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type='edit'
            )
            if permission.is_valid:
                return True
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='edit'
            ).first()
            if parent_permission and parent_permission.is_valid:
                return True
        
        return False


class CanDeleteCategory(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut supprimer la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie peut toujours la supprimer
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type='delete'
            )
            if permission.is_valid:
                return True
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='delete'
            ).first()
            if parent_permission and parent_permission.is_valid:
                return True
        
        return False


class CanManageCategory(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut gérer la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie peut toujours la gérer
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type='manage'
            )
            if permission.is_valid:
                return True
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='manage'
            ).first()
            if parent_permission and parent_permission.is_valid:
                return True
        
        return False


class CanPublishCategory(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut publier la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie peut toujours la publier
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions explicites
        try:
            permission = CategoryPermission.objects.get(
                category=obj,
                user=request.user,
                permission_type='publish'
            )
            if permission.is_valid:
                return True
        except CategoryPermission.DoesNotExist:
            pass
        
        # Vérifier les permissions héritées des catégories parentes
        if obj.parent:
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='publish'
            ).first()
            if parent_permission and parent_permission.is_valid:
                return True
        
        return False


class IsCategoryOwner(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est le propriétaire de la catégorie
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur de la catégorie est le propriétaire
        return obj.created_by == request.user


class PublicCategoryAccess(permissions.BasePermission):
    """
    Permission pour l'accès public aux catégories
    """
    
    def has_permission(self, request, view):
        # Permettre l'accès public pour la lecture
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Requiert l'authentification pour les autres méthodes
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Permettre l'accès public pour la lecture
        if request.method in permissions.SAFE_METHODS:
            return obj.is_public or request.user.is_authenticated
        
        # Requiert l'authentification pour les autres méthodes
        return request.user.is_authenticated


class CategoryHierarchyPermission(permissions.BasePermission):
    """
    Permission pour la gestion des relations hiérarchiques
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Seuls les utilisateurs avec des permissions de gestion peuvent modifier la hiérarchie
        return True  # À affiner selon les besoins
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier les permissions sur les catégories impliquées
        from .models import CategoryHierarchy
        
        if isinstance(obj, CategoryHierarchy):
            # Vérifier les permissions sur la catégorie parente
            parent_permission = CategoryPermission.objects.filter(
                category=obj.parent,
                user=request.user,
                permission_type='manage'
            ).first()
            
            if parent_permission and parent_permission.is_valid:
                return True
        
        return False


class CategoryTagPermission(permissions.BasePermission):
    """
    Permission pour la gestion des tags de catégories
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        return True
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le créateur du tag peut le modifier
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions sur la catégorie
        category_permission = CategoryPermission.objects.filter(
            category=obj.category,
            user=request.user,
            permission_type='edit'
        ).first()
        
        if category_permission and category_permission.is_valid:
            return True
        
        return False 