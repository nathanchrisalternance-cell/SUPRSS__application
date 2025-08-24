from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
    TokenBlacklistView
)

from .views import (
    AuthViewSet,
    UserViewSet,
    UserPreferencesViewSet,
    OAuthProviderViewSet
)

# Configuration du router pour les ViewSets
router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')
router.register(r'preferences', UserPreferencesViewSet, basename='preferences')
router.register(r'oauth', OAuthProviderViewSet, basename='oauth')

app_name = 'accounts'

urlpatterns = [
    # URLs du router
    path('', include(router.urls)),
    
    # URLs JWT personnalisées
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('token/blacklist/', TokenBlacklistView.as_view(), name='token_blacklist'),
] 