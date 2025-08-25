
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API URLs
    path('api/v1/', include('apps.accounts.urls')),
    path('api/v1/', include('apps.collections.urls')),
    path('api/v1/', include('apps.feeds.urls')),
    path('api/v1/', include('apps.articles.urls')),
    path('api/v1/', include('apps.categories.urls')),
]
