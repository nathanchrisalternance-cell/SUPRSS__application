from rest_framework import permissions
from django.contrib.auth import get_user_model
from .models import UserInteraction, UserRating, UserBookmark, UserActivity, UserFollow, UserTag

User = get_user_model()


class IsInteractionOwner(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur est le propriétaire de l'interaction
    """
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être le propriétaire de l'interaction
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'follower'):
            return obj.follower == request.user
        elif hasattr(obj, 'followed'):
            return obj.followed == request.user
        
        return False


class CanViewInteraction(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut voir l'interaction
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur peut toujours voir ses propres interactions
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        # Vérifier si l'interaction est publique
        if hasattr(obj, 'is_public') and obj.is_public:
            return True
        
        # Vérifier les métadonnées pour les interactions publiques
        if hasattr(obj, 'metadata') and obj.metadata.get('is_public', False):
            return True
        
        return False


class CanCreateInteraction(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut créer une interaction
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être actif
        if not request.user.is_active:
            return False
        
        # L'utilisateur ne doit pas être banni
        if hasattr(request.user, 'is_banned') and request.user.is_banned:
            return False
        
        return True


class CanModifyInteraction(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut modifier l'interaction
    """
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être le propriétaire de l'interaction
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'follower'):
            return obj.follower == request.user
        elif hasattr(obj, 'followed'):
            return obj.followed == request.user
        
        # Les administrateurs peuvent modifier toutes les interactions
        if request.user.is_staff:
            return True
        
        return False


class IsPublicInteraction(permissions.BasePermission):
    """
    Permission pour vérifier que l'interaction est publique
    """
    
    def has_object_permission(self, request, view, obj):
        # Vérifier si l'interaction est publique
        if hasattr(obj, 'is_public') and obj.is_public:
            return True
        
        # Vérifier les métadonnées pour les interactions publiques
        if hasattr(obj, 'metadata') and obj.metadata.get('is_public', False):
            return True
        
        return False


class CanFollowUser(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut suivre un autre utilisateur
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur ne peut pas se suivre lui-même
        if request.method == 'POST':
            followed_username = request.data.get('followed_username')
            if followed_username == request.user.username:
                return False
        
        return True


class CanRateContent(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut évaluer du contenu
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être actif
        if not request.user.is_active:
            return False
        
        return True


class CanBookmarkContent(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut marquer du contenu
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être actif
        if not request.user.is_active:
            return False
        
        return True


class CanTagContent(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut tagger du contenu
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # L'utilisateur doit être actif
        if not request.user.is_active:
            return False
        
        return True


class CanViewAnalytics(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut voir les analytics
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # Les analytics sont publics pour les utilisateurs connectés
        return True


class CanUpdateAnalytics(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur peut mettre à jour les analytics
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # Seuls les administrateurs peuvent mettre à jour les analytics
        if request.user.is_staff:
            return True
        
        # Les utilisateurs peuvent mettre à jour les analytics de leur propre contenu
        if request.method == 'POST':
            content_type_id = request.data.get('content_type')
            object_id = request.data.get('object_id')
            
            if content_type_id and object_id:
                # Vérifier si l'utilisateur est le propriétaire du contenu
                # Cette logique peut être adaptée selon vos besoins
                pass
        
        return False


class InteractionRateLimitPermission(permissions.BasePermission):
    """
    Permission pour limiter le taux de création d'interactions
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # Vérifier le taux limite pour les interactions
        if request.method == 'POST':
            user = request.user
            # Limiter à 100 interactions par heure
            from django.utils import timezone
            from datetime import timedelta
            
            one_hour_ago = timezone.now() - timedelta(hours=1)
            recent_interactions = UserInteraction.objects.filter(
                user=user,
                created_at__gte=one_hour_ago
            ).count()
            
            if recent_interactions >= 100:
                return False
        
        return True


class ContentInteractionPermission(permissions.BasePermission):
    """
    Permission pour vérifier l'accès au contenu avant de permettre l'interaction
    """
    
    def has_permission(self, request, view):
        # L'utilisateur doit être connecté
        if not request.user.is_authenticated:
            return False
        
        # Vérifier l'accès au contenu si spécifié
        if request.method == 'POST':
            content_type_id = request.data.get('content_type')
            object_id = request.data.get('object_id')
            
            if content_type_id and object_id:
                # Vérifier que l'utilisateur a accès au contenu
                # Cette logique peut être adaptée selon vos besoins
                pass
        
        return True


class UserActivityPermission(permissions.BasePermission):
    """
    Permission pour vérifier l'accès aux activités utilisateur
    """
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur peut toujours voir ses propres activités
        if obj.user == request.user:
            return True
        
        # Vérifier si l'activité est publique
        if obj.metadata.get('is_public', False):
            return True
        
        # Les administrateurs peuvent voir toutes les activités
        if request.user.is_staff:
            return True
        
        return False


class FollowRelationshipPermission(permissions.BasePermission):
    """
    Permission pour vérifier l'accès aux relations de suivi
    """
    
    def has_object_permission(self, request, view, obj):
        # L'utilisateur peut voir ses propres relations de suivi
        if obj.follower == request.user or obj.followed == request.user:
            return True
        
        # Les administrateurs peuvent voir toutes les relations
        if request.user.is_staff:
            return True
        
        return False 