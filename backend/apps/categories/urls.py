from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers
from . import views

# Router principal pour les catégories
router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename='category')
router.register(r'category-hierarchies', views.CategoryHierarchyViewSet, basename='category-hierarchy')
router.register(r'category-permissions', views.CategoryPermissionViewSet, basename='category-permission')
router.register(r'category-tags', views.CategoryTagViewSet, basename='category-tag')
router.register(r'category-collections', views.CategoryCollectionViewSet, basename='category-collection')

# Router imbriqué pour les permissions de catégories
category_router = routers.NestedDefaultRouter(router, r'categories', lookup='category')
category_router.register(r'permissions', views.CategoryPermissionViewSet, basename='category-permission')

# Router imbriqué pour les tags de catégories
category_tag_router = routers.NestedDefaultRouter(router, r'categories', lookup='category')
category_tag_router.register(r'tags', views.CategoryTagViewSet, basename='category-tag')

# Router imbriqué pour les collections de catégories
category_collection_router = routers.NestedDefaultRouter(router, r'categories', lookup='category')
category_collection_router.register(r'collections', views.CategoryCollectionViewSet, basename='category-collection')

urlpatterns = [
    # URLs principales
    path('', include(router.urls)),
    
    # URLs imbriquées
    path('', include(category_router.urls)),
    path('', include(category_tag_router.urls)),
    path('', include(category_collection_router.urls)),
] 