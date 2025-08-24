from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permission personnalisée pour permettre aux propriétaires de modifier leurs objets
    """
    
    def has_object_permission(self, request, view, obj):
        # Lecture autorisée pour tous les utilisateurs authentifiés
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Écriture autorisée seulement pour le propriétaire
        return obj.user == request.user


class IsUserOrReadOnly(permissions.BasePermission):
    """
    Permission pour permettre aux utilisateurs de modifier leur propre profil
    """
    
    def has_object_permission(self, request, view, obj):
        # Lecture autorisée pour tous les utilisateurs authentifiés
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Écriture autorisée seulement pour l'utilisateur lui-même
        return obj == request.user


class IsUserOrAdmin(permissions.BasePermission):
    """
    Permission pour permettre aux utilisateurs de modifier leur propre profil ou aux admins
    """
    
    def has_object_permission(self, request, view, obj):
        # Les admins peuvent tout faire
        if request.user.is_staff:
            return True
        
        # Les utilisateurs peuvent modifier leur propre profil
        return obj == request.user


class IsUserOrAdminForList(permissions.BasePermission):
    """
    Permission pour les listes : utilisateurs voient leur profil, admins voient tout
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Les admins peuvent tout faire
        if request.user.is_staff:
            return True
        
        # Les utilisateurs peuvent voir et modifier leur propre profil
        return obj == request.user


class CanManageOAuth(permissions.BasePermission):
    """
    Permission pour gérer les fournisseurs OAuth
    """
    
    def has_object_permission(self, request, view, obj):
        # Les utilisateurs peuvent gérer leurs propres fournisseurs OAuth
        return obj.user == request.user


class IsNotAuthenticated(permissions.BasePermission):
    """
    Permission pour les vues qui ne doivent être accessibles qu'aux utilisateurs non connectés
    (inscription, connexion, etc.)
    """
    
    def has_permission(self, request, view):
        return not request.user.is_authenticated


class IsAuthenticatedAndVerified(permissions.BasePermission):
    """
    Permission pour les utilisateurs authentifiés et vérifiés
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_verified


class IsAuthenticatedAndActive(permissions.BasePermission):
    """
    Permission pour les utilisateurs authentifiés et actifs
    """
    
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_active and not request.user.is_locked() 