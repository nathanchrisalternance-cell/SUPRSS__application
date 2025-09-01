from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.core.cache import cache

from .models import Feed, FeedCategory, FeedSource, FeedCollection, FeedSubscription
from .serializers import (
    FeedSerializer, FeedListSerializer, FeedCreateSerializer,
    FeedCategorySerializer, FeedSourceSerializer, FeedCollectionSerializer,
    FeedSubscriptionSerializer, FeedValidationSerializer, FeedDiscoverySerializer,
    FeedUpdateSerializer, FeedStatsSerializer
)
from .permissions import (
    IsFeedOwner, CanAccessFeed, CanAddFeedToCollection,
    CanManageFeedInCollection, IsCategoryOwner, CanSubscribeToFeed,
    FeedPermissionMixin, PublicFeedAccess
)


class FeedViewSet(viewsets.ModelViewSet, FeedPermissionMixin):
    """ViewSet pour la gestion des flux RSS"""
    
    serializer_class = FeedSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'is_active', 'category', 'source', 'language']
    search_fields = ['title', 'description', 'url']
    ordering_fields = ['title', 'created_at', 'last_fetch', 'articles_count', 'error_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        user = self.request.user
        
        if self.action == 'list':
            # Pour la liste, afficher les flux accessibles à l'utilisateur
            return Feed.objects.filter(
                Q(created_by=user) |  # Flux créés par l'utilisateur
                Q(collections__members__user=user, collections__members__status='accepted') |  # Flux dans ses collections
                Q(collections__visibility='public')  # Flux dans collections publiques
            ).distinct().select_related('source', 'category', 'created_by').prefetch_related('collections')
        
        # Pour les autres actions, tous les flux
        return Feed.objects.all().select_related('source', 'category', 'created_by').prefetch_related('collections')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FeedListSerializer
        elif self.action == 'create':
            return FeedCreateSerializer
        return FeedSerializer
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update']:
            return [IsAuthenticated(), IsFeedOwner()]
        elif self.action == 'destroy':
            return [IsAuthenticated(), IsFeedOwner()]
        else:
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Créer un flux avec l'utilisateur connecté comme propriétaire"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanAccessFeed])
    def update_now(self, request, pk=None):
        """Forcer la mise à jour d'un flux"""
        feed = self.get_object()
        serializer = FeedUpdateSerializer(data=request.data)
        
        if serializer.is_valid():
            result = serializer.update_feed(feed)
            return Response(result, status=status.HTTP_202_ACCEPTED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanSubscribeToFeed])
    def subscribe(self, request, pk=None):
        """S'abonner à un flux"""
        feed = self.get_object()
        user = request.user
        
        # Vérifier si l'utilisateur n'est pas déjà abonné
        if feed.subscriptions.filter(user=user).exists():
            return Response({
                'error': 'Vous êtes déjà abonné à ce flux'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Créer l'abonnement
        subscription = FeedSubscription.objects.create(
            user=user,
            feed=feed,
            is_active=True,
            notify_on_new_articles=request.data.get('notify_on_new_articles', True),
            auto_mark_read=request.data.get('auto_mark_read', False)
        )
        
        serializer = FeedSubscriptionSerializer(subscription)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def unsubscribe(self, request, pk=None):
        """Se désabonner d'un flux"""
        feed = self.get_object()
        user = request.user
        
        try:
            subscription = feed.subscriptions.get(user=user)
            subscription.delete()
            return Response({'message': 'Désabonnement effectué'})
        except FeedSubscription.DoesNotExist:
            return Response({
                'error': 'Vous n\'êtes pas abonné à ce flux'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def validate_url(self, request):
        """Valider une URL de flux RSS"""
        serializer = FeedValidationSerializer(data=request.data)
        
        if serializer.is_valid():
            feed_info = serializer.context.get('feed_info', {})
            return Response({
                'status': 'valid',
                'feed_info': feed_info
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def discover(self, request):
        """Découvrir les flux RSS sur un site"""
        serializer = FeedDiscoverySerializer(data=request.data)
        
        if serializer.is_valid():
            discovered_feeds = serializer.context.get('discovered_feeds', [])
            return Response({
                'status': 'success',
                'discovered_feeds': discovered_feeds,
                'count': len(discovered_feeds)
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_feeds(self, request):
        """Récupérer les flux de l'utilisateur connecté"""
        user = request.user
        
        # Flux créés par l'utilisateur
        owned_feeds = Feed.objects.filter(created_by=user).order_by('-created_at')
        
        # Flux où l'utilisateur est abonné
        subscribed_feeds = Feed.objects.filter(
            subscriptions__user=user,
            subscriptions__is_active=True
        ).exclude(created_by=user).order_by('-created_at')
        
        return Response({
            'owned': FeedListSerializer(owned_feeds, many=True, context={'request': request}).data,
            'subscribed': FeedListSerializer(subscribed_feeds, many=True, context={'request': request}).data,
            'summary': {
                'owned_count': owned_feeds.count(),
                'subscribed_count': subscribed_feeds.count(),
                'total_count': owned_feeds.count() + subscribed_feeds.count()
            }
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def stats(self, request):
        """Récupérer les statistiques des flux"""
        # Essayer de récupérer depuis le cache
        cached_stats = cache.get('feed_statistics')
        if cached_stats:
            return Response(cached_stats)
        
        # Calculer les statistiques
        total_feeds = Feed.objects.count()
        active_feeds = Feed.objects.filter(is_active=True).count()
        error_feeds = Feed.objects.filter(status='error').count()
        
        # TODO: Calculer le total d'articles quand l'app articles sera créée
        total_articles = 0
        
        # Statistiques par catégorie
        category_stats = Feed.objects.values('category__name').annotate(
            count=Count('id')
        ).order_by('-count')
        
        stats = {
            'total_feeds': total_feeds,
            'active_feeds': active_feeds,
            'error_feeds': error_feeds,
            'total_articles': total_articles,
            'last_update': timezone.now(),
            'category_stats': list(category_stats)
        }
        
        # Mettre en cache pour 1 heure
        cache.set('feed_statistics', stats, timeout=3600)
        
        return Response(stats)


class FeedCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des catégories de flux"""
    
    serializer_class = FeedCategorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'parent']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    def get_queryset(self):
        user = self.request.user
        
        if self.action == 'list':
            # Afficher les catégories de l'utilisateur et les catégories publiques
            return FeedCategory.objects.filter(
                Q(created_by=user) | Q(parent__isnull=True)  # Catégories racines
            ).select_related('parent', 'created_by')
        
        return FeedCategory.objects.all().select_related('parent', 'created_by')
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action == 'create':
            return [IsAuthenticated()]
        elif self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsCategoryOwner()]
        else:
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Créer une catégorie avec l'utilisateur connecté comme propriétaire"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def feeds(self, request, pk=None):
        """Récupérer les flux d'une catégorie"""
        category = self.get_object()
        feeds = category.feeds.filter(is_active=True).order_by('-created_at')
        serializer = FeedListSerializer(feeds, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """Récupérer l'arbre des catégories"""
        # Essayer de récupérer depuis le cache
        cached_tree = cache.get('feed_categories_tree')
        if cached_tree:
            return Response(cached_tree)
        
        # Construire l'arbre des catégories
        root_categories = FeedCategory.objects.filter(
            parent__isnull=True,
            is_active=True
        ).prefetch_related('children')
        
        def build_tree(category):
            return {
                'id': str(category.id),
                'name': category.name,
                'slug': category.slug,
                'color': category.color,
                'icon': category.icon,
                'feeds_count': category.feeds.count(),
                'children': [build_tree(child) for child in category.children.filter(is_active=True)]
            }
        
        tree = [build_tree(cat) for cat in root_categories]
        
        # Mettre en cache pour 1 heure
        cache.set('feed_categories_tree', tree, timeout=3600)
        
        return Response(tree)


class FeedSourceViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des sources de flux"""
    
    serializer_class = FeedSourceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active', 'language', 'country']
    search_fields = ['name', 'description', 'url']
    ordering_fields = ['name', 'created_at', 'last_checked']
    ordering = ['name']
    
    def get_queryset(self):
        return FeedSource.objects.all().prefetch_related('feeds')
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        else:
            return [IsAuthenticated()]
    
    @action(detail=True, methods=['get'])
    def feeds(self, request, pk=None):
        """Récupérer les flux d'une source"""
        source = self.get_object()
        feeds = source.feeds.filter(is_active=True).order_by('-created_at')
        serializer = FeedListSerializer(feeds, many=True, context={'request': request})
        return Response(serializer.data)


class FeedCollectionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des relations Feed-Collection"""
    
    serializer_class = FeedCollectionSerializer
    permission_classes = [IsAuthenticated, CanManageFeedInCollection]
    
    def get_queryset(self):
        collection_id = self.kwargs.get('collection_id')
        if collection_id:
            return FeedCollection.objects.filter(
                collection_id=collection_id
            ).select_related('feed', 'collection', 'added_by')
        return FeedCollection.objects.none()
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        else:
            # return [IsAuthenticated(), CanManageFeedInCollection()]
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Créer une relation avec l'utilisateur connecté"""
        serializer.save(added_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, collection_id=None, pk=None):
        """Activer/désactiver un flux dans une collection"""
        feed_collection = self.get_object()
        feed_collection.is_active = not feed_collection.is_active
        feed_collection.save()
        
        return Response({
            'message': f"Flux {'activé' if feed_collection.is_active else 'désactivé'} dans la collection",
            'is_active': feed_collection.is_active
        })


class FeedSubscriptionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des abonnements aux flux"""
    
    serializer_class = FeedSubscriptionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['is_active', 'notify_on_new_articles']
    ordering_fields = ['subscribed_at', 'last_read']
    ordering = ['-subscribed_at']
    
    def get_queryset(self):
        user = self.request.user
        return FeedSubscription.objects.filter(
            user=user
        ).select_related('feed', 'user')
    
    def get_permissions(self):
        """Définir les permissions selon l'action"""
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        else:
            return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        """Créer un abonnement avec l'utilisateur connecté"""
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Marquer un abonnement comme lu"""
        subscription = self.get_object()
        subscription.last_read = timezone.now()
        subscription.save()
        
        return Response({'message': 'Abonnement marqué comme lu'})
    
    @action(detail=True, methods=['post'])
    def toggle_notifications(self, request, pk=None):
        """Activer/désactiver les notifications pour un abonnement"""
        subscription = self.get_object()
        subscription.notify_on_new_articles = not subscription.notify_on_new_articles
        subscription.save()
        
        return Response({
            'message': f"Notifications {'activées' if subscription.notify_on_new_articles else 'désactivées'}",
            'notify_on_new_articles': subscription.notify_on_new_articles
        })
