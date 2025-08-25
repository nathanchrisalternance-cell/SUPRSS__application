from rest_framework import permissions
from django.shortcuts import get_object_or_404
from .models import Feed, FeedCategory, FeedSource, FeedCollection


class IsFeedOwner(permissions.BasePermission):
    """Permission pour vérifier si l'utilisateur est le propriétaire du flux"""
    
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        return False


class CanAccessFeed(permissions.BasePermission):
    """Permission pour vérifier si l'utilisateur peut accéder au flux"""
    
    def has_object_permission(self, request, view, obj):
        # Le propriétaire a toujours accès
        if obj.created_by == request.user:
            return True
        
        # Vérifier si l'utilisateur est membre d'une collection contenant ce flux
        user_collections = request.user.collection_memberships.filter(
            status='accepted'
        ).values_list('collection_id', flat=True)
        
        return obj.collections.filter(id__in=user_collections).exists()


class CanAddFeedToCollection(permissions.BasePermission):
    """Permission pour ajouter un flux à une collection"""
    
    def has_permission(self, request, view):
        collection_id = request.data.get('collection_id') or view.kwargs.get('collection_id')
        if not collection_id:
            return False
        
        try:
            from apps.collections.models import Collection
            collection = Collection.objects.get(id=collection_id)
            return collection.can_add_feeds(request.user)
        except Collection.DoesNotExist:
            return False


class CanManageFeedInCollection(permissions.BasePermission):
    """Permission pour gérer un flux dans une collection"""
    
    def has_object_permission(self, request, view, obj):
        # Vérifier si l'utilisateur peut gérer les flux dans la collection
        collection = obj.collection
        return collection.can_edit(request.user)


class IsCategoryOwner(permissions.BasePermission):
    """Permission pour vérifier si l'utilisateur est le propriétaire de la catégorie"""
    
    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user


class CanSubscribeToFeed(permissions.BasePermission):
    """Permission pour s'abonner à un flux"""
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur peut s'abonner à un flux s'il peut y accéder
        if obj.created_by == request.user:
            return True
        
        # Vérifier si l'utilisateur est membre d'une collection contenant ce flux
        user_collections = request.user.collection_memberships.filter(
            status='accepted'
        ).values_list('collection_id', flat=True)
        
        return obj.collections.filter(id__in=user_collections).exists()


class FeedPermissionMixin:
    """Mixin pour faciliter la gestion des permissions sur les flux"""
    
    def get_feed(self):
        """Récupérer le flux depuis l'objet ou l'URL"""
        if hasattr(self, 'get_object'):
            obj = self.get_object()
            if hasattr(obj, 'feed'):
                return obj.feed
            elif isinstance(obj, Feed):
                return obj
        
        # Essayer de récupérer depuis l'URL
        feed_id = self.kwargs.get('feed_id') or self.kwargs.get('pk')
        if feed_id:
            return get_object_or_404(Feed, id=feed_id)
        
        return None
    
    def check_feed_permission(self, user, permission_type):
        """Vérifier une permission spécifique sur le flux"""
        feed = self.get_feed()
        if not feed:
            return False
        
        permission_methods = {
            'read': lambda u: feed.created_by == u or feed.collections.filter(
                members__user=u, members__status='accepted'
            ).exists(),
            'edit': lambda u: feed.created_by == u,
            'delete': lambda u: feed.created_by == u,
            'subscribe': lambda u: feed.created_by == u or feed.collections.filter(
                members__user=u, members__status='accepted'
            ).exists(),
        }
        
        permission_method = permission_methods.get(permission_type)
        if permission_method:
            return permission_method(user)
        
        return False


class PublicFeedAccess(permissions.BasePermission):
    """Permission pour accéder aux flux publics"""
    
    def has_permission(self, request, view):
        # Permettre l'accès en lecture seule aux flux publics
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Permettre l'accès en lecture seule aux flux publics
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Pour les modifications, vérifier les permissions normales
        if obj.created_by == request.user:
            return True
        
        # Vérifier les permissions de collection
        user_collections = request.user.collection_memberships.filter(
            status='accepted'
        ).values_list('collection_id', flat=True)
        
        return obj.collections.filter(id__in=user_collections).exists()
