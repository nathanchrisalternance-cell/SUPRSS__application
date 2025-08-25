from rest_framework import serializers
from django.utils.text import slugify
from django.utils import timezone
from .models import Feed, FeedCategory, FeedSource, FeedCollection, FeedSubscription
from .services.feed_validator import FeedValidator
from .services.feed_parser import FeedParser


class FeedCategorySerializer(serializers.ModelSerializer):
    """Serializer pour les catégories de flux"""
    
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children_count = serializers.SerializerMethodField()
    feeds_count = serializers.SerializerMethodField()
    full_path = serializers.SerializerMethodField()
    
    class Meta:
        model = FeedCategory
        fields = [
            'id', 'name', 'slug', 'description', 'color', 'icon',
            'parent', 'parent_name', 'created_by', 'created_by_username',
            'is_active', 'created_at', 'updated_at', 'children_count',
            'feeds_count', 'full_path'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_children_count(self, obj):
        return obj.children.count()
    
    def get_feeds_count(self, obj):
        return obj.feeds.count()
    
    def get_full_path(self, obj):
        return obj.get_full_path()
    
    def validate_slug(self, value):
        """Validation du slug"""
        if self.instance:
            if FeedCategory.objects.exclude(id=self.instance.id).filter(slug=value).exists():
                raise serializers.ValidationError("Ce slug est déjà utilisé.")
        else:
            if FeedCategory.objects.filter(slug=value).exists():
                raise serializers.ValidationError("Ce slug est déjà utilisé.")
        return value
    
    def create(self, validated_data):
        # Générer automatiquement le slug si non fourni
        if not validated_data.get('slug'):
            validated_data['slug'] = slugify(validated_data['name'])
        
        # Assigner l'utilisateur connecté comme créateur
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        
        return super().create(validated_data)


class FeedSourceSerializer(serializers.ModelSerializer):
    """Serializer pour les sources de flux"""
    
    feeds_count = serializers.SerializerMethodField()
    last_feed_update = serializers.SerializerMethodField()
    
    class Meta:
        model = FeedSource
        fields = [
            'id', 'name', 'url', 'description', 'language', 'country',
            'timezone', 'last_checked', 'is_active', 'created_at',
            'updated_at', 'feeds_count', 'last_feed_update'
        ]
        read_only_fields = ['id', 'last_checked', 'created_at', 'updated_at']
    
    def get_feeds_count(self, obj):
        return obj.feeds.count()
    
    def get_last_feed_update(self, obj):
        last_feed = obj.feeds.order_by('-last_fetch').first()
        return last_feed.last_fetch if last_feed else None


class FeedSerializer(serializers.ModelSerializer):
    """Serializer pour les flux RSS"""
    
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    source_name = serializers.CharField(source='source.name', read_only=True)
    collections_count = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    user_subscription = serializers.SerializerMethodField()
    
    class Meta:
        model = Feed
        fields = [
            'id', 'title', 'url', 'description', 'source', 'source_name',
            'category', 'category_name', 'status', 'update_frequency',
            'max_articles', 'feed_type', 'language', 'last_modified',
            'etag', 'articles_count', 'last_fetch', 'next_fetch',
            'error_count', 'last_error', 'created_by', 'created_by_username',
            'is_active', 'created_at', 'updated_at', 'collections_count',
            'is_owner', 'user_subscription'
        ]
        read_only_fields = [
            'id', 'feed_type', 'last_modified', 'etag', 'articles_count',
            'last_fetch', 'next_fetch', 'error_count', 'last_error',
            'created_by', 'created_at', 'updated_at'
        ]
    
    def get_collections_count(self, obj):
        return obj.get_collections_count()
    
    def get_is_owner(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.created_by == request.user
        return False
    
    def get_user_subscription(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                subscription = obj.subscriptions.get(user=request.user)
                return {
                    'is_subscribed': True,
                    'is_active': subscription.is_active,
                    'notify_on_new_articles': subscription.notify_on_new_articles,
                    'subscribed_at': subscription.subscribed_at,
                    'last_read': subscription.last_read
                }
            except FeedSubscription.DoesNotExist:
                return {'is_subscribed': False}
        return None
    
    def validate_url(self, value):
        """Validation de l'URL du flux"""
        # Vérifier l'unicité de l'URL
        if self.instance:
            if Feed.objects.exclude(id=self.instance.id).filter(url=value).exists():
                raise serializers.ValidationError("Un flux avec cette URL existe déjà.")
        else:
            if Feed.objects.filter(url=value).exists():
                raise serializers.ValidationError("Un flux avec cette URL existe déjà.")
        
        # Valider l'URL
        validator = FeedValidator()
        try:
            validator.validate_url(value)
        except Exception as e:
            raise serializers.ValidationError(str(e))
        
        return value
    
    def create(self, validated_data):
        # Assigner l'utilisateur connecté comme créateur
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        
        return super().create(validated_data)


class FeedListSerializer(serializers.ModelSerializer):
    """Serializer simplifié pour la liste des flux"""
    
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    source_name = serializers.CharField(source='source.name', read_only=True)
    collections_count = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    
    class Meta:
        model = Feed
        fields = [
            'id', 'title', 'url', 'description', 'source_name',
            'category_name', 'status', 'articles_count', 'last_fetch',
            'error_count', 'created_by_username', 'is_active',
            'created_at', 'collections_count', 'is_owner'
        ]
    
    def get_collections_count(self, obj):
        return obj.get_collections_count()
    
    def get_is_owner(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.created_by == request.user
        return False


class FeedCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un flux avec validation"""
    
    class Meta:
        model = Feed
        fields = [
            'title', 'url', 'description', 'source', 'category',
            'update_frequency', 'max_articles'
        ]
    
    def validate_url(self, value):
        """Validation approfondie de l'URL"""
        # Validation de base
        validator = FeedValidator()
        validator.validate_url(value)
        
        # Vérifier que c'est un flux RSS valide
        try:
            feed_info = validator.validate_feed_url(value)
            if not feed_info:
                raise serializers.ValidationError("L'URL ne pointe pas vers un flux RSS valide.")
            
            # Mettre à jour les données avec les informations du flux
            self.context['feed_info'] = feed_info
            
        except Exception as e:
            raise serializers.ValidationError(f"Erreur lors de la validation du flux: {str(e)}")
        
        return value
    
    def create(self, validated_data):
        # Récupérer les informations du flux validé
        feed_info = self.context.get('feed_info', {})
        
        # Mettre à jour les données avec les informations du flux
        if feed_info.get('title') and not validated_data.get('title'):
            validated_data['title'] = feed_info['title']
        
        if feed_info.get('description') and not validated_data.get('description'):
            validated_data['description'] = feed_info['description']
        
        if feed_info.get('language') and not validated_data.get('language'):
            validated_data['language'] = feed_info['language']
        
        # Assigner l'utilisateur connecté
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        
        return super().create(validated_data)


class FeedCollectionSerializer(serializers.ModelSerializer):
    """Serializer pour la relation Feed-Collection"""
    
    feed_title = serializers.CharField(source='feed.title', read_only=True)
    collection_name = serializers.CharField(source='collection.name', read_only=True)
    added_by_username = serializers.CharField(source='added_by.username', read_only=True)
    
    class Meta:
        model = FeedCollection
        fields = [
            'id', 'feed', 'feed_title', 'collection', 'collection_name',
            'is_active', 'added_by', 'added_by_username', 'added_at'
        ]
        read_only_fields = ['id', 'added_by', 'added_at']


class FeedSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer pour les abonnements aux flux"""
    
    feed_title = serializers.CharField(source='feed.title', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = FeedSubscription
        fields = [
            'id', 'user', 'user_username', 'feed', 'feed_title',
            'is_active', 'notify_on_new_articles', 'auto_mark_read',
            'subscribed_at', 'last_read'
        ]
        read_only_fields = ['id', 'user', 'subscribed_at']


class FeedValidationSerializer(serializers.Serializer):
    """Serializer pour la validation d'URL de flux"""
    
    url = serializers.URLField()
    
    def validate_url(self, value):
        """Valider l'URL et retourner les informations du flux"""
        validator = FeedValidator()
        
        try:
            # Valider l'URL de base
            validator.validate_url(value)
            
            # Valider que c'est un flux RSS
            feed_info = validator.validate_feed_url(value)
            
            if not feed_info:
                raise serializers.ValidationError("L'URL ne pointe pas vers un flux RSS valide.")
            
            # Ajouter les informations du flux au contexte
            self.context['feed_info'] = feed_info
            
        except Exception as e:
            raise serializers.ValidationError(str(e))
        
        return value


class FeedDiscoverySerializer(serializers.Serializer):
    """Serializer pour la découverte de flux sur un site"""
    
    site_url = serializers.URLField()
    
    def validate_site_url(self, value):
        """Valider l'URL du site et découvrir les flux"""
        validator = FeedValidator()
        
        try:
            feed_urls = validator.discover_feed_url(value)
            
            if not feed_urls:
                raise serializers.ValidationError("Aucun flux RSS trouvé sur ce site.")
            
            # Ajouter les URLs trouvées au contexte
            self.context['discovered_feeds'] = feed_urls
            
        except Exception as e:
            raise serializers.ValidationError(str(e))
        
        return value


class FeedUpdateSerializer(serializers.Serializer):
    """Serializer pour forcer la mise à jour d'un flux"""
    
    force_update = serializers.BooleanField(default=False)
    
    def update_feed(self, feed):
        """Mettre à jour le flux"""
        from .tasks.feed_tasks import update_feed
        
        # Lancer la tâche de mise à jour
        task = update_feed.delay(str(feed.id))
        
        return {
            'task_id': task.id,
            'status': 'update_scheduled',
            'message': 'Mise à jour du flux programmée'
        }


class FeedStatsSerializer(serializers.Serializer):
    """Serializer pour les statistiques des flux"""
    
    total_feeds = serializers.IntegerField()
    active_feeds = serializers.IntegerField()
    error_feeds = serializers.IntegerField()
    total_articles = serializers.IntegerField()
    last_update = serializers.DateTimeField()
    category_stats = serializers.ListField()
    
    class Meta:
        fields = [
            'total_feeds', 'active_feeds', 'error_feeds',
            'total_articles', 'last_update', 'category_stats'
        ]
