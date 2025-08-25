from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    Article, ArticleContent, ArticleInteraction, 
    ArticleComment, ArticleShare, ArticleCollection
)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'feed', 'author', 'status', 'published_date', 
        'view_count', 'share_count', 'comment_count', 'is_recent', 'is_popular'
    ]
    list_filter = [
        'status', 'language', 'feed', 'categories', 'published_date', 
        'created_at', 'is_encrypted'
    ]
    search_fields = ['title', 'description', 'content', 'author', 'guid', 'external_id']
    readonly_fields = [
        'id', 'guid', 'created_at', 'updated_at', 'word_count', 
        'reading_time', 'view_count', 'share_count', 'comment_count',
        'is_recent', 'is_popular'
    ]
    date_hierarchy = 'published_date'
    list_per_page = 50
    
    fieldsets = (
        ('Informations de base', {
            'fields': ('title', 'description', 'content', 'content_type', 'link')
        }),
        ('Médias', {
            'fields': ('image_url', 'audio_url', 'video_url'),
            'classes': ('collapse',)
        }),
        ('Auteur et source', {
            'fields': ('author', 'author_email', 'author_url', 'feed', 'categories'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('published_date', 'updated_date'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('status', 'language', 'tags', 'is_encrypted'),
            'classes': ('collapse',)
        }),
        ('Système', {
            'fields': ('id', 'guid', 'external_id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Statistiques', {
            'fields': ('word_count', 'reading_time', 'view_count', 'share_count', 'comment_count'),
            'classes': ('collapse',)
        }),
    )
    
    def is_recent(self, obj):
        """Affiche si l'article est récent"""
        if obj.is_recent:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_recent.boolean = True
    is_recent.short_description = 'Récent'
    
    def is_popular(self, obj):
        """Affiche si l'article est populaire"""
        if obj.is_popular:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: red;">✗</span>')
    is_popular.boolean = True
    is_popular.short_description = 'Populaire'
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('feed').prefetch_related('categories')
    
    actions = ['mark_as_published', 'mark_as_archived', 'reset_view_count']
    
    def mark_as_published(self, request, queryset):
        """Marquer les articles sélectionnés comme publiés"""
        updated = queryset.update(status='published')
        self.message_user(request, f'{updated} articles ont été marqués comme publiés.')
    mark_as_published.short_description = "Marquer comme publié"
    
    def mark_as_archived(self, request, queryset):
        """Marquer les articles sélectionnés comme archivés"""
        updated = queryset.update(status='archived')
        self.message_user(request, f'{updated} articles ont été marqués comme archivés.')
    mark_as_archived.short_description = "Marquer comme archivé"
    
    def reset_view_count(self, request, queryset):
        """Réinitialiser le compteur de vues"""
        updated = queryset.update(view_count=0)
        self.message_user(request, f'Le compteur de vues a été réinitialisé pour {updated} articles.')
    reset_view_count.short_description = "Réinitialiser le compteur de vues"


@admin.register(ArticleContent)
class ArticleContentAdmin(admin.ModelAdmin):
    list_display = ['article', 'content_type', 'language', 'is_primary', 'created_at']
    list_filter = ['content_type', 'language', 'is_primary', 'created_at']
    search_fields = ['article__title', 'content']
    readonly_fields = ['id', 'created_at']
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('article')


@admin.register(ArticleInteraction)
class ArticleInteractionAdmin(admin.ModelAdmin):
    list_display = ['user', 'article', 'interaction_type', 'value', 'created_at']
    list_filter = ['interaction_type', 'value', 'created_at']
    search_fields = ['user__username', 'article__title']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('user', 'article')


@admin.register(ArticleComment)
class ArticleCommentAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'article', 'parent_comment', 'is_public', 
        'is_moderated', 'reply_count', 'created_at'
    ]
    list_filter = ['is_public', 'is_moderated', 'created_at']
    search_fields = ['user__username', 'article__title', 'content']
    readonly_fields = ['id', 'created_at', 'updated_at', 'reply_count']
    
    fieldsets = (
        ('Commentaire', {
            'fields': ('user', 'article', 'content', 'parent_comment')
        }),
        ('Modération', {
            'fields': ('is_public', 'is_moderated')
        }),
        ('Système', {
            'fields': ('id', 'created_at', 'updated_at', 'reply_count'),
            'classes': ('collapse',)
        }),
    )
    
    def reply_count(self, obj):
        """Affiche le nombre de réponses"""
        return obj.replies.count()
    reply_count.short_description = 'Réponses'
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('user', 'article', 'parent_comment').prefetch_related('replies')
    
    actions = ['moderate_comments', 'make_public', 'make_private']
    
    def moderate_comments(self, request, queryset):
        """Marquer les commentaires sélectionnés comme modérés"""
        updated = queryset.update(is_moderated=True)
        self.message_user(request, f'{updated} commentaires ont été marqués comme modérés.')
    moderate_comments.short_description = "Marquer comme modérés"
    
    def make_public(self, request, queryset):
        """Rendre les commentaires sélectionnés publics"""
        updated = queryset.update(is_public=True)
        self.message_user(request, f'{updated} commentaires ont été rendus publics.')
    make_public.short_description = "Rendre publics"
    
    def make_private(self, request, queryset):
        """Rendre les commentaires sélectionnés privés"""
        updated = queryset.update(is_public=False)
        self.message_user(request, f'{updated} commentaires ont été rendus privés.')
    make_private.short_description = "Rendre privés"


@admin.register(ArticleShare)
class ArticleShareAdmin(admin.ModelAdmin):
    list_display = ['user', 'article', 'share_type', 'target', 'created_at']
    list_filter = ['share_type', 'created_at']
    search_fields = ['user__username', 'article__title', 'target']
    readonly_fields = ['id', 'created_at']
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('user', 'article')


@admin.register(ArticleCollection)
class ArticleCollectionAdmin(admin.ModelAdmin):
    list_display = [
        'article', 'collection', 'added_by', 'is_featured', 
        'added_at', 'article_title', 'collection_name'
    ]
    list_filter = ['is_featured', 'added_at']
    search_fields = ['article__title', 'collection__name', 'added_by__username']
    readonly_fields = ['id', 'added_at']
    
    def article_title(self, obj):
        """Affiche le titre de l'article"""
        return obj.article.title[:50] + "..." if len(obj.article.title) > 50 else obj.article.title
    article_title.short_description = 'Titre article'
    
    def collection_name(self, obj):
        """Affiche le nom de la collection"""
        return obj.collection.name
    collection_name.short_description = 'Collection'
    
    def get_queryset(self, request):
        """Optimiser les requêtes"""
        return super().get_queryset(request).select_related('article', 'collection', 'added_by')
    
    actions = ['toggle_featured']
    
    def toggle_featured(self, request, queryset):
        """Basculer le statut "mis en avant" des articles sélectionnés"""
        for obj in queryset:
            obj.is_featured = not obj.is_featured
            obj.save()
        self.message_user(request, f'Le statut "mis en avant" a été basculé pour {queryset.count()} articles.')
    toggle_featured.short_description = "Basculer le statut 'mis en avant'"
