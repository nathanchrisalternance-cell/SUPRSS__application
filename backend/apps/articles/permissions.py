from rest_framework import permissions
from django.contrib.auth import get_user_model
from apps.collections.models import Collection, CollectionMember

User = get_user_model()


class ArticlePermissionMixin:
    """
    Mixin pour les permissions des articles
    """
    
    def has_article_permission(self, request, view, obj):
        """Vérifie les permissions sur un article"""
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # L'utilisateur peut toujours voir ses propres articles
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                if self.can_access_collection(request.user, membership.collection):
                    return True
        
        return False
    
    def can_access_collection(self, user, collection):
        """Vérifie si l'utilisateur peut accéder à une collection"""
        if collection.visibility == 'public':
            return True
        
        if collection.visibility == 'private':
            return CollectionMember.objects.filter(
                collection=collection,
                user=user
            ).exists()
        
        return False


class IsArticleOwner(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est le propriétaire de l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier si l'utilisateur est le propriétaire via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                if membership.added_by == request.user:
                    return True
        
        return False


class CanReadArticle(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut lire l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # L'utilisateur peut toujours voir ses propres articles
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                collection = membership.collection
                
                # Collection publique
                if collection.visibility == 'public':
                    return True
                
                # Collection privée - vérifier l'appartenance
                if collection.visibility == 'private':
                    member = CollectionMember.objects.filter(
                        collection=collection,
                        user=request.user
                    ).first()
                    
                    if member and member.can_read:
                        return True
        
        return False


class CanEditArticle(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut modifier l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                collection = membership.collection
                member = CollectionMember.objects.filter(
                    collection=collection,
                    user=request.user
                ).first()
                
                if member and member.can_edit:
                    return True
        
        return False


class CanDeleteArticle(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut supprimer l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                collection = membership.collection
                member = CollectionMember.objects.filter(
                    collection=collection,
                    user=request.user
                ).first()
                
                if member and member.can_delete:
                    return True
        
        return False


class CanCommentArticle(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut commenter l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                collection = membership.collection
                member = CollectionMember.objects.filter(
                    collection=collection,
                    user=request.user
                ).first()
                
                if member and member.can_comment:
                    return True
        
        return False


class CanShareArticle(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut partager l'article
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # L'utilisateur peut toujours partager ses propres articles
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        # Vérifier les permissions via les collections
        if hasattr(obj, 'collection_memberships'):
            for membership in obj.collection_memberships.all():
                collection = membership.collection
                member = CollectionMember.objects.filter(
                    collection=collection,
                    user=request.user
                ).first()
                
                if member and member.can_share:
                    return True
        
        return False


class IsCommentOwner(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est le propriétaire du commentaire
    """
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Le propriétaire du commentaire peut le modifier/supprimer
        return obj.user == request.user


class CanModerateComments(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut modérer les commentaires
    """
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Les administrateurs ont tous les droits
        if request.user.is_staff:
            return True
        
        # Vérifier si l'utilisateur est modérateur d'une collection
        if hasattr(view, 'get_collection'):
            collection = view.get_collection()
            if collection:
                member = CollectionMember.objects.filter(
                    collection=collection,
                    user=request.user
                ).first()
                
                if member and member.role in ['admin', 'moderator']:
                    return True
        
        return False


class PublicArticleAccess(permissions.BasePermission):
    """
    Permission pour l'accès public aux articles
    """
    
    def has_permission(self, request, view):
        # Permettre l'accès public pour la lecture
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Requiert l'authentification pour les autres méthodes
        return request.user.is_authenticated 