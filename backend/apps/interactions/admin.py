from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    UserInteraction, UserRating, UserBookmark, UserActivity,
    UserFollow, UserTag, InteractionAnalytics
)


@admin.register(UserInteraction)
class UserInteractionAdmin(admin.ModelAdmin):
    """Admin pour les interactions utilisateur"""
    
    list_display = [
        'id', 'user', 'interaction_type', 'value', 'content_type_display',
        'created_at', 'ip_address'
    ]
    list_filter = [
        'interaction_type', 'value', 'created_at', 'updated_at',
        'content_type'
    ]
    search_fields = [
        'user__username', 'user__email', 'interaction_type',
        'metadata', 'ip_address'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at', 'ip_address', 'user_agent']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'interaction_type', 'value')
        }),
        ('Contenu', {
            'fields': ('content_type', 'object_id', 'content_object_link')
        }),
        ('Métadonnées', {
            'fields': ('metadata', 'ip_address', 'user_agent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        return f"{obj.content_type.app_label}.{obj.content_type.model}"
    content_type_display.short_description = 'Type de contenu'
    
    def content_object_link(self, obj):
        """Lien vers l'objet de contenu"""
        if obj.content_object:
            if hasattr(obj.content_object, 'get_absolute_url'):
                return format_html(
                    '<a href="{}">{}</a>',
                    obj.content_object.get_absolute_url(),
                    str(obj.content_object)
                )
            else:
                return str(obj.content_object)
        return "Objet supprimé"
    content_object_link.short_description = 'Objet de contenu'
    
    def has_add_permission(self, request):
        """Désactiver l'ajout manuel d'interactions"""
        return False


@admin.register(UserRating)
class UserRatingAdmin(admin.ModelAdmin):
    """Admin pour les évaluations utilisateur"""
    
    list_display = [
        'id', 'user', 'rating', 'content_type_display', 'is_public',
        'created_at', 'updated_at'
    ]
    list_filter = [
        'rating', 'is_public', 'created_at', 'updated_at', 'content_type'
    ]
    search_fields = [
        'user__username', 'user__email', 'review', 'tag'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'rating', 'is_public')
        }),
        ('Contenu', {
            'fields': ('content_type', 'object_id', 'content_object_link')
        }),
        ('Détails', {
            'fields': ('review', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        return f"{obj.content_type.app_label}.{obj.content_type.model}"
    content_type_display.short_description = 'Type de contenu'
    
    def content_object_link(self, obj):
        """Lien vers l'objet de contenu"""
        if obj.content_object:
            if hasattr(obj.content_object, 'get_absolute_url'):
                return format_html(
                    '<a href="{}">{}</a>',
                    obj.content_object.get_absolute_url(),
                    str(obj.content_object)
                )
            else:
                return str(obj.content_object)
        return "Objet supprimé"
    content_object_link.short_description = 'Objet de contenu'


@admin.register(UserBookmark)
class UserBookmarkAdmin(admin.ModelAdmin):
    """Admin pour les marques-pages utilisateur"""
    
    list_display = [
        'id', 'user', 'folder', 'content_type_display', 'is_public',
        'created_at', 'updated_at'
    ]
    list_filter = [
        'folder', 'is_public', 'created_at', 'updated_at', 'content_type'
    ]
    search_fields = [
        'user__username', 'user__email', 'folder', 'notes', 'tags'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'folder', 'is_public')
        }),
        ('Contenu', {
            'fields': ('content_type', 'object_id', 'content_object_link')
        }),
        ('Organisation', {
            'fields': ('tags', 'notes', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        return f"{obj.content_type.app_label}.{obj.content_type.model}"
    content_type_display.short_description = 'Type de contenu'
    
    def content_object_link(self, obj):
        """Lien vers l'objet de contenu"""
        if obj.content_object:
            if hasattr(obj.content_object, 'get_absolute_url'):
                return format_html(
                    '<a href="{}">{}</a>',
                    obj.content_object.get_absolute_url(),
                    str(obj.content_object)
                )
            else:
                return str(obj.content_object)
        return "Objet supprimé"
    content_object_link.short_description = 'Objet de contenu'


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    """Admin pour les activités utilisateur"""
    
    list_display = [
        'id', 'user', 'activity_type', 'content_type_display',
        'created_at', 'ip_address'
    ]
    list_filter = [
        'activity_type', 'created_at', 'content_type'
    ]
    search_fields = [
        'user__username', 'user__email', 'activity_type', 'description'
    ]
    readonly_fields = ['id', 'created_at', 'ip_address', 'user_agent', 'session_key']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'activity_type')
        }),
        ('Contenu associé', {
            'fields': ('content_type', 'object_id', 'content_object_link')
        }),
        ('Détails', {
            'fields': ('description', 'metadata')
        }),
        ('Contexte', {
            'fields': ('ip_address', 'user_agent', 'session_key'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        if obj.content_type:
            return f"{obj.content_type.app_label}.{obj.content_type.model}"
        return "Aucun"
    content_type_display.short_description = 'Type de contenu'
    
    def content_object_link(self, obj):
        """Lien vers l'objet de contenu"""
        if obj.content_object:
            if hasattr(obj.content_object, 'get_absolute_url'):
                return format_html(
                    '<a href="{}">{}</a>',
                    obj.content_object.get_absolute_url(),
                    str(obj.content_object)
                )
            else:
                return str(obj.content_object)
        return "Aucun"
    content_object_link.short_description = 'Objet de contenu'
    
    def has_add_permission(self, request):
        """Désactiver l'ajout manuel d'activités"""
        return False


@admin.register(UserFollow)
class UserFollowAdmin(admin.ModelAdmin):
    """Admin pour les relations de suivi"""
    
    list_display = [
        'id', 'follower', 'followed', 'is_mutual', 'notifications_enabled',
        'created_at', 'updated_at'
    ]
    list_filter = [
        'is_mutual', 'notifications_enabled', 'created_at', 'updated_at'
    ]
    search_fields = [
        'follower__username', 'follower__email',
        'followed__username', 'followed__email'
    ]
    readonly_fields = ['id', 'is_mutual', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'follower', 'followed')
        }),
        ('Statut', {
            'fields': ('is_mutual', 'notifications_enabled')
        }),
        ('Métadonnées', {
            'fields': ('metadata',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """Désactiver l'ajout manuel de relations de suivi"""
        return False


@admin.register(UserTag)
class UserTagAdmin(admin.ModelAdmin):
    """Admin pour les tags personnalisés"""
    
    list_display = [
        'id', 'user', 'tag', 'color_display', 'content_type_display',
        'created_at'
    ]
    list_filter = [
        'tag', 'created_at', 'content_type'
    ]
    search_fields = [
        'user__username', 'user__email', 'tag'
    ]
    readonly_fields = ['id', 'created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'user', 'tag', 'color')
        }),
        ('Contenu', {
            'fields': ('content_type', 'object_id', 'content_object_link')
        }),
        ('Métadonnées', {
            'fields': ('metadata',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def color_display(self, obj):
        """Afficher la couleur avec un aperçu visuel"""
        if obj.color:
            return format_html(
                '<span style="background-color: {}; padding: 2px 8px; border-radius: 3px; color: white;">{}</span>',
                obj.color, obj.color
            )
        return "Aucune couleur"
    color_display.short_description = 'Couleur'
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        return f"{obj.content_type.app_label}.{obj.content_type.model}"
    content_type_display.short_description = 'Type de contenu'
    
    def content_object_link(self, obj):
        """Lien vers l'objet de contenu"""
        if obj.content_object:
            if hasattr(obj.content_object, 'get_absolute_url'):
                return format_html(
                    '<a href="{}">{}</a>',
                    obj.content_object.get_absolute_url(),
                    str(obj.content_object)
                )
            else:
                return str(obj.content_object)
        return "Objet supprimé"
    content_object_link.short_description = 'Objet de contenu'


@admin.register(InteractionAnalytics)
class InteractionAnalyticsAdmin(admin.ModelAdmin):
    """Admin pour les analytics d'interaction"""
    
    list_display = [
        'id', 'content_type_display', 'total_views', 'total_reads',
        'total_likes', 'average_rating', 'created_at', 'updated_at'
    ]
    list_filter = [
        'created_at', 'updated_at', 'content_type'
    ]
    search_fields = [
        'content_type__app_label', 'content_type__model'
    ]
    readonly_fields = [
        'id', 'total_views', 'total_reads', 'total_likes', 'total_dislikes',
        'total_favorites', 'total_bookmarks', 'total_shares', 'total_comments',
        'total_ratings', 'average_rating', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('id', 'content_type', 'object_id')
        }),
        ('Statistiques de vues', {
            'fields': ('total_views', 'total_reads')
        }),
        ('Statistiques d\'engagement', {
            'fields': ('total_likes', 'total_dislikes', 'total_favorites', 'total_bookmarks')
        }),
        ('Statistiques sociales', {
            'fields': ('total_shares', 'total_comments', 'total_ratings', 'average_rating')
        }),
        ('Métadonnées', {
            'fields': ('metadata',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def content_type_display(self, obj):
        """Afficher le type de contenu de manière lisible"""
        return f"{obj.content_type.app_label}.{obj.content_type.model}"
    content_type_display.short_description = 'Type de contenu'
    
    actions = ['update_analytics']
    
    def update_analytics(self, request, queryset):
        """Action pour mettre à jour les analytics sélectionnés"""
        updated_count = 0
        for analytics in queryset:
            analytics.update_stats()
            updated_count += 1
        
        self.message_user(
            request,
            f'{updated_count} analytics ont été mis à jour avec succès.'
        )
    update_analytics.short_description = "Mettre à jour les analytics sélectionnés"
    
    def has_add_permission(self, request):
        """Désactiver l'ajout manuel d'analytics"""
        return False


# Configuration de l'admin
admin.site.site_header = "Administration SuprSS - Interactions"
admin.site.site_title = "SuprSS Interactions"
admin.site.index_title = "Gestion des Interactions Utilisateur"
