from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.feeds.models import Feed, FeedCategory
from apps.collections.models import Collection
from .models import (
    Article, ArticleContent, ArticleInteraction, 
    ArticleComment, ArticleShare, ArticleCollection
)

User = get_user_model()


class UserMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les informations utilisateur"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        ref_name = "ArticleUserMinimal"


class FeedMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les informations de flux"""
    
    class Meta:
        model = Feed
        fields = ['id', 'title', 'url', 'description']


class CategoryMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les catégories"""
    
    class Meta:
        model = FeedCategory
        fields = ['id', 'name', 'description']
        ref_name = "ArticleCategoryMinimal"


class CollectionMinimalSerializer(serializers.ModelSerializer):
    """Sérialiseur minimal pour les collections"""
    
    class Meta:
        model = Collection
        fields = ['id', 'name', 'description', 'visibility']


class ArticleContentSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les versions de contenu d'articles"""
    
    class Meta:
        model = ArticleContent
        fields = [
            'id', 'content_type', 'content', 'language', 
            'is_primary', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ArticleInteractionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les interactions utilisateur avec les articles"""
    
    user = UserMinimalSerializer(read_only=True)
    interaction_type_display = serializers.CharField(source='get_interaction_type_display', read_only=True)
    
    class Meta:
        model = ArticleInteraction
        fields = [
            'id', 'user', 'interaction_type', 'interaction_type_display',
            'value', 'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class ArticleCommentSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les commentaires sur les articles"""
    
    user = UserMinimalSerializer(read_only=True)
    reply_count = serializers.IntegerField(read_only=True)
    replies = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    liked_by_user = serializers.SerializerMethodField()
    
    class Meta:
        model = ArticleComment
        fields = [
            'id', 'user', 'content', 'is_public', 'is_moderated',
            'parent_comment', 'reply_count', 'replies',
            'like_count', 'liked_by_user', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def get_replies(self, obj):
        """Récupère les réponses au commentaire"""
        if obj.replies.exists():
            return ArticleCommentSerializer(obj.replies.all(), many=True).data
        return []

    def get_like_count(self, obj):
        from django.contrib.contenttypes.models import ContentType
        from apps.interactions.models import UserInteraction
        ct = ContentType.objects.get_for_model(obj)
        return UserInteraction.objects.filter(
            content_type=ct,
            object_id=obj.id,
            interaction_type='like',
            value=True
        ).count()

    def get_liked_by_user(self, obj):
        request = self.context.get('request')
        if not request or not getattr(request, 'user', None) or not request.user.is_authenticated:
            return False
        from django.contrib.contenttypes.models import ContentType
        from apps.interactions.models import UserInteraction
        ct = ContentType.objects.get_for_model(obj)
        return UserInteraction.objects.filter(
            content_type=ct,
            object_id=obj.id,
            interaction_type='like',
            user=request.user,
            value=True
        ).exists()


class ArticleCommentCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur de création pour les commentaires (inclut l'article)."""
    
    class Meta:
        model = ArticleComment
        fields = [
            'article', 'content', 'is_public', 'parent_comment'
        ]


class ArticleShareSerializer(serializers.ModelSerializer):
    """Sérialiseur pour le partage d'articles"""
    
    user = UserMinimalSerializer(read_only=True)
    share_type_display = serializers.CharField(source='get_share_type_display', read_only=True)
    
    class Meta:
        model = ArticleShare
        fields = [
            'id', 'user', 'share_type', 'share_type_display',
            'target', 'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class ArticleCollectionSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'association article-collection"""
    
    collection = CollectionMinimalSerializer(read_only=True)
    added_by = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = ArticleCollection
        fields = [
            'id', 'collection', 'added_by', 'added_at',
            'is_featured', 'notes'
        ]
        read_only_fields = ['id', 'added_by', 'added_at']


class ArticleListSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la liste des articles (version allégée)"""
    
    feed = FeedMinimalSerializer(read_only=True)
    categories = CategoryMinimalSerializer(many=True, read_only=True)
    author_display = serializers.SerializerMethodField()
    reading_time_display = serializers.SerializerMethodField()
    is_recent = serializers.BooleanField(read_only=True)
    is_popular = serializers.BooleanField(read_only=True)
    is_read = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'description', 'link', 'image_url',
            'author', 'author_display', 'published_date', 'created_at',
            'feed', 'categories', 'status', 'language', 'tags',
            'word_count', 'reading_time', 'reading_time_display',
            'view_count', 'share_count', 'comment_count',
            'is_recent', 'is_popular', 'is_read'
        ]
        read_only_fields = [
            'id', 'created_at', 'word_count', 'reading_time',
            'view_count', 'share_count', 'comment_count',
            'is_recent', 'is_popular', 'is_read'
        ]
    
    def get_author_display(self, obj):
        """Retourne le nom d'auteur formaté"""
        if obj.author:
            return obj.author
        elif obj.author_email:
            return obj.author_email.split('@')[0]
        return "Auteur inconnu"
    
    def get_reading_time_display(self, obj):
        """Retourne le temps de lecture formaté"""
        if obj.reading_time == 1:
            return "1 minute"
        elif obj.reading_time < 60:
            return f"{obj.reading_time} minutes"
        else:
            hours = obj.reading_time // 60
            minutes = obj.reading_time % 60
            if minutes == 0:
                return f"{hours}h"
            return f"{hours}h{minutes}"

    def get_is_read(self, obj):
        request = self.context.get('request')
        if not request or not getattr(request, 'user', None) or not request.user.is_authenticated:
            return False
        return obj.user_interactions.filter(user=request.user, interaction_type='read', value=True).exists()


class ArticleDetailSerializer(serializers.ModelSerializer):
    """Sérialiseur détaillé pour un article"""
    
    feed = FeedMinimalSerializer(read_only=True)
    categories = CategoryMinimalSerializer(many=True, read_only=True)
    content_versions = ArticleContentSerializer(many=True, read_only=True)
    user_interactions = serializers.SerializerMethodField()
    comments = ArticleCommentSerializer(many=True, read_only=True)
    shares = ArticleShareSerializer(many=True, read_only=True)
    collection_memberships = ArticleCollectionSerializer(many=True, read_only=True)
    author_display = serializers.SerializerMethodField()
    reading_time_display = serializers.SerializerMethodField()
    is_recent = serializers.BooleanField(read_only=True)
    is_popular = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Article
        fields = [
            'id', 'guid', 'external_id', 'title', 'description', 'content',
            'content_type', 'link', 'image_url', 'audio_url', 'video_url',
            'author', 'author_email', 'author_url', 'author_display',
            'published_date', 'updated_date', 'created_at', 'updated_at',
            'feed', 'categories', 'status', 'language', 'tags',
            'word_count', 'reading_time', 'reading_time_display',
            'is_encrypted', 'view_count', 'share_count', 'comment_count',
            'is_recent', 'is_popular', 'content_versions', 'user_interactions',
            'comments', 'shares', 'collection_memberships'
        ]
        read_only_fields = [
            'id', 'guid', 'created_at', 'updated_at', 'word_count',
            'reading_time', 'view_count', 'share_count', 'comment_count',
            'is_recent', 'is_popular'
        ]
    
    def get_author_display(self, obj):
        """Retourne le nom d'auteur formaté"""
        if obj.author:
            return obj.author
        elif obj.author_email:
            return obj.author_email.split('@')[0]
        return "Auteur inconnu"
    
    def get_reading_time_display(self, obj):
        """Retourne le temps de lecture formaté"""
        if obj.reading_time == 1:
            return "1 minute"
        elif obj.reading_time < 60:
            return f"{obj.reading_time} minutes"
        else:
            hours = obj.reading_time // 60
            minutes = obj.reading_time % 60
            if minutes == 0:
                return f"{hours}h"
            return f"{hours}h{minutes}"
    
    def get_user_interactions(self, obj):
        """Retourne les interactions de l'utilisateur actuel"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            interactions = obj.user_interactions.filter(user=request.user)
            return ArticleInteractionSerializer(interactions, many=True).data
        return []


class ArticleCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création d'articles"""
    
    class Meta:
        model = Article
        fields = [
            'guid', 'title', 'description', 'content', 'content_type',
            'link', 'image_url', 'audio_url', 'video_url',
            'author', 'author_email', 'author_url',
            'published_date', 'updated_date', 'feed', 'categories',
            'status', 'language', 'tags'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que l'URL est unique
        if Article.objects.filter(link=data.get('link')).exists():
            raise serializers.ValidationError("Un article avec cette URL existe déjà.")
        
        # Vérifier que le GUID est unique
        if data.get('guid') and Article.objects.filter(guid=data.get('guid')).exists():
            raise serializers.ValidationError("Un article avec ce GUID existe déjà.")
        
        return data

    def create(self, validated_data):
        # Assurer un GUID présent
        if not validated_data.get('guid'):
            import uuid
            validated_data['guid'] = f"manual-{uuid.uuid4().hex}"
        return super().create(validated_data)


class ArticleUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour d'articles"""
    
    class Meta:
        model = Article
        fields = [
            'title', 'description', 'content', 'content_type',
            'image_url', 'audio_url', 'video_url',
            'author', 'author_email', 'author_url',
            'updated_date', 'categories', 'status', 'language', 'tags'
        ]
    
    def validate(self, data):
        """Validation personnalisée"""
        # Vérifier que le GUID reste unique
        if data.get('guid') and Article.objects.filter(guid=data.get('guid')).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("Un article avec ce GUID existe déjà.")
        
        return data


class ArticleInteractionCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création d'interactions"""
    
    class Meta:
        model = ArticleInteraction
        fields = ['interaction_type', 'value', 'metadata']
    
    def validate(self, data):
        """Validation personnalisée"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("L'utilisateur doit être authentifié.")
        
        return data


class ArticleCommentCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de commentaires"""
    
    class Meta:
        model = ArticleComment
        fields = ['content', 'parent_comment', 'is_public']
    
    def validate(self, data):
        """Validation personnalisée"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("L'utilisateur doit être authentifié.")
        
        # Vérifier que le commentaire parent existe
        if data.get('parent_comment'):
            try:
                ArticleComment.objects.get(pk=data['parent_comment'].pk)
            except ArticleComment.DoesNotExist:
                raise serializers.ValidationError("Le commentaire parent n'existe pas.")
        
        return data


class ArticleShareCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la création de partages"""
    
    class Meta:
        model = ArticleShare
        fields = ['share_type', 'target', 'metadata']
    
    def validate(self, data):
        """Validation personnalisée"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("L'utilisateur doit être authentifié.")
        
        return data


class ArticleCollectionCreateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'ajout d'articles à des collections"""
    
    class Meta:
        model = ArticleCollection
        fields = ['collection', 'is_featured', 'notes']
    
    def validate(self, data):
        """Validation personnalisée"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("L'utilisateur doit être authentifié.")
        
        # Vérifier que l'utilisateur peut ajouter des articles à cette collection
        collection = data.get('collection')
        if collection:
            member = collection.members.filter(user=request.user).first()
            if not member or not member.can_add_feeds:
                raise serializers.ValidationError("Vous n'avez pas la permission d'ajouter des articles à cette collection.")
        
        return data


class ArticleSearchSerializer(serializers.Serializer):
    """Sérialiseur pour la recherche d'articles"""
    
    query = serializers.CharField(max_length=500, required=False, help_text="Recherche plein texte")
    feed = serializers.UUIDField(required=False, help_text="ID du flux RSS")
    category = serializers.UUIDField(required=False, help_text="ID de la catégorie")
    status = serializers.ChoiceField(choices=Article.STATUS_CHOICES, required=False)
    language = serializers.CharField(max_length=10, required=False)
    author = serializers.CharField(max_length=255, required=False)
    date_from = serializers.DateTimeField(required=False, help_text="Date de publication depuis")
    date_to = serializers.DateTimeField(required=False, help_text="Date de publication jusqu'à")
    is_favorite = serializers.BooleanField(required=False, help_text="Articles favoris uniquement")
    is_read = serializers.BooleanField(required=False, help_text="Articles lus uniquement")
    collection = serializers.UUIDField(required=False, help_text="ID de la collection")
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    ordering = serializers.ChoiceField(
        choices=[
            ('published_date', 'Date de publication'),
            ('created_at', 'Date de création'),
            ('title', 'Titre'),
            ('view_count', 'Nombre de vues'),
            ('share_count', 'Nombre de partages'),
            ('comment_count', 'Nombre de commentaires'),
        ],
        default='published_date',
        required=False
    )
    page = serializers.IntegerField(min_value=1, default=1, required=False)
    page_size = serializers.IntegerField(min_value=1, max_value=100, default=50, required=False)


class ArticleStatsSerializer(serializers.Serializer):
    """Sérialiseur pour les statistiques d'articles"""
    
    total_articles = serializers.IntegerField()
    total_words = serializers.IntegerField()
    total_reading_time = serializers.IntegerField()
    average_reading_time = serializers.FloatField()
    articles_by_status = serializers.DictField()
    articles_by_language = serializers.DictField()
    articles_by_feed = serializers.DictField()
    articles_by_category = serializers.DictField()
    recent_articles_count = serializers.IntegerField()
    popular_articles_count = serializers.IntegerField()
    top_feeds = serializers.ListField()
    top_categories = serializers.ListField()
    reading_trends = serializers.ListField()


class ArticleExportSerializer(serializers.Serializer):
    """Sérialiseur pour l'export d'articles"""
    
    format = serializers.ChoiceField(choices=['json', 'csv', 'opml'], default='json')
    include_content = serializers.BooleanField(default=True)
    include_metadata = serializers.BooleanField(default=True)
    include_interactions = serializers.BooleanField(default=False)
    include_comments = serializers.BooleanField(default=False)
    date_from = serializers.DateTimeField(required=False)
    date_to = serializers.DateTimeField(required=False)
    feeds = serializers.ListField(child=serializers.UUIDField(), required=False)
    categories = serializers.ListField(child=serializers.UUIDField(), required=False)
    status = serializers.ChoiceField(choices=Article.STATUS_CHOICES, required=False) 