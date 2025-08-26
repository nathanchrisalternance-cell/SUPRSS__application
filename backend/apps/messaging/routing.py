from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # WebSocket pour une conversation spécifique
    re_path(
        r'ws/chat/(?P<conversation_id>[^/]+)/$',
        consumers.ChatConsumer.as_asgi()
    ),
    
    # WebSocket pour les notifications personnelles
    re_path(
        r'ws/notifications/$',
        consumers.NotificationConsumer.as_asgi()
    ),
] 