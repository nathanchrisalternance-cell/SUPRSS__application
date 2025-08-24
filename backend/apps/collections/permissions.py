from rest_framework import permissions
from django.shortcuts import get_object_or_404
from .models import Collection, CollectionMember


class IsCollectionOwner(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est le propriétaire de la collection
    """
    
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        elif hasattr(obj, 'collection'):
            return obj.collection.created_by == request.user
        return False


class IsCollectionMember(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est membre de la collection
    """
    
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'is_member'):
            return obj.is_member(request.user)
        elif hasattr(obj, 'collection'):
            return obj.collection.is_member(request.user)
        return False


class CanAccessCollection(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut accéder à la collection
    """
    
    def has_permission(self, request, view):
        # Récupérer l'ID de la collection depuis l'URL
        collection_id = view.kwargs.get('collection_id') or view.kwargs.get('pk')
        if not collection_id:
            return True  # Laisser la vue gérer le cas où il n'y a pas d'ID
        
        try:
            collection = Collection.objects.get(id=collection_id)
            return collection.can_access(request.user)
        except Collection.DoesNotExist:
            return False
    
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'can_access'):
            return obj.can_access(request.user)
        elif hasattr(obj, 'collection'):
            return obj.collection.can_access(request.user)
        return False


class CanEditCollection(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut modifier la collection
    """
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        if hasattr(obj, 'can_edit'):
            return obj.can_edit(request.user)
        elif hasattr(obj, 'collection'):
            return obj.collection.can_edit(request.user)
        return False


class CanAddFeeds(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut ajouter des flux
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Récupérer l'ID de la collection depuis l'URL ou les données
        collection_id = (
            view.kwargs.get('collection_id') or 
            view.kwargs.get('pk') or 
            request.data.get('collection')
        )
        
        if not collection_id:
            return True  # Laisser la vue gérer
        
        try:
            collection = Collection.objects.get(id=collection_id)
            return collection.can_add_feeds(request.user)
        except Collection.DoesNotExist:
            return False
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        if hasattr(obj, 'collection'):
            return obj.collection.can_add_feeds(request.user)
        elif hasattr(obj, 'can_add_feeds'):
            return obj.can_add_feeds(request.user)
        return False


class CanManageMembers(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut gérer les membres
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        collection_id = view.kwargs.get('collection_id') or view.kwargs.get('pk')
        if not collection_id:
            return True
        
        try:
            collection = Collection.objects.get(id=collection_id)
            return collection.can_manage_members(request.user)
        except Collection.DoesNotExist:
            return False
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        if hasattr(obj, 'collection'):
            return obj.collection.can_manage_members(request.user)
        elif hasattr(obj, 'can_manage_members'):
            return obj.can_manage_members(request.user)
        return False


class CanComment(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur peut commenter
    """
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Vérifier les permissions de commentaire du membre
        if hasattr(obj, 'collection'):
            collection = obj.collection
            if collection.is_owner(request.user):
                return True
            
            try:
                member = collection.members.get(user=request.user, status='accepted')
                return member.can_comment
            except CollectionMember.DoesNotExist:
                return False
        
        return False


class IsCollectionOwnerOrMember(permissions.BasePermission):
    """
    Permission combinée : propriétaire ou membre de la collection
    """
    
    def has_object_permission(self, request, view, obj):
        collection = None
        
        if hasattr(obj, 'collection'):
            collection = obj.collection
        elif isinstance(obj, Collection):
            collection = obj
        
        if not collection:
            return False
        
        # Le propriétaire a tous les droits
        if collection.is_owner(request.user):
            return True
        
        # Vérifier si c'est un membre accepté
        return collection.is_member(request.user)


class CanInviteToCollection(permissions.BasePermission):
    """
    Permission pour inviter des utilisateurs à une collection
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        collection_id = request.data.get('collection') or view.kwargs.get('collection_id')
        if not collection_id:
            return False
        
        try:
            collection = Collection.objects.get(id=collection_id)
            return collection.can_manage_members(request.user)
        except Collection.DoesNotExist:
            return False


class IsInvitationRecipient(permissions.BasePermission):
    """
    Permission pour vérifier si l'utilisateur est le destinataire de l'invitation
    """
    
    def has_object_permission(self, request, view, obj):
        # Pour les invitations, vérifier l'email ou l'utilisateur
        if hasattr(obj, 'email') and hasattr(obj, 'user'):
            return (
                obj.user == request.user or 
                obj.email == request.user.email
            )
        return False


class IsPublicCollectionOrMember(permissions.BasePermission):
    """
    Permission pour accéder aux collections publiques ou en tant que membre
    """
    
    def has_object_permission(self, request, view, obj):
        collection = None
        
        if hasattr(obj, 'collection'):
            collection = obj.collection
        elif isinstance(obj, Collection):
            collection = obj
        
        if not collection:
            return False
        
        # Collections publiques
        if collection.visibility == 'public' or collection.allow_public_access:
            return True
        
        # Utilisateurs non authentifiés ne peuvent pas accéder aux collections privées
        if not request.user.is_authenticated:
            return False
        
        # Propriétaire ou membre
        return collection.is_owner(request.user) or collection.is_member(request.user)


class CollectionPermissionMixin:
    """
    Mixin pour faciliter la gestion des permissions sur les collections
    """
    
    def get_collection(self):
        """Récupérer la collection depuis l'objet ou l'URL"""
        if hasattr(self, 'get_object'):
            obj = self.get_object()
            if hasattr(obj, 'collection'):
                return obj.collection
            elif isinstance(obj, Collection):
                return obj
        
        # Essayer de récupérer depuis l'URL
        collection_id = self.kwargs.get('collection_id') or self.kwargs.get('pk')
        if collection_id:
            return get_object_or_404(Collection, id=collection_id)
        
        return None
    
    def check_collection_permission(self, user, permission_type):
        """Vérifier une permission spécifique sur la collection"""
        collection = self.get_collection()
        if not collection:
            return False
        
        permission_methods = {
            'read': collection.can_access,
            'edit': collection.can_edit,
            'add_feeds': collection.can_add_feeds,
            'manage_members': collection.can_manage_members,
        }
        
        permission_method = permission_methods.get(permission_type)
        if permission_method:
            return permission_method(user)
        
        return False
