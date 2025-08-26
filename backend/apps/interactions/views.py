from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from .models import (
    UserInteraction, UserRating, UserBookmark, UserActivity,
    UserFollow, UserTag, InteractionAnalytics
)
from .serializers import (
    UserInteractionSerializer, UserInteractionCreateSerializer,
    UserRatingSerializer, UserRatingCreateSerializer,
    UserBookmarkSerializer, UserBookmarkCreateSerializer,
    UserActivitySerializer, UserFollowSerializer, UserFollowCreateSerializer,
    UserTagSerializer, UserTagCreateSerializer, InteractionAnalyticsSerializer,
    UserInteractionSummarySerializer, ContentInteractionSummarySerializer,
    BulkInteractionSerializer, InteractionFilterSerializer
)
from .permissions import (
    IsInteractionOwner, CanViewInteraction, CanCreateInteraction,
    CanModifyInteraction, IsPublicInteraction
)


class UserInteractionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des interactions utilisateur"""
    
    serializer_class = UserInteractionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['interaction_type', 'value', 'content_type', 'object_id']
    search_fields = ['interaction_type', 'metadata']
    ordering_fields = ['created_at', 'updated_at', 'interaction_type']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return UserInteraction.objects.none()
        
        user = self.request.user
        
        if self.action == 'list':
            # L'utilisateur peut voir ses propres interactions et les interactions publiques
            return UserInteraction.objects.filter(
                Q(user=user) |  # Ses propres interactions
                Q(metadata__contains={'is_public': True})  # Interactions publiques
            ).select_related('user', 'content_type')
        
        return UserInteraction.objects.all().select_related('user', 'content_type')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserInteractionCreateSerializer
        return UserInteractionSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated(), CanCreateInteraction()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated(), CanViewInteraction()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInteractionOwner()]
        else:
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        serializer.save()
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Créer plusieurs interactions en une seule requête"""
        serializer = BulkInteractionSerializer(data=request.data)
        if serializer.is_valid():
            interactions_data = serializer.validated_data['interactions']
            created_interactions = []
            
            with transaction.atomic():
                for interaction_data in interactions_data:
                    # Ajouter l'utilisateur et les informations de contexte
                    interaction_data['user'] = request.user
                    interaction_data['ip_address'] = self.get_client_ip(request)
                    interaction_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
                    
                    # Créer l'interaction
                    interaction = UserInteraction.objects.create(**interaction_data)
                    created_interactions.append(interaction)
            
            # Retourner les interactions créées
            result_serializer = UserInteractionSerializer(created_interactions, many=True)
            return Response({
                'message': f'{len(created_interactions)} interactions créées avec succès',
                'interactions': result_serializer.data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def my_interactions(self, request):
        """Récupérer les interactions de l'utilisateur connecté"""
        user = request.user
        interactions = UserInteraction.objects.filter(user=user).select_related('content_type')
        
        # Filtrer par type d'interaction si spécifié
        interaction_type = request.query_params.get('interaction_type')
        if interaction_type:
            interactions = interactions.filter(interaction_type=interaction_type)
        
        # Filtrer par contenu si spécifié
        content_type_id = request.query_params.get('content_type')
        if content_type_id:
            interactions = interactions.filter(content_type_id=content_type_id)
        
        serializer = self.get_serializer(interactions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def content_interactions(self, request):
        """Récupérer toutes les interactions sur un contenu spécifique"""
        content_type_id = request.query_params.get('content_type')
        object_id = request.query_params.get('object_id')
        
        if not content_type_id or not object_id:
            return Response({
                'error': 'Les paramètres content_type et object_id sont requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        interactions = UserInteraction.objects.filter(
            content_type_id=content_type_id,
            object_id=object_id
        ).select_related('user', 'content_type')
        
        serializer = self.get_serializer(interactions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Récupérer un résumé des interactions de l'utilisateur"""
        user = request.user
        
        # Statistiques générales
        total_interactions = UserInteraction.objects.filter(user=user).count()
        
        # Interactions par type
        interactions_by_type = UserInteraction.objects.filter(user=user).values(
            'interaction_type'
        ).annotate(count=Count('id')).order_by('-count')
        
        # Activité récente
        recent_activity = UserInteraction.objects.filter(user=user).order_by(
            '-created_at'
        )[:10]
        
        # Contenu favori
        favorite_content = UserInteraction.objects.filter(
            user=user,
            interaction_type='favorite',
            value=True
        ).select_related('content_type')[:5]
        
        # Statistiques de lecture
        reading_stats = {
            'total_reads': UserInteraction.objects.filter(
                user=user, interaction_type='read'
            ).count(),
            'total_views': UserInteraction.objects.filter(
                user=user, interaction_type='view'
            ).count(),
            'articles_liked': UserInteraction.objects.filter(
                user=user, interaction_type='like', value=True
            ).count(),
        }
        
        summary_data = {
            'user': user,
            'total_interactions': total_interactions,
            'interactions_by_type': list(interactions_by_type),
            'recent_activity': UserInteractionSerializer(recent_activity, many=True).data,
            'favorite_content': UserInteractionSerializer(favorite_content, many=True).data,
            'reading_stats': reading_stats,
        }
        
        serializer = UserInteractionSummarySerializer(summary_data)
        return Response(serializer.data)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class UserRatingViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des évaluations utilisateur"""
    
    serializer_class = UserRatingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['rating', 'is_public', 'content_type', 'object_id']
    ordering_fields = ['rating', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        if self.action == 'list':
            # L'utilisateur peut voir ses propres évaluations et les évaluations publiques
            return UserRating.objects.filter(
                Q(user=self.request.user) | Q(is_public=True)
            ).select_related('user', 'content_type')
        
        return UserRating.objects.all().select_related('user', 'content_type')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserRatingCreateSerializer
        return UserRatingSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInteractionOwner()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def content_ratings(self, request):
        """Récupérer toutes les évaluations d'un contenu"""
        content_type_id = request.query_params.get('content_type')
        object_id = request.query_params.get('object_id')
        
        if not content_type_id or not object_id:
            return Response({
                'error': 'Les paramètres content_type et object_id sont requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        ratings = UserRating.objects.filter(
            content_type_id=content_type_id,
            object_id=object_id,
            is_public=True
        ).select_related('user')
        
        serializer = self.get_serializer(ratings, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def average_rating(self, request):
        """Récupérer la note moyenne d'un contenu"""
        content_type_id = request.query_params.get('content_type')
        object_id = request.query_params.get('object_id')
        
        if not content_type_id or not object_id:
            return Response({
                'error': 'Les paramètres content_type et object_id sont requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        ratings = UserRating.objects.filter(
            content_type_id=content_type_id,
            object_id=object_id,
            is_public=True
        )
        
        if ratings.exists():
            avg_rating = ratings.aggregate(avg=Avg('rating'))['avg']
            total_ratings = ratings.count()
            
            return Response({
                'average_rating': round(avg_rating, 2),
                'total_ratings': total_ratings,
                'content_type': content_type_id,
                'object_id': object_id
            })
        else:
            return Response({
                'average_rating': 0,
                'total_ratings': 0,
                'content_type': content_type_id,
                'object_id': object_id
            })


class UserBookmarkViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des marques-pages utilisateur"""
    
    serializer_class = UserBookmarkSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['folder', 'is_public', 'content_type', 'object_id']
    search_fields = ['folder', 'notes', 'tags']
    ordering_fields = ['folder', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        if self.action == 'list':
            # L'utilisateur peut voir ses propres marques-pages et les marques-pages publics
            return UserBookmark.objects.filter(
                Q(user=self.request.user) | Q(is_public=True)
            ).select_related('user', 'content_type')
        
        return UserBookmark.objects.all().select_related('user', 'content_type')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserBookmarkCreateSerializer
        return UserBookmarkSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInteractionOwner()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def folders(self, request):
        """Récupérer la liste des dossiers de l'utilisateur"""
        user = request.user
        folders = UserBookmark.objects.filter(user=user).exclude(
            folder__isnull=True
        ).exclude(folder__exact='').values_list('folder', flat=True).distinct()
        
        return Response({
            'folders': list(folders)
        })
    
    @action(detail=False, methods=['get'])
    def by_folder(self, request):
        """Récupérer les marques-pages d'un dossier spécifique"""
        folder = request.query_params.get('folder')
        if not folder:
            return Response({
                'error': 'Le paramètre folder est requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        bookmarks = UserBookmark.objects.filter(
            user=request.user,
            folder=folder
        ).select_related('content_type')
        
        serializer = self.get_serializer(bookmarks, many=True)
        return Response(serializer.data)


class UserActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour la consultation des activités utilisateur"""
    
    serializer_class = UserActivitySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['activity_type', 'content_type', 'object_id']
    ordering_fields = ['created_at', 'activity_type']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        if self.action == 'list':
            # L'utilisateur peut voir ses propres activités et les activités publiques
            return UserActivity.objects.filter(
                Q(user=self.request.user) | Q(metadata__contains={'is_public': True})
            ).select_related('user', 'content_type')
        
        return UserActivity.objects.all().select_related('user', 'content_type')
    
    @action(detail=False, methods=['get'])
    def my_activity(self, request):
        """Récupérer l'activité de l'utilisateur connecté"""
        activities = UserActivity.objects.filter(
            user=request.user
        ).select_related('content_type').order_by('-created_at')
        
        # Pagination
        page = self.paginate_queryset(activities)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def activity_feed(self, request):
        """Récupérer un flux d'activité personnalisé"""
        user = request.user
        
        # Activités de l'utilisateur et des utilisateurs qu'il suit
        followed_users = UserFollow.objects.filter(follower=user).values_list('followed', flat=True)
        
        activities = UserActivity.objects.filter(
            Q(user=user) | Q(user__in=followed_users)
        ).select_related('user', 'content_type').order_by('-created_at')
        
        # Filtrer par type d'activité si spécifié
        activity_type = request.query_params.get('activity_type')
        if activity_type:
            activities = activities.filter(activity_type=activity_type)
        
        # Pagination
        page = self.paginate_queryset(activities)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)


class UserFollowViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des relations de suivi"""
    
    serializer_class = UserFollowSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['is_mutual', 'notifications_enabled']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        if self.action == 'list':
            # L'utilisateur peut voir ses relations de suivi
            return UserFollow.objects.filter(
                Q(follower=self.request.user) | Q(followed=self.request.user)
            ).select_related('follower', 'followed')
        
        return UserFollow.objects.all().select_related('follower', 'followed')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserFollowCreateSerializer
        return UserFollowSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInteractionOwner()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def following(self, request):
        """Récupérer la liste des utilisateurs que l'utilisateur suit"""
        following = UserFollow.objects.filter(
            follower=request.user
        ).select_related('followed').order_by('-created_at')
        
        serializer = self.get_serializer(following, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def followers(self, request):
        """Récupérer la liste des utilisateurs qui suivent l'utilisateur"""
        followers = UserFollow.objects.filter(
            followed=request.user
        ).select_related('follower').order_by('-created_at')
        
        serializer = self.get_serializer(followers, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def mutual_follows(self, request):
        """Récupérer la liste des suivis mutuels"""
        mutual_follows = UserFollow.objects.filter(
            follower=request.user,
            is_mutual=True
        ).select_related('followed').order_by('-created_at')
        
        serializer = self.get_serializer(mutual_follows, many=True)
        return Response(serializer.data)


class UserTagViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des tags personnalisés"""
    
    serializer_class = UserTagSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['tag', 'content_type', 'object_id']
    search_fields = ['tag']
    ordering_fields = ['tag', 'created_at']
    ordering = ['tag']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        if self.action == 'list':
            # L'utilisateur peut voir ses propres tags et les tags publics
            return UserTag.objects.filter(
                Q(user=self.request.user) | Q(metadata__contains={'is_public': True})
            ).select_related('user', 'content_type')
        
        return UserTag.objects.all().select_related('user', 'content_type')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserTagCreateSerializer
        return UserTagSerializer
    
    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInteractionOwner()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def my_tags(self, request):
        """Récupérer les tags de l'utilisateur connecté"""
        tags = UserTag.objects.filter(
            user=request.user
        ).select_related('content_type').order_by('tag')
        
        serializer = self.get_serializer(tags, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def tag_suggestions(self, request):
        """Récupérer des suggestions de tags basées sur l'historique"""
        user = request.user
        
        # Tags les plus utilisés par l'utilisateur
        popular_tags = UserTag.objects.filter(user=user).values('tag').annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        
        return Response({
            'suggestions': [tag['tag'] for tag in popular_tags]
        })


class InteractionAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour la consultation des analytics d'interaction"""
    
    serializer_class = InteractionAnalyticsSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['content_type', 'object_id']
    ordering_fields = ['total_views', 'total_likes', 'average_rating', 'created_at']
    ordering = ['-total_views']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        return InteractionAnalytics.objects.all().select_related('content_type')
    
    @action(detail=False, methods=['get'])
    def content_analytics(self, request):
        """Récupérer les analytics d'un contenu spécifique"""
        content_type_id = request.query_params.get('content_type')
        object_id = request.query_params.get('object_id')
        
        if not content_type_id or not object_id:
            return Response({
                'error': 'Les paramètres content_type et object_id sont requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        analytics = get_object_or_404(
            InteractionAnalytics,
            content_type_id=content_type_id,
            object_id=object_id
        )
        
        serializer = self.get_serializer(analytics)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def update_content_analytics(self, request):
        """Mettre à jour les analytics d'un contenu"""
        content_type_id = request.data.get('content_type')
        object_id = request.data.get('object_id')
        
        if not content_type_id or not object_id:
            return Response({
                'error': 'Les paramètres content_type et object_id sont requis'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        analytics, created = InteractionAnalytics.objects.get_or_create(
            content_type_id=content_type_id,
            object_id=object_id
        )
        
        # Mettre à jour les statistiques
        analytics.update_stats()
        
        serializer = self.get_serializer(analytics)
        return Response(serializer.data)
