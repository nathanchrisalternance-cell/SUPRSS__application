from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from django.shortcuts import get_object_or_404
from datetime import timedelta

from .models import (
    Article, ArticleContent, ArticleInteraction, 
    ArticleComment, ArticleShare, ArticleCollection
)
from .serializers import (
    ArticleListSerializer, ArticleDetailSerializer, ArticleCreateSerializer,
    ArticleUpdateSerializer, ArticleInteractionSerializer, ArticleCommentSerializer,
    ArticleShareSerializer, ArticleCollectionSerializer, ArticleSearchSerializer,
    ArticleStatsSerializer, ArticleExportSerializer, ArticleCommentCreateSerializer
)
from .permissions import (
    CanReadArticle, CanEditArticle, CanDeleteArticle,
    CanCommentArticle, CanShareArticle, IsCommentOwner,
    CanModerateComments, PublicArticleAccess
)
from django.contrib.contenttypes.models import ContentType
from apps.interactions.models import UserInteraction
from apps.feeds.models import Feed, FeedCategory
from apps.collections.models import Collection


class ArticleViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des articles
    """
    queryset = Article.objects.select_related('feed').prefetch_related(
        'categories', 'content_versions', 'user_interactions',
        'comments', 'shares', 'collection_memberships'
    )
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'language', 'feed', 'categories', 'author']
    search_fields = ['title', 'description', 'content', 'author', 'tags']
    ordering_fields = ['published_date', 'created_at', 'title', 'view_count', 'share_count', 'comment_count']
    ordering = ['-published_date']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ArticleCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ArticleUpdateSerializer
        elif self.action == 'retrieve':
            return ArticleDetailSerializer
        return ArticleListSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [PublicArticleAccess]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated, CanEditArticle]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filtrer par collection si spécifiée
        collection_id = self.request.query_params.get('collection')
        if collection_id:
            try:
                collection = Collection.objects.get(pk=collection_id)
                if collection.visibility == 'public':
                    queryset = queryset.filter(collection_memberships__collection=collection)
                else:
                    # Vérifier l'appartenance à la collection privée
                    if self.request.user.is_authenticated:
                        if collection.members.filter(user=self.request.user).exists():
                            queryset = queryset.filter(collection_memberships__collection=collection)
                        else:
                            queryset = Article.objects.none()
                    else:
                        queryset = Article.objects.none()
            except Collection.DoesNotExist:
                queryset = Article.objects.none()
        
        # Filtrer par statut de lecture
        is_read = self.request.query_params.get('is_read')
        if is_read is not None:
            if self.request.user.is_authenticated:
                if is_read.lower() == 'true':
                    queryset = queryset.filter(user_interactions__user=self.request.user, user_interactions__interaction_type='read')
                else:
                    queryset = queryset.exclude(user_interactions__user=self.request.user, user_interactions__interaction_type='read')
        
        # Filtrer par favoris
        is_favorite = self.request.query_params.get('is_favorite')
        if is_favorite is not None:
            if self.request.user.is_authenticated:
                if is_favorite.lower() == 'true':
                    queryset = queryset.filter(user_interactions__user=self.request.user, user_interactions__interaction_type='favorite', user_interactions__value=True)
                else:
                    queryset = queryset.exclude(user_interactions__user=self.request.user, user_interactions__interaction_type='favorite', user_interactions__value=True)
        
        # Filtrer par date
        date_from = self.request.query_params.get('date_from')
        if date_from:
            try:
                queryset = queryset.filter(published_date__gte=date_from)
            except ValueError:
                pass
        
        date_to = self.request.query_params.get('date_to')
        if date_to:
            try:
                queryset = queryset.filter(published_date__lte=date_to)
            except ValueError:
                pass
        
        # Filtrer par tags
        tags = self.request.query_params.getlist('tags')
        if tags:
            for tag in tags:
                queryset = queryset.filter(tags__contains=[tag])
        
        return queryset.distinct()
    
    def perform_create(self, serializer):
        """Créer un article avec l'utilisateur actuel"""
        article = serializer.save()
        
        # Créer une version de contenu principale
        if article.content:
            ArticleContent.objects.create(
                article=article,
                content_type=article.content_type,
                content=article.content,
                language=article.language,
                is_primary=True
            )
    
    def perform_update(self, serializer):
        """Mettre à jour un article et créer une nouvelle version de contenu si nécessaire"""
        old_content = self.get_object().content
        article = serializer.save()
        
        # Créer une nouvelle version de contenu si le contenu a changé
        if article.content != old_content:
            ArticleContent.objects.create(
                article=article,
                content_type=article.content_type,
                content=article.content,
                language=article.language,
                is_primary=True
            )
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def mark_as_read(self, request, pk=None):
        """Marquer un article comme lu"""
        article = self.get_object()
        user = request.user
        
        interaction, created = ArticleInteraction.objects.get_or_create(
            user=user,
            article=article,
            interaction_type='read',
            defaults={'value': True}
        )
        
        if not created:
            interaction.value = True
            interaction.save()
        
        # Incrémenter le compteur de vues
        article.view_count += 1
        article.save()
        
        return Response({'status': 'Article marqué comme lu'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def toggle_favorite(self, request, pk=None):
        """Basculer le statut favori d'un article"""
        article = self.get_object()
        user = request.user
        
        interaction, created = ArticleInteraction.objects.get_or_create(
            user=user,
            article=article,
            interaction_type='favorite',
            defaults={'value': True}
        )
        
        interaction.value = not interaction.value
        interaction.save()
        
        status_text = 'ajouté aux favoris' if interaction.value else 'retiré des favoris'
        return Response({'status': f'Article {status_text}'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def bookmark(self, request, pk=None):
        """Ajouter/retirer un article des marque-pages"""
        article = self.get_object()
        user = request.user
        
        interaction, created = ArticleInteraction.objects.get_or_create(
            user=user,
            article=article,
            interaction_type='bookmark',
            defaults={'value': True}
        )
        
        interaction.value = not interaction.value
        interaction.save()
        
        status_text = 'ajouté aux marque-pages' if interaction.value else 'retiré des marque-pages'
        return Response({'status': f'Article {status_text}'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """Aimer/ne pas aimer un article"""
        article = self.get_object()
        user = request.user
        
        # Supprimer l'ancienne interaction dislike si elle existe
        ArticleInteraction.objects.filter(
            user=user,
            article=article,
            interaction_type='dislike'
        ).delete()
        
        interaction, created = ArticleInteraction.objects.get_or_create(
            user=user,
            article=article,
            interaction_type='like',
            defaults={'value': True}
        )
        
        interaction.value = not interaction.value
        interaction.save()
        
        if interaction.value:
            status_text = 'aimé'
        else:
            status_text = 'retiré des likes'
        
        return Response({'status': f'Article {status_text}'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def dislike(self, request, pk=None):
        """Ne pas aimer un article"""
        article = self.get_object()
        user = request.user
        
        # Supprimer l'ancienne interaction like si elle existe
        ArticleInteraction.objects.filter(
            user=user,
            article=article,
            interaction_type='like'
        ).delete()
        
        interaction, created = ArticleInteraction.objects.get_or_create(
            user=user,
            article=article,
            interaction_type='dislike',
            defaults={'value': True}
        )
        
        interaction.value = not interaction.value
        interaction.save()
        
        if interaction.value:
            status_text = 'ne pas aimé'
        else:
            status_text = 'retiré des dislikes'
        
        return Response({'status': f'Article {status_text}'})
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def search(self, request):
        """Recherche avancée d'articles"""
        serializer = ArticleSearchSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            queryset = self.get_queryset()
            
            # Recherche plein texte
            if data.get('query'):
                queryset = queryset.filter(
                    Q(title__icontains=data['query']) |
                    Q(description__icontains=data['query']) |
                    Q(content__icontains=data['query']) |
                    Q(author__icontains=data['query']) |
                    Q(tags__contains=[data['query']])
                )
            
            # Filtres supplémentaires
            if data.get('feed'):
                queryset = queryset.filter(feed_id=data['feed'])
            
            if data.get('category'):
                queryset = queryset.filter(categories__id=data['category'])
            
            if data.get('status'):
                queryset = queryset.filter(status=data['status'])
            
            if data.get('language'):
                queryset = queryset.filter(language=data['language'])
            
            if data.get('author'):
                queryset = queryset.filter(author__icontains=data['author'])
            
            if data.get('date_from'):
                queryset = queryset.filter(published_date__gte=data['date_from'])
            
            if data.get('date_to'):
                queryset = queryset.filter(published_date__lte=data['date_to'])
            
            # Tri
            if data.get('ordering'):
                queryset = queryset.order_by(data['ordering'])
            
            # Pagination
            page = data.get('page', 1)
            page_size = data.get('page_size', 50)
            start = (page - 1) * page_size
            end = start + page_size
            
            articles = queryset[start:end]
            serializer = ArticleListSerializer(articles, many=True, context={'request': request})
            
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
        """Statistiques des articles"""
        user = request.user
        
        # Articles de l'utilisateur
        user_articles = Article.objects.filter(collection_memberships__added_by=user)
        
        # Statistiques globales
        total_articles = Article.objects.count()
        total_words = Article.objects.aggregate(total=Sum('word_count'))['total'] or 0
        total_reading_time = Article.objects.aggregate(total=Sum('reading_time'))['total'] or 0
        average_reading_time = Article.objects.aggregate(avg=Avg('reading_time'))['avg'] or 0
        
        # Articles par statut
        articles_by_status = dict(Article.objects.values_list('status').annotate(count=Count('id')))
        
        # Articles par langue
        articles_by_language = dict(Article.objects.exclude(language__isnull=True).values_list('language').annotate(count=Count('id')))
        
        # Articles par flux
        articles_by_feed = dict(Article.objects.values_list('feed__title').annotate(count=Count('id')))
        
        # Articles par catégorie
        articles_by_category = dict(Article.objects.values_list('categories__name').annotate(count=Count('id')))
        
        # Articles récents et populaires
        recent_articles_count = Article.objects.filter(
            published_date__gte=timezone.now() - timedelta(days=1)
        ).count()
        
        popular_articles_count = Article.objects.filter(view_count__gt=100).count()
        
        # Top flux
        top_feeds = list(Article.objects.values('feed__title').annotate(
            count=Count('id')
        ).order_by('-count')[:10])
        
        # Top catégories
        top_categories = list(Article.objects.values('categories__name').annotate(
            count=Count('id')
        ).order_by('-count')[:10])
        
        # Tendances de lecture (7 derniers jours)
        reading_trends = []
        for i in range(7):
            date = timezone.now() - timedelta(days=i)
            count = Article.objects.filter(
                user_interactions__interaction_type='read',
                user_interactions__created_at__date=date.date()
            ).count()
            reading_trends.append({
                'date': date.date().isoformat(),
                'count': count
            })
        
        stats_data = {
            'total_articles': total_articles,
            'total_words': total_words,
            'total_reading_time': total_reading_time,
            'average_reading_time': round(average_reading_time, 1),
            'articles_by_status': articles_by_status,
            'articles_by_language': articles_by_language,
            'articles_by_feed': articles_by_feed,
            'articles_by_category': articles_by_category,
            'recent_articles_count': recent_articles_count,
            'popular_articles_count': popular_articles_count,
            'top_feeds': top_feeds,
            'top_categories': top_categories,
            'reading_trends': reading_trends
        }
        
        serializer = ArticleStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def export(self, request):
        """Exporter des articles"""
        serializer = ArticleExportSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            queryset = self.get_queryset()
            
            # Appliquer les filtres d'export
            if data.get('date_from'):
                queryset = queryset.filter(published_date__gte=data['date_from'])
            
            if data.get('date_to'):
                queryset = queryset.filter(published_date__lte=data['date_to'])
            
            if data.get('feeds'):
                queryset = queryset.filter(feed_id__in=data['feeds'])
            
            if data.get('categories'):
                queryset = queryset.filter(categories__id__in=data['categories'])
            
            if data.get('status'):
                queryset = queryset.filter(status=data['status'])
            
            # Sérialiser selon le format demandé
            if data['format'] == 'json':
                if data['include_content']:
                    article_serializer = ArticleDetailSerializer
                else:
                    article_serializer = ArticleListSerializer
                
                articles_data = article_serializer(queryset, many=True, context={'request': request}).data
                
                return Response({
                    'format': 'json',
                    'count': len(articles_data),
                    'articles': articles_data
                })
            
            elif data['format'] == 'csv':
                # Logique pour l'export CSV
                return Response({'status': 'Export CSV en cours de développement'})
            
            elif data['format'] == 'opml':
                # Logique pour l'export OPML
                return Response({'status': 'Export OPML en cours de développement'})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ArticleInteractionViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des interactions utilisateur avec les articles
    """
    serializer_class = ArticleInteractionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        return ArticleInteraction.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ArticleCommentViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des commentaires sur les articles
    """
    serializer_class = ArticleCommentSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['article', 'parent_comment', 'is_public', 'is_moderated']
    ordering = ['created_at']
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        return ArticleComment.objects.select_related('user', 'article', 'parent_comment').prefetch_related('replies')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ArticleCommentCreateSerializer
        return ArticleCommentSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [PublicArticleAccess]
        elif self.action in ['create']:
            permission_classes = [IsAuthenticated, CanCommentArticle]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated, IsCommentOwner]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        # Assigner l'article depuis la route imbriquée si présent
        article_id = self.kwargs.get('article_pk') or self.kwargs.get('article_id') or self.kwargs.get('article')
        if not article_id:
            # Fallback: récupérer depuis le payload si présent
            article_id = self.request.data.get('article')
        if article_id:
            serializer.save(user=self.request.user, article_id=article_id)
        else:
            # Fallback: si le payload inclut déjà l'article (via serializer create dédié)
            serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, CanModerateComments])
    def moderate(self, request, pk=None):
        """Modérer un commentaire"""
        comment = self.get_object()
        is_moderated = request.data.get('is_moderated', True)
        
        comment.is_moderated = is_moderated
        comment.save()
        
        return Response({'status': 'Commentaire modéré'})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        """Aimer / retirer le like d'un commentaire"""
        comment = self.get_object()
        user = request.user
        ct = ContentType.objects.get_for_model(comment)
        interaction, _ = UserInteraction.objects.get_or_create(
            user=user,
            content_type=ct,
            object_id=comment.id,
            interaction_type='like',
            defaults={'value': True}
        )
        interaction.value = not interaction.value if interaction.pk else True
        interaction.save()
        
        # Recalculer le nombre de likes
        like_count = UserInteraction.objects.filter(
            content_type=ct,
            object_id=comment.id,
            interaction_type='like',
            value=True
        ).count()
        return Response({'liked_by_user': interaction.value, 'like_count': like_count})
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def reply(self, request, pk=None):
        """Répondre à un commentaire"""
        parent_comment = self.get_object()
        
        serializer = ArticleCommentCreateSerializer(data=request.data)
        if serializer.is_valid():
            reply = serializer.save(
                user=request.user,
                article=parent_comment.article,
                parent_comment=parent_comment
            )
            
            return Response(ArticleCommentSerializer(reply).data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ArticleShareViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion du partage d'articles
    """
    serializer_class = ArticleShareSerializer
    permission_classes = [IsAuthenticated, CanShareArticle]
    
    def get_queryset(self):
        return ArticleShare.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        article_id = self.kwargs.get('article_pk') or self.kwargs.get('article_id') or self.request.data.get('article')
        if article_id:
            serializer.save(user=self.request.user, article_id=article_id)
        else:
            serializer.save(user=self.request.user)
        
        # Incrémenter le compteur de partages
        article = serializer.instance.article
        article.share_count += 1
        article.save()


class ArticleCollectionViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion de l'association articles-collections
    """
    serializer_class = ArticleCollectionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return ArticleCollection.objects.filter(added_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def toggle_featured(self, request, pk=None):
        """Basculer le statut "mis en avant" d'un article dans une collection"""
        article_collection = self.get_object()
        article_collection.is_featured = not article_collection.is_featured
        article_collection.save()
        
        status_text = 'mis en avant' if article_collection.is_featured else 'retiré des articles en avant'
        return Response({'status': f'Article {status_text}'})
