from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Feed, FeedCategory, FeedSource, FeedCollection, FeedSubscription


@admin.register(FeedCategory)
class FeedCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'created_by', 'feeds_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'parent', 'created_at']
    search_fields = ['name', 'description', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    
    def feeds_count(self, obj):
        return obj.feeds.count()
    feeds_count.short_description = 'Nombre de flux'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'slug', 'description', 'color', 'icon')
        }),
        ('Hiérarchie', {
            'fields': ('parent',)
        }),
        ('Métadonnées', {
            'fields': ('created_by', 'is_active', 'created_at', 'updated_at')
        }),
    )


@admin.register(FeedSource)
class FeedSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'url', 'language', 'country', 'feeds_count', 'is_active', 'last_checked']
    list_filter = ['is_active', 'language', 'country', 'created_at']
    search_fields = ['name', 'url', 'description']
    readonly_fields = ['last_checked', 'created_at', 'updated_at']
    
    def feeds_count(self, obj):
        return obj.feeds.count()
    feeds_count.short_description = 'Nombre de flux'
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('name', 'url', 'description')
        }),
        ('Localisation', {
            'fields': ('language', 'country', 'timezone')
        }),
        ('Métadonnées', {
            'fields': ('is_active', 'last_checked', 'created_at', 'updated_at')
        }),
    )


class FeedCollectionInline(admin.TabularInline):
    model = FeedCollection
    extra = 0
    readonly_fields = ['added_at']
    fields = ['collection', 'is_active', 'added_by', 'added_at']


@admin.register(Feed)
class FeedAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'url', 'status', 'source', 'category', 'articles_count',
        'last_fetch', 'error_count', 'is_active', 'created_by'
    ]
    list_filter = [
        'status', 'is_active', 'category', 'source', 'language',
        'update_frequency', 'created_at', 'last_fetch'
    ]
    search_fields = ['title', 'url', 'description']
    readonly_fields = [
        'feed_type', 'last_modified', 'etag', 'articles_count',
        'last_fetch', 'next_fetch', 'error_count', 'last_error',
        'created_at', 'updated_at'
    ]
    inlines = [FeedCollectionInline]
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'url', 'description', 'source', 'category')
        }),
        ('Configuration', {
            'fields': ('status', 'update_frequency', 'max_articles', 'is_active')
        }),
        ('Métadonnées RSS', {
            'fields': ('feed_type', 'language', 'last_modified', 'etag'),
            'classes': ('collapse',)
        }),
        ('Statistiques', {
            'fields': ('articles_count', 'last_fetch', 'next_fetch', 'error_count', 'last_error'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['force_update', 'mark_as_active', 'mark_as_inactive', 'reset_errors']
    
    def force_update(self, request, queryset):
        """Forcer la mise à jour des flux sélectionnés"""
        from .tasks.feed_tasks import update_feed
        
        updated = 0
        for feed in queryset:
            update_feed.delay(str(feed.id))
            updated += 1
        
        self.message_user(request, f"{updated} flux(s) programmé(s) pour mise à jour.")
    force_update.short_description = "Forcer la mise à jour des flux sélectionnés"
    
    def mark_as_active(self, request, queryset):
        """Marquer les flux comme actifs"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} flux(s) marqué(s) comme actif(s).")
    mark_as_active.short_description = "Marquer comme actifs"
    
    def mark_as_inactive(self, request, queryset):
        """Marquer les flux comme inactifs"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} flux(s) marqué(s) comme inactif(s).")
    mark_as_inactive.short_description = "Marquer comme inactifs"
    
    def reset_errors(self, request, queryset):
        """Réinitialiser les erreurs des flux"""
        updated = queryset.update(error_count=0, last_error="", status='pending')
        self.message_user(request, f"{updated} flux(s) avec erreurs réinitialisé(s).")
    reset_errors.short_description = "Réinitialiser les erreurs"


@admin.register(FeedCollection)
class FeedCollectionAdmin(admin.ModelAdmin):
    list_display = ['feed', 'collection', 'is_active', 'added_by', 'added_at']
    list_filter = ['is_active', 'added_at']
    search_fields = ['feed__title', 'collection__name', 'added_by__username']
    readonly_fields = ['added_at']
    
    fieldsets = (
        ('Relation', {
            'fields': ('feed', 'collection')
        }),
        ('Configuration', {
            'fields': ('is_active', 'added_by', 'added_at')
        }),
    )


@admin.register(FeedSubscription)
class FeedSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'feed', 'is_active', 'notify_on_new_articles', 'subscribed_at', 'last_read']
    list_filter = ['is_active', 'notify_on_new_articles', 'auto_mark_read', 'subscribed_at']
    search_fields = ['user__username', 'feed__title']
    readonly_fields = ['subscribed_at']
    
    fieldsets = (
        ('Abonnement', {
            'fields': ('user', 'feed')
        }),
        ('Préférences', {
            'fields': ('is_active', 'notify_on_new_articles', 'auto_mark_read')
        }),
        ('Métadonnées', {
            'fields': ('subscribed_at', 'last_read')
        }),
    )
