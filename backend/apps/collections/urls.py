from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CollectionViewSet,
    CollectionMemberViewSet,
    CollectionInvitationViewSet,
    PublicInvitationViewSet
)

# Router principal
router = DefaultRouter()
router.register(r'collections', CollectionViewSet, basename='collection')
router.register(r'invitations', CollectionInvitationViewSet, basename='invitation')
router.register(r'public-invitations', PublicInvitationViewSet, basename='public-invitation')

app_name = 'collections'

urlpatterns = [
    # URLs du router principal
    path('', include(router.urls)),
    
    # URLs nested manuelles pour les membres de collection
    path('collections/<uuid:collection_id>/members/', 
         CollectionMemberViewSet.as_view({'get': 'list', 'post': 'create'}), 
         name='collection-members-list'),
    path('collections/<uuid:collection_id>/members/<uuid:pk>/', 
         CollectionMemberViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), 
         name='collection-members-detail'),
    path('collections/<uuid:collection_id>/members/<uuid:pk>/promote/', 
         CollectionMemberViewSet.as_view({'post': 'promote'}), 
         name='collection-members-promote'),
    path('collections/<uuid:collection_id>/members/<uuid:pk>/remove/', 
         CollectionMemberViewSet.as_view({'post': 'remove'}), 
         name='collection-members-remove'),
]

