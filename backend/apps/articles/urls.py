from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from . import views

# Router principal pour les articles
router = DefaultRouter()
router.register(r'articles', views.ArticleViewSet, basename='article')
router.register(r'article-interactions', views.ArticleInteractionViewSet, basename='article-interaction')
router.register(r'article-comments', views.ArticleCommentViewSet, basename='article-comment')
router.register(r'article-shares', views.ArticleShareViewSet, basename='article-share')
router.register(r'article-collections', views.ArticleCollectionViewSet, basename='article-collection')

# Router imbriqué pour les commentaires d'articles
article_router = routers.NestedDefaultRouter(router, r'articles', lookup='article')
article_router.register(r'comments', views.ArticleCommentViewSet, basename='article-comment')

# Router imbriqué pour les interactions d'articles
article_interaction_router = routers.NestedDefaultRouter(router, r'articles', lookup='article')
article_interaction_router.register(r'interactions', views.ArticleInteractionViewSet, basename='article-interaction')

# Router imbriqué pour les partages d'articles
article_share_router = routers.NestedDefaultRouter(router, r'articles', lookup='article')
article_share_router.register(r'shares', views.ArticleShareViewSet, basename='article-share')

# Router imbriqué pour les collections d'articles
article_collection_router = routers.NestedDefaultRouter(router, r'articles', lookup='article')
article_collection_router.register(r'collections', views.ArticleCollectionViewSet, basename='article-collection')

urlpatterns = [
    # URLs principales
    path('', include(router.urls)),
    
    # URLs imbriquées
    path('', include(article_router.urls)),
    path('', include(article_interaction_router.urls)),
    path('', include(article_share_router.urls)),
    path('', include(article_collection_router.urls)),
] 