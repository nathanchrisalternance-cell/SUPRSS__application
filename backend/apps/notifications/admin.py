from django.contrib import admin
from .models import Notification, NotificationTemplate, NotificationPreference


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Administration des notifications"""
    
    list_display = [
        'id', 'user', 'title', 'notification_type', 'is_read', 'is_sent', 'created_at'
    ]
    list_filter = [
        'notification_type', 'is_read', 'is_sent', 'created_at', 'updated_at'
    ]
    search_fields = ['user__username', 'user__email', 'title', 'message']
    readonly_fields = ['id', 'created_at', 'updated_at', 'sent_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'title', 'message', 'notification_type')
        }),
        ('Statut', {
            'fields': ('is_read', 'is_sent', 'sent_at')
        }),
        ('Données', {
            'fields': ('data', 'content_type', 'object_id'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_sent', 'delete_selected']
    
    def mark_as_read(self, request, queryset):
        """Marquer les notifications sélectionnées comme lues"""
        count = queryset.update(is_read=True)
        self.message_user(request, f'{count} notifications marquées comme lues.')
    mark_as_read.short_description = "Marquer comme lues"
    
    def mark_as_sent(self, request, queryset):
        """Marquer les notifications sélectionnées comme envoyées"""
        from django.utils import timezone
        count = queryset.update(is_sent=True, sent_at=timezone.now())
        self.message_user(request, f'{count} notifications marquées comme envoyées.')
    mark_as_sent.short_description = "Marquer comme envoyées"


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """Administration des modèles de notifications"""
    
    list_display = [
        'name', 'notification_type', 'is_active', 'created_at'
    ]
    list_filter = ['notification_type', 'is_active', 'created_at', 'updated_at']
    search_fields = ['name', 'title_template', 'message_template']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'name', 'notification_type', 'is_active')
        }),
        ('Templates', {
            'fields': ('title_template', 'message_template')
        }),
        ('Variables', {
            'fields': ('variables',),
            'help_text': 'Liste des variables disponibles dans le template (format JSON)'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_templates', 'deactivate_templates']
    
    def activate_templates(self, request, queryset):
        """Activer les modèles sélectionnés"""
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} modèles activés.')
    activate_templates.short_description = "Activer les modèles"
    
    def deactivate_templates(self, request, queryset):
        """Désactiver les modèles sélectionnés"""
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} modèles désactivés.')
    deactivate_templates.short_description = "Désactiver les modèles"


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Administration des préférences de notification"""
    
    list_display = [
        'user', 'chat_notifications', 'system_notifications', 'email_notifications', 'digest_frequency'
    ]
    list_filter = [
        'chat_notifications', 'system_notifications', 'alert_notifications',
        'email_notifications', 'push_notifications', 'in_app_notifications',
        'digest_frequency', 'created_at', 'updated_at'
    ]
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('id', 'user')
        }),
        ('Préférences par type', {
            'fields': (
                'chat_notifications', 'system_notifications', 'alert_notifications',
                'feed_update_notifications', 'collection_shared_notifications',
                'article_recommended_notifications', 'user_mentioned_notifications'
            )
        }),
        ('Préférences de livraison', {
            'fields': (
                'email_notifications', 'push_notifications', 'in_app_notifications'
            )
        }),
        ('Fréquence', {
            'fields': ('digest_frequency',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['reset_to_defaults']
    
    def reset_to_defaults(self, request, queryset):
        """Réinitialiser les préférences aux valeurs par défaut"""
        for preference in queryset:
            preference.delete()
            # Créer de nouvelles préférences avec les valeurs par défaut
            NotificationPreference.objects.create(user=preference.user)
        
        count = queryset.count()
        self.message_user(request, f'{count} préférences réinitialisées aux valeurs par défaut.')
    reset_to_defaults.short_description = "Réinitialiser aux valeurs par défaut"
