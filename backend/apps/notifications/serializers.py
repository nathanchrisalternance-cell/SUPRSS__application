from rest_framework import serializers
from .models import Notification, NotificationTemplate, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les notifications"""
    
    notification_type_display = serializers.CharField(
        source='get_notification_type_display', 
        read_only=True
    )
    time_ago = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'message', 'notification_type', 'notification_type_display',
            'is_read', 'is_sent', 'data', 'created_at', 'updated_at', 'time_ago'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_sent']
    
    def get_time_ago(self, obj):
        """Calculer le temps écoulé depuis la création"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - obj.created_at
        
        if diff < timedelta(minutes=1):
            return "À l'instant"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f"Il y a {minutes} min"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"Il y a {hours}h"
        else:
            days = int(diff.total_seconds() / 86400)
            return f"Il y a {days}j"


class NotificationCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de notifications"""
    
    class Meta:
        model = Notification
        fields = ['title', 'message', 'notification_type', 'data']


class NotificationUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour de notifications"""
    
    class Meta:
        model = Notification
        fields = ['is_read']


class NotificationTemplateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les modèles de notifications"""
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'title_template', 'message_template', 
            'notification_type', 'variables', 'is_active'
        ]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les préférences de notification"""
    
    class Meta:
        model = NotificationPreference
        fields = [
            'chat_notifications', 'system_notifications', 'alert_notifications',
            'feed_update_notifications', 'collection_shared_notifications',
            'article_recommended_notifications', 'user_mentioned_notifications',
            'email_notifications', 'push_notifications', 'in_app_notifications',
            'digest_frequency'
        ]


class NotificationPreferenceUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour des préférences"""
    
    class Meta:
        model = NotificationPreference
        fields = [
            'chat_notifications', 'system_notifications', 'alert_notifications',
            'feed_update_notifications', 'collection_shared_notifications',
            'article_recommended_notifications', 'user_mentioned_notifications',
            'email_notifications', 'push_notifications', 'in_app_notifications',
            'digest_frequency'
        ]


class NotificationSummarySerializer(serializers.ModelSerializer):
    """Sérialiseur pour le résumé des notifications"""
    
    notification_type_display = serializers.CharField(
        source='get_notification_type_display', 
        read_only=True
    )
    
    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'message', 'notification_type', 'notification_type_display',
            'is_read', 'created_at'
        ] 