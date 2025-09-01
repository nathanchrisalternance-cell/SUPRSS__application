from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count, Max
from django.utils import timezone
from django.db import models
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Collection, CollectionMember, CollectionInvitation
from .serializers import (
    CollectionSerializer, CollectionListSerializer, CollectionMemberSerializer,
    CollectionMemberCreateSerializer, CollectionInvitationSerializer,
    CollectionInvitationCreateSerializer, CollectionInvitationResponseSerializer,
    CollectionStatsSerializer, UserCollectionSummarySerializer
)
from .permissions import (
    IsCollectionOwner, IsCollectionMember, CanAccessCollection,
    CanEditCollection, CanManageMembers, CanInviteToCollection,
    IsInvitationRecipient, IsPublicCollectionOrMember,
    CollectionPermissionMixin
)


class CollectionViewSet(viewsets.ModelViewSet, CollectionPermissionMixin):
    """ViewSet pour la gestion des collections"""
    
    serializer_class = CollectionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['visibility', 'is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at', 'updated_at', 'last_activity', 'members_count']
    ordering = ['-updated_at']
    
    def get_queryset(self):
        user = self.request.user
        
        if self.action == 'list':
            # Pour la liste, afficher les collections accessibles à l'utilisateur
            return Collection.objects.filter(
                Q(created_by=user) |  # Collections créées par l'utilisateur
                Q(members__user=user, members__status='accepted') |  # Collections où il est membre
                Q(visibility='public') |  # Collections publiques
                Q(allow_public_access=True)  # Collections avec accès public
            ).distinct().select_related('created_by').prefetch_related('members')
        
        # Pour les autres actions, toutes les collections
        return Collection.objects.all().select_related('created_by').prefetch_related('members')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CollectionListSerializer
        return CollectionSerializer
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update']:
            return [IsAuthenticated(), CanEditCollection()]
        elif self.action == 'destroy':
            return [IsAuthenticated(), IsCollectionOwner()]
        else:
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Créer une collection avec l'utilisateur connecté comme propriétaire"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, CanAccessCollection])
    def members(self, request, pk=None):
        """Récupérer les membres d'une collection"""
        collection = self.get_object()
        members = collection.members.filter(status='accepted').select_related('user', 'invited_by')
        serializer = CollectionMemberSerializer(members, many=True)
        return Response(serializer.data)
    
    # @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanManageMembers])
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def invite(self, request, pk=None):
        """Inviter un utilisateur à rejoindre la collection"""
        collection = self.get_object()
        serializer = CollectionMemberCreateSerializer(
            data=request.data,
            context={'collection': collection, 'request': request}
        )
        
        if serializer.is_valid():
            member = serializer.save()
            return Response({
                'message': 'Invitation envoyée avec succès',
                'member': CollectionMemberSerializer(member).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsCollectionMember])
    def leave(self, request, pk=None):
        """Quitter une collection"""
        collection = self.get_object()
        
        # Le propriétaire ne peut pas quitter sa propre collection
        if collection.is_owner(request.user):
            return Response({
                'error': 'Le propriétaire ne peut pas quitter sa propre collection'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            member = collection.members.get(user=request.user, status='accepted')
            member.leave()
            return Response({'message': 'Vous avez quitté la collection'})
        except CollectionMember.DoesNotExist:
            return Response({
                'error': 'Vous n\'êtes pas membre de cette collection'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, CanAccessCollection])
    def stats(self, request, pk=None):
        """Récupérer les statistiques d'une collection"""
        collection = self.get_object()
        serializer = CollectionStatsSerializer(collection)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanEditCollection])
    def update_stats(self, request, pk=None):
        """Mettre à jour les statistiques d'une collection"""
        collection = self.get_object()
        collection.update_stats()
        return Response({'message': 'Statistiques mises à jour'})
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_collections(self, request):
        """Récupérer les collections de l'utilisateur connecté"""
        user = request.user
        
        # Collections créées par l'utilisateur
        owned = Collection.objects.filter(created_by=user).order_by('-updated_at')
        
        # Collections où l'utilisateur est membre
        member = Collection.objects.filter(
            members__user=user,
            members__status='accepted'
        ).exclude(created_by=user).order_by('-updated_at')
        
        return Response({
            'owned': CollectionListSerializer(owned, many=True, context={'request': request}).data,
            'member': CollectionListSerializer(member, many=True, context={'request': request}).data,
            'summary': {
                'owned_count': owned.count(),
                'member_count': member.count(),
                'total_count': owned.count() + member.count()
            }
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def summary(self, request):
        """Résumé des collections de l'utilisateur"""
        user = request.user
        
        owned_collections = Collection.objects.filter(created_by=user).count()
        member_collections = Collection.objects.filter(
            members__user=user,
            members__status='accepted'
        ).exclude(created_by=user).count()
        
        # TODO: Calculer les totaux de flux et d'articles quand ces modèles seront créés
        total_feeds = 0
        total_articles = 0
        
        # Dernière activité
        recent_activity = Collection.objects.filter(
            Q(created_by=user) | Q(members__user=user, members__status='accepted')
                 ).aggregate(recent=Max('last_activity'))['recent']
        
        summary_data = {
            'owned_collections': owned_collections,
            'member_collections': member_collections,
            'total_feeds': total_feeds,
            'total_articles': total_articles,
            'recent_activity': recent_activity
        }
        
        serializer = UserCollectionSummarySerializer(summary_data)
        return Response(serializer.data)


class CollectionMemberViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des membres de collection"""
    
    serializer_class = CollectionMemberSerializer
    permission_classes = [IsAuthenticated, CanManageMembers]
    
    def get_queryset(self):
        collection_id = self.kwargs.get('collection_id')
        if collection_id:
            return CollectionMember.objects.filter(
                collection_id=collection_id
            ).select_related('user', 'collection', 'invited_by')
        return CollectionMember.objects.none()
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated(), CanAccessCollection()]
        else:
            return [IsAuthenticated(), CanManageMembers()]
    
    @action(detail=True, methods=['post'])
    def promote(self, request, collection_id=None, pk=None):
        """Promouvoir un membre (changer son rôle)"""
        member = self.get_object()
        new_role = request.data.get('role')
        
        if new_role not in ['member', 'moderator', 'admin']:
            return Response({
                'error': 'Rôle invalide'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        member.role = new_role
        member.set_permissions_by_role()
        member.save()
        
        return Response({
            'message': f'Membre promu au rôle {new_role}',
            'member': CollectionMemberSerializer(member).data
        })
    
    @action(detail=True, methods=['post'])
    def remove(self, request, collection_id=None, pk=None):
        """Supprimer un membre de la collection"""
        member = self.get_object()
        
        # Ne pas permettre au propriétaire de se supprimer lui-même
        if member.collection.is_owner(member.user):
            return Response({
                'error': 'Le propriétaire ne peut pas être supprimé'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        member.remove()
        return Response({'message': 'Membre supprimé de la collection'})


class CollectionInvitationViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des invitations de collection"""
    
    serializer_class = CollectionInvitationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if self.action == 'list':
            # Afficher les invitations reçues par l'utilisateur
            return CollectionInvitation.objects.filter(
                Q(email=user.email) | Q(user=user)
            ).select_related('collection', 'invited_by', 'user')
        
        return CollectionInvitation.objects.all().select_related('collection', 'invited_by', 'user')
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action == 'create':
            return [IsAuthenticated(), CanInviteToCollection()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['accept', 'reject']:
            return [IsAuthenticated(), IsInvitationRecipient()]
        else:
            return [IsAuthenticated()]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CollectionInvitationCreateSerializer
        return CollectionInvitationSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def pending(self, request):
        """Récupérer les invitations en attente de l'utilisateur"""
        user = request.user
        invitations = CollectionInvitation.objects.filter(
            Q(email=user.email) | Q(user=user),
            status='pending'
        ).select_related('collection', 'invited_by')
        
        serializer = self.get_serializer(invitations, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsInvitationRecipient])
    def accept(self, request, pk=None):
        """Accepter une invitation"""
        invitation = self.get_object()
        
        try:
            member = invitation.accept(request.user)
            return Response({
                'message': 'Invitation acceptée',
                'member': CollectionMemberSerializer(member).data
            })
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsInvitationRecipient])
    def reject(self, request, pk=None):
        """Rejeter une invitation"""
        invitation = self.get_object()
        invitation.reject()
        return Response({'message': 'Invitation rejetée'})
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Annuler une invitation (pour l'expéditeur)"""
        invitation = self.get_object()
        
        # Seul l'expéditeur ou le propriétaire de la collection peut annuler
        if (invitation.invited_by != request.user and 
            not invitation.collection.is_owner(request.user)):
            return Response({
                'error': 'Vous n\'avez pas le droit d\'annuler cette invitation'
            }, status=status.HTTP_403_FORBIDDEN)
        
        invitation.cancel()
        return Response({'message': 'Invitation annulée'})
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def sent(self, request):
        """Récupérer les invitations envoyées par l'utilisateur"""
        invitations = CollectionInvitation.objects.filter(
            invited_by=request.user
        ).select_related('collection', 'user')
        
        serializer = self.get_serializer(invitations, many=True)
        return Response(serializer.data)


# Vues pour les invitations publiques (via token)
class PublicInvitationViewSet(viewsets.GenericViewSet):
    """ViewSet pour gérer les invitations publiques via token"""
    
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['get'])
    def verify(self, request):
        """Vérifier un token d'invitation"""
        token = request.query_params.get('token')
        if not token:
            return Response({'error': 'Token requis'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            invitation = CollectionInvitation.objects.get(token=token)
            if not invitation.is_valid():
                return Response({
                    'error': 'Invitation expirée ou invalide'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            serializer = CollectionInvitationSerializer(invitation)
            return Response(serializer.data)
        
        except CollectionInvitation.DoesNotExist:
            return Response({
                'error': 'Invitation introuvable'
            }, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def respond(self, request):
        """Répondre à une invitation via token"""
        token = request.data.get('token')
        action = request.data.get('action')
        
        if not token or not action:
            return Response({
                'error': 'Token et action requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            invitation = CollectionInvitation.objects.get(token=token)
            
            serializer = CollectionInvitationResponseSerializer(
                data={'action': action},
                context={'invitation': invitation}
            )
            
            if serializer.is_valid():
                if action == 'accept':
                    # L'utilisateur doit être authentifié pour accepter
                    if not request.user.is_authenticated:
                        return Response({
                            'error': 'Vous devez être connecté pour accepter l\'invitation'
                        }, status=status.HTTP_401_UNAUTHORIZED)
                    
                    member = invitation.accept(request.user)
                    return Response({
                        'message': 'Invitation acceptée',
                        'member': CollectionMemberSerializer(member).data
                    })
                else:  # reject
                    invitation.reject()
                    return Response({'message': 'Invitation rejetée'})
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        except CollectionInvitation.DoesNotExist:
            return Response({
                'error': 'Invitation introuvable'
            }, status=status.HTTP_404_NOT_FOUND)
