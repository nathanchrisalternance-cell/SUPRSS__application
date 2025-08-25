from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from . import views

# Router principal pour les flux
router = DefaultRouter()
router.register(r'feeds', views.FeedViewSet, basename='feed')
router.register(r'categories', views.FeedCategoryViewSet, basename='feedcategory')
router.register(r'sources', views.FeedSourceViewSet, basename='feedsource')
router.register(r'subscriptions', views.FeedSubscriptionViewSet, basename='feedsubscription')

# Router imbriqué pour les flux dans les collections
collection_router = routers.NestedDefaultRouter(router, r'feeds', lookup='feed')
collection_router.register(r'collections', views.FeedCollectionViewSet, basename='feed-collection')

# URLs pour les actions spéciales
urlpatterns = [
    # Actions globales pour les flux (AVANT les routers pour éviter les conflits)
    path('feeds/validate-url/', views.FeedViewSet.as_view({'post': 'validate_url'}), name='feed-validate-url'),
    path('feeds/discover/', views.FeedViewSet.as_view({'post': 'discover'}), name='feed-discover'),
    path('feeds/my-feeds/', views.FeedViewSet.as_view({'get': 'my_feeds'}), name='feed-my-feeds'),
    path('feeds/stats/', views.FeedViewSet.as_view({'get': 'stats'}), name='feed-stats'),
    
    # Inclure les routers
    path('', include(router.urls)),
    path('', include(collection_router.urls)),
    
    # Actions spéciales pour les flux spécifiques
    path('feeds/<uuid:pk>/update/', views.FeedViewSet.as_view({'post': 'update_now'}), name='feed-update'),
    path('feeds/<uuid:pk>/subscribe/', views.FeedViewSet.as_view({'post': 'subscribe'}), name='feed-subscribe'),
    path('feeds/<uuid:pk>/unsubscribe/', views.FeedViewSet.as_view({'post': 'unsubscribe'}), name='feed-unsubscribe'),
    
    # Actions pour les catégories
    path('categories/<uuid:pk>/feeds/', views.FeedCategoryViewSet.as_view({'get': 'feeds'}), name='category-feeds'),
    path('categories/tree/', views.FeedCategoryViewSet.as_view({'get': 'tree'}), name='category-tree'),
    
    # Actions pour les sources
    path('sources/<uuid:pk>/feeds/', views.FeedSourceViewSet.as_view({'get': 'feeds'}), name='source-feeds'),
    
    # Actions pour les abonnements
    path('subscriptions/<uuid:pk>/mark-read/', views.FeedSubscriptionViewSet.as_view({'post': 'mark_as_read'}), name='subscription-mark-read'),
    path('subscriptions/<uuid:pk>/toggle-notifications/', views.FeedSubscriptionViewSet.as_view({'post': 'toggle_notifications'}), name='subscription-toggle-notifications'),
]

# Ajouter les URLs des collections imbriquées
collection_urlpatterns = [
    path('collections/<uuid:collection_id>/feeds/', views.FeedCollectionViewSet.as_view({'get': 'list', 'post': 'create'}), name='collection-feeds'),
    path('collections/<uuid:collection_id>/feeds/<uuid:pk>/', views.FeedCollectionViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), name='collection-feed-detail'),
    path('collections/<uuid:collection_id>/feeds/<uuid:pk>/toggle-active/', views.FeedCollectionViewSet.as_view({'post': 'toggle_active'}), name='collection-feed-toggle-active'),
]

urlpatterns.extend(collection_urlpatterns)
