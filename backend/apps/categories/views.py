from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum, Avg
from django.utils import timezone
from django.shortcuts import get_object_or_404
from mptt.templatetags.mptt_tags import cache_tree_children

from .models import (
    Category, CategoryHierarchy, CategoryPermission, 
    CategoryTag, CategoryCollection
)
from .serializers import (
    CategoryListSerializer, CategoryDetailSerializer, CategoryCreateSerializer,
    CategoryUpdateSerializer, CategoryTreeSerializer, CategoryHierarchySerializer,
    CategoryHierarchyCreateSerializer, CategoryPermissionSerializer,
    CategoryPermissionCreateSerializer, CategoryTagSerializer, CategoryTagCreateSerializer,
    CategoryCollectionSerializer, CategoryCollectionCreateSerializer,
    CategorySearchSerializer, CategoryStatsSerializer, CategoryExportSerializer,
    CategoryImportSerializer
)
from .permissions import (
    CanViewCategory, CanEditCategory, CanDeleteCategory,
    CanManageCategory, CanPublishCategory, IsCategoryOwner,
    PublicCategoryAccess, CategoryHierarchyPermission, CategoryTagPermission
)


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des catégories
    """
    queryset = Category.objects.select_related('parent', 'created_by').prefetch_related(
        'children', 'permissions', 'tags', 'collection_memberships'
    )
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'is_public', 'parent', 'created_by']
    search_fields = ['name', 'description', 'slug']
    ordering_fields = ['name', 'sort_order', 'created_at', 'feeds_count', 'articles_count']
    ordering = ['sort_order', 'name']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return CategoryUpdateSerializer
        elif self.action == 'retrieve':
            return CategoryDetailSerializer
        elif self.action == 'tree':
            return CategoryTreeSerializer
        return CategoryListSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'tree']:
            permission_classes = [PublicCategoryAccess]
        elif self.action in ['create']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated, CanEditCategory]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filtrer par niveau si spécifié
        level = self.request.query_params.get('level')
        if level:
            try:
                level = int(level)
                queryset = queryset.filter(level=level)
            except ValueError:
                pass
        
        # Filtrer par catégorie parente
        parent_id = self.request.query_params.get('parent')
        if parent_id:
            try:
                parent = Category.objects.get(pk=parent_id)
                queryset = queryset.filter(parent=parent)
            except Category.DoesNotExist:
                queryset = Category.objects.none()
        
        # Filtrer par créateur
        created_by = self.request.query_params.get('created_by')
        if created_by:
            queryset = queryset.filter(created_by_id=created_by)
        
        # Filtrer par statut
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        is_public = self.request.query_params.get('is_public')
        if is_public is not None:
            queryset = queryset.filter(is_public=is_public.lower() == 'true')
        
        # Filtrer par présence de flux/articles
        has_feeds = self.request.query_params.get('has_feeds')
        if has_feeds is not None:
            if has_feeds.lower() == 'true':
                queryset = queryset.filter(feeds_count__gt=0)
            else:
                queryset = queryset.filter(feeds_count=0)
        
        has_articles = self.request.query_params.get('has_articles')
        if has_articles is not None:
            if has_articles.lower() == 'true':
                queryset = queryset.filter(articles_count__gt=0)
            else:
                queryset = queryset.filter(articles_count=0)
        
        return queryset
    
    def perform_create(self, serializer):
        """Créer une catégorie avec l'utilisateur actuel"""
        serializer.save(created_by=self.request.user)
    
    def perform_update(self, serializer):
        """Mettre à jour une catégorie"""
        category = serializer.save()
        
        # Mettre à jour les compteurs
        category.update_counts()
        
        # Mettre à jour les compteurs des catégories parentes
        if category.parent:
            category.parent.update_counts()
    
    def perform_destroy(self, instance):
        """Supprimer une catégorie"""
        # Mettre à jour les compteurs des catégories parentes
        if instance.parent:
            instance.parent.update_counts()
        
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """Récupérer l'arbre complet des catégories"""
        root_categories = Category.objects.filter(
            parent__isnull=True,
            is_active=True
        ).order_by('sort_order', 'name')
        
        serializer = CategoryTreeSerializer(root_categories, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def roots(self, request):
        """Récupérer les catégories racines"""
        root_categories = Category.objects.filter(
            parent__isnull=True,
            is_active=True
        ).order_by('sort_order', 'name')
        
        serializer = CategoryListSerializer(root_categories, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def children(self, request, pk=None):
        """Récupérer les enfants d'une catégorie"""
        category = self.get_object()
        children = category.get_children().filter(is_active=True).order_by('sort_order', 'name')
        
        serializer = CategoryListSerializer(children, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def descendants(self, request, pk=None):
        """Récupérer tous les descendants d'une catégorie"""
        category = self.get_object()
        descendants = category.get_descendants(include_self=False).filter(is_active=True).order_by('sort_order', 'name')
        
        serializer = CategoryListSerializer(descendants, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def ancestors(self, request, pk=None):
        """Récupérer tous les ancêtres d'une catégorie"""
        category = self.get_object()
        ancestors = category.get_ancestors(include_self=False).order_by('level')
        
        serializer = CategoryListSerializer(ancestors, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def move(self, request, pk=None):
        """Déplacer une catégorie dans la hiérarchie"""
        category = self.get_object()
        new_parent_id = request.data.get('new_parent')
        
        if new_parent_id:
            try:
                new_parent = Category.objects.get(pk=new_parent_id)
                
                # Vérifier que la nouvelle parente n'est pas un descendant
                if category.is_descendant_of(new_parent):
                    return Response(
                        {'error': 'Une catégorie ne peut pas être déplacée vers un de ses descendants'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                category.move_to(new_parent)
                category.save()
                
                # Mettre à jour les compteurs
                category.update_counts()
                if new_parent:
                    new_parent.update_counts()
                
                return Response({'status': 'Catégorie déplacée avec succès'})
                
            except Category.DoesNotExist:
                return Response(
                    {'error': 'Catégorie parente non trouvée'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Déplacer vers la racine
            category.move_to(None)
            category.save()
            category.update_counts()
            
            return Response({'status': 'Catégorie déplacée vers la racine'})
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def search(self, request):
        """Recherche avancée de catégories"""
        serializer = CategorySearchSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            queryset = self.get_queryset()
            
            # Recherche par nom ou description
            if data.get('query'):
                queryset = queryset.filter(
                    Q(name__icontains=data['query']) |
                    Q(description__icontains=data['query']) |
                    Q(slug__icontains=data['query'])
                )
            
            # Filtres supplémentaires
            if data.get('parent'):
                queryset = queryset.filter(parent_id=data['parent'])
            
            if data.get('is_active') is not None:
                queryset = queryset.filter(is_active=data['is_active'])
            
            if data.get('is_public') is not None:
                queryset = queryset.filter(is_public=data['is_public'])
            
            if data.get('created_by'):
                queryset = queryset.filter(created_by_id=data['created_by'])
            
            if data.get('has_feeds') is not None:
                if data['has_feeds']:
                    queryset = queryset.filter(feeds_count__gt=0)
                else:
                    queryset = queryset.filter(feeds_count=0)
            
            if data.get('has_articles') is not None:
                if data['has_articles']:
                    queryset = queryset.filter(articles_count__gt=0)
                else:
                    queryset = queryset.filter(articles_count=0)
            
            if data.get('level') is not None:
                queryset = queryset.filter(level=data['level'])
            
            # Tri
            if data.get('ordering'):
                queryset = queryset.order_by(data['ordering'])
            
            # Pagination
            page = data.get('page', 1)
            page_size = data.get('page_size', 50)
            start = (page - 1) * page_size
            end = start + page_size
            
            categories = queryset[start:end]
            serializer = CategoryListSerializer(categories, many=True, context={'request': request})
            
            return Response({
                'results': serializer.data,
                'count': queryset.count(),
                'page': page,
                'page_size': page_size,
                'total_pages': (queryset.count() + page_size - 1) // page_size
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def stats(self, request):
        """Statistiques des catégories"""
        # Statistiques globales
        total_categories = Category.objects.count()
        root_categories_count = Category.objects.filter(parent__isnull=True).count()
        leaf_categories_count = Category.objects.filter(children__isnull=True).count()
        active_categories_count = Category.objects.filter(is_active=True).count()
        public_categories_count = Category.objects.filter(is_public=True).count()
        
        # Catégories par niveau
        categories_by_level = dict(Category.objects.values_list('level').annotate(count=Count('id')))
        
        # Top catégories par nombre de flux
        top_categories_by_feeds = list(Category.objects.values('name').annotate(
            count=Count('feeds_count')
        ).order_by('-count')[:10])
        
        # Top catégories par nombre d'articles
        top_categories_by_articles = list(Category.objects.values('name').annotate(
            count=Count('articles_count')
        ).order_by('-count')[:10])
        
        # Catégories par créateur
        categories_by_creator = dict(Category.objects.values_list('created_by__username').annotate(count=Count('id')))
        
        stats_data = {
            'total_categories': total_categories,
            'root_categories_count': root_categories_count,
            'leaf_categories_count': leaf_categories_count,
            'active_categories_count': active_categories_count,
            'public_categories_count': public_categories_count,
            'categories_by_level': categories_by_level,
            'top_categories_by_feeds': top_categories_by_feeds,
            'top_categories_by_articles': top_categories_by_articles,
            'categories_by_creator': categories_by_creator
        }
        
        serializer = CategoryStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def export(self, request):
        """Exporter des catégories"""
        serializer = CategoryExportSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            queryset = self.get_queryset()
            
            # Appliquer les filtres d'export
            if data.get('categories'):
                queryset = queryset.filter(id__in=data['categories'])
            
            if data.get('levels'):
                queryset = queryset.filter(level__in=data['levels'])
            
            if data.get('is_active') is not None:
                queryset = queryset.filter(is_active=data['is_active'])
            
            if data.get('is_public') is not None:
                queryset = queryset.filter(is_public=data['is_public'])
            
            # Sérialiser selon le format demandé
            if data['format'] == 'json':
                if data['include_hierarchy']:
                    # Exporter avec la hiérarchie
                    root_categories = queryset.filter(parent__isnull=True)
                    export_data = CategoryTreeSerializer(root_categories, many=True, context={'request': request}).data
                else:
                    # Export simple
                    export_data = CategoryListSerializer(queryset, many=True, context={'request': request}).data
                
                return Response({
                    'format': 'json',
                    'count': len(export_data),
                    'categories': export_data
                })
            
            elif data['format'] == 'csv':
                # Logique pour l'export CSV
                return Response({'status': 'Export CSV en cours de développement'})
            
            elif data['format'] == 'xml':
                # Logique pour l'export XML
                return Response({'status': 'Export XML en cours de développement'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def import_categories(self, request):
        """Importer des catégories"""
        serializer = CategoryImportSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            # Logique d'import
            return Response({'status': 'Import en cours de développement'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoryHierarchyViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des relations hiérarchiques entre catégories
    """
    serializer_class = CategoryHierarchySerializer
    permission_classes = [IsAuthenticated, CategoryHierarchyPermission]
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        return CategoryHierarchy.objects.select_related('parent', 'child')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryHierarchyCreateSerializer
        return CategoryHierarchySerializer
    
    def perform_create(self, serializer):
        serializer.save()


class CategoryPermissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des permissions sur les catégories
    """
    serializer_class = CategoryPermissionSerializer
    permission_classes = [IsAuthenticated, CanManageCategory]
    
    def get_queryset(self):
        return CategoryPermission.objects.select_related('category', 'user', 'granted_by')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryPermissionCreateSerializer
        return CategoryPermissionSerializer
    
    def perform_create(self, serializer):
        serializer.save(granted_by=self.request.user)


class CategoryTagViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des tags de catégories
    """
    serializer_class = CategoryTagSerializer
    permission_classes = [IsAuthenticated, CategoryTagPermission]
    
    def get_queryset(self):
        return CategoryTag.objects.select_related('category', 'created_by')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryTagCreateSerializer
        return CategoryTagSerializer
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CategoryCollectionViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion de l'association catégories-collections
    """
    serializer_class = CategoryCollectionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return CategoryCollection.objects.filter(added_by=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryCollectionCreateSerializer
        return CategoryCollectionSerializer
    
    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def toggle_featured(self, request, pk=None):
        """Basculer le statut "mis en avant" d'une catégorie dans une collection"""
        category_collection = self.get_object()
        category_collection.is_featured = not category_collection.is_featured
        category_collection.save()
        
        status_text = 'mise en avant' if category_collection.is_featured else 'retirée des catégories en avant'
        return Response({'status': f'Catégorie {status_text}'})
