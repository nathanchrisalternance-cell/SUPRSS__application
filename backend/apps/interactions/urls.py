from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Configuration du routeur DRF
router = DefaultRouter()
router.register(r'interactions', views.UserInteractionViewSet, basename='interaction')
router.register(r'ratings', views.UserRatingViewSet, basename='rating')
router.register(r'bookmarks', views.UserBookmarkViewSet, basename='bookmark')
router.register(r'activities', views.UserActivityViewSet, basename='activity')
router.register(r'follows', views.UserFollowViewSet, basename='follow')
router.register(r'tags', views.UserTagViewSet, basename='tag')
router.register(r'analytics', views.InteractionAnalyticsViewSet, basename='analytics')

app_name = 'interactions'

urlpatterns = [
    # Inclure les routes du routeur
    path('', include(router.urls)),
    
    # Routes personnalisées supplémentaires
    path('interactions/summary/', views.UserInteractionViewSet.as_view({
        'get': 'summary'
    }), name='interaction-summary'),
    
    path('interactions/my/', views.UserInteractionViewSet.as_view({
        'get': 'my_interactions'
    }), name='my-interactions'),
    
    path('interactions/content/', views.UserInteractionViewSet.as_view({
        'get': 'content_interactions'
    }), name='content-interactions'),
    
    path('interactions/bulk/', views.UserInteractionViewSet.as_view({
        'post': 'bulk_create'
    }), name='bulk-interactions'),
    
    path('ratings/content/', views.UserRatingViewSet.as_view({
        'get': 'content_ratings'
    }), name='content-ratings'),
    
    path('ratings/average/', views.UserRatingViewSet.as_view({
        'get': 'average_rating'
    }), name='average-rating'),
    
    path('bookmarks/folders/', views.UserBookmarkViewSet.as_view({
        'get': 'folders'
    }), name='bookmark-folders'),
    
    path('bookmarks/by-folder/', views.UserBookmarkViewSet.as_view({
        'get': 'by_folder'
    }), name='bookmarks-by-folder'),
    
    path('activities/my/', views.UserActivityViewSet.as_view({
        'get': 'my_activity'
    }), name='my-activity'),
    
    path('activities/feed/', views.UserActivityViewSet.as_view({
        'get': 'activity_feed'
    }), name='activity-feed'),
    
    path('follows/following/', views.UserFollowViewSet.as_view({
        'get': 'following'
    }), name='following'),
    
    path('follows/followers/', views.UserFollowViewSet.as_view({
        'get': 'followers'
    }), name='followers'),
    
    path('follows/mutual/', views.UserFollowViewSet.as_view({
        'get': 'mutual_follows'
    }), name='mutual-follows'),
    
    path('tags/my/', views.UserTagViewSet.as_view({
        'get': 'my_tags'
    }), name='my-tags'),
    
    path('tags/suggestions/', views.UserTagViewSet.as_view({
        'get': 'tag_suggestions'
    }), name='tag-suggestions'),
    
    path('analytics/content/', views.InteractionAnalyticsViewSet.as_view({
        'get': 'content_analytics'
    }), name='content-analytics'),
    
    path('analytics/update/', views.InteractionAnalyticsViewSet.as_view({
        'post': 'update_content_analytics'
    }), name='update-analytics'),
]

# Ajouter les routes du routeur aux URL patterns
urlpatterns += router.urls 