from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from .models import (
    UserInteraction, UserRating, UserBookmark, UserActivity, 
    UserFollow, UserTag, InteractionAnalytics
)

User = get_user_model()


class InteractionUserSerializer(serializers.ModelSerializer):
    """Serializer minimal pour les informations utilisateur dans les interactions"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'avatar']
        ref_name = "InteractionUser"


class ContentTypeSerializer(serializers.ModelSerializer):
    """Serializer pour ContentType"""
    
    class Meta:
        model = ContentType
        fields = ['id', 'app_label', 'model']


class UserInteractionSerializer(serializers.ModelSerializer):
    """Serializer pour les interactions utilisateur"""
    
    user = InteractionUserSerializer(read_only=True)
    interaction_type_display = serializers.CharField(source='get_interaction_type_display', read_only=True)
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = UserInteraction
        fields = [
            'id', 'user', 'interaction_type', 'interaction_type_display',
            'value', 'metadata', 'ip_address', 'user_agent',
            'created_at', 'updated_at', 'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'user', 'ip_address', 'user_agent', 'created_at', 'updated_at']


class UserInteractionCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une interaction"""
    
    class Meta:
        model = UserInteraction
        fields = ['interaction_type', 'value', 'metadata', 'content_type', 'object_id']
    
    def validate(self, attrs):
        # Vérifier que l'utilisateur n'a pas déjà cette interaction
        user = self.context['request'].user
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        interaction_type = attrs.get('interaction_type')
        
        if UserInteraction.objects.filter(
            user=user,
            content_type=content_type,
            object_id=object_id,
            interaction_type=interaction_type
        ).exists():
            raise serializers.ValidationError(
                f"L'utilisateur a déjà une interaction de type '{interaction_type}' sur ce contenu."
            )
        
        return attrs
    
    def create(self, validated_data):
        # Ajouter automatiquement l'utilisateur et les informations de contexte
        request = self.context['request']
        validated_data['user'] = request.user
        validated_data['ip_address'] = self.get_client_ip(request)
        validated_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')
        
        return super().create(validated_data)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class UserRatingSerializer(serializers.ModelSerializer):
    """Serializer pour les évaluations utilisateur"""
    
    user = InteractionUserSerializer(read_only=True)
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = UserRating
        fields = [
            'id', 'user', 'rating', 'review', 'is_public',
            'metadata', 'created_at', 'updated_at',
            'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class UserRatingCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une évaluation"""
    
    class Meta:
        model = UserRating
        fields = ['rating', 'review', 'is_public', 'metadata', 'content_type', 'object_id']
    
    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("La note doit être comprise entre 1 et 5.")
        return value
    
    def validate(self, attrs):
        # Vérifier que l'utilisateur n'a pas déjà évalué ce contenu
        user = self.context['request'].user
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        
        if UserRating.objects.filter(
            user=user,
            content_type=content_type,
            object_id=object_id
        ).exists():
            raise serializers.ValidationError(
                "L'utilisateur a déjà évalué ce contenu."
            )
        
        return attrs
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class UserBookmarkSerializer(serializers.ModelSerializer):
    """Serializer pour les marques-pages utilisateur"""
    
    user = InteractionUserSerializer(read_only=True)
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = UserBookmark
        fields = [
            'id', 'user', 'folder', 'tags', 'notes', 'is_public',
            'metadata', 'created_at', 'updated_at',
            'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class UserBookmarkCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un marque-page"""
    
    class Meta:
        model = UserBookmark
        fields = ['folder', 'tags', 'notes', 'is_public', 'metadata', 'content_type', 'object_id']
    
    def validate(self, attrs):
        # Vérifier que l'utilisateur n'a pas déjà marqué ce contenu
        user = self.context['request'].user
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        
        if UserBookmark.objects.filter(
            user=user,
            content_type=content_type,
            object_id=object_id
        ).exists():
            raise serializers.ValidationError(
                "L'utilisateur a déjà marqué ce contenu."
            )
        
        return attrs
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class UserActivitySerializer(serializers.ModelSerializer):
    """Serializer pour les activités utilisateur"""
    
    user = InteractionUserSerializer(read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = UserActivity
        fields = [
            'id', 'user', 'activity_type', 'activity_type_display',
            'description', 'metadata', 'ip_address', 'user_agent',
            'session_key', 'created_at',
            'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'user', 'ip_address', 'user_agent', 'session_key', 'created_at']


class UserFollowSerializer(serializers.ModelSerializer):
    """Serializer pour les relations de suivi"""
    
    follower = InteractionUserSerializer(read_only=True)
    followed = InteractionUserSerializer(read_only=True)
    
    class Meta:
        model = UserFollow
        fields = [
            'id', 'follower', 'followed', 'is_mutual',
            'notifications_enabled', 'metadata',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'follower', 'is_mutual', 'created_at', 'updated_at']


class UserFollowCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une relation de suivi"""
    
    followed_username = serializers.CharField(write_only=True, help_text="Nom d'utilisateur à suivre")
    
    class Meta:
        model = UserFollow
        fields = ['followed_username', 'notifications_enabled', 'metadata']
    
    def validate_followed_username(self, value):
        try:
            followed_user = User.objects.get(username=value)
            if followed_user == self.context['request'].user:
                raise serializers.ValidationError("Vous ne pouvez pas vous suivre vous-même.")
        except User.DoesNotExist:
            raise serializers.ValidationError("Utilisateur non trouvé.")
        return value
    
    def validate(self, attrs):
        user = self.context['request'].user
        followed_username = attrs.get('followed_username')
        
        try:
            followed_user = User.objects.get(username=followed_username)
            
            # Vérifier si l'utilisateur suit déjà cette personne
            if UserFollow.objects.filter(follower=user, followed=followed_user).exists():
                raise serializers.ValidationError(
                    "Vous suivez déjà cet utilisateur."
                )
            
            attrs['followed'] = followed_user
            attrs['follower'] = user
            
        except User.DoesNotExist:
            raise serializers.ValidationError("Utilisateur non trouvé.")
        
        return attrs
    
    def create(self, validated_data):
        # Supprimer le champ followed_username qui n'est pas dans le modèle
        validated_data.pop('followed_username', None)
        return super().create(validated_data)


class UserTagSerializer(serializers.ModelSerializer):
    """Serializer pour les tags personnalisés"""
    
    user = InteractionUserSerializer(read_only=True)
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = UserTag
        fields = [
            'id', 'user', 'tag', 'color', 'metadata',
            'created_at', 'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'user', 'created_at']


class UserTagCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un tag personnalisé"""
    
    class Meta:
        model = UserTag
        fields = ['tag', 'color', 'metadata', 'content_type', 'object_id']
    
    def validate_color(self, value):
        if value and not value.startswith('#'):
            raise serializers.ValidationError("La couleur doit commencer par #.")
        return value
    
    def validate(self, attrs):
        user = self.context['request'].user
        content_type = attrs.get('content_type')
        object_id = attrs.get('object_id')
        tag = attrs.get('tag')
        
        # Vérifier que l'utilisateur n'a pas déjà ce tag sur ce contenu
        if UserTag.objects.filter(
            user=user,
            content_type=content_type,
            object_id=object_id,
            tag=tag
        ).exists():
            raise serializers.ValidationError(
                "Ce tag existe déjà pour ce contenu."
            )
        
        return attrs
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class InteractionAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer pour les analytics d'interaction"""
    
    content_type_info = ContentTypeSerializer(source='content_type', read_only=True)
    
    class Meta:
        model = InteractionAnalytics
        fields = [
            'id', 'total_views', 'total_reads', 'total_likes',
            'total_dislikes', 'total_favorites', 'total_bookmarks',
            'total_shares', 'total_comments', 'total_ratings',
            'average_rating', 'metadata', 'created_at', 'updated_at',
            'content_type_info', 'object_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserInteractionSummarySerializer(serializers.Serializer):
    """Serializer pour résumer les interactions d'un utilisateur"""
    
    user = InteractionUserSerializer()
    total_interactions = serializers.IntegerField()
    interactions_by_type = serializers.DictField()
    recent_activity = serializers.ListField()
    favorite_content = serializers.ListField()
    reading_stats = serializers.DictField()


class ContentInteractionSummarySerializer(serializers.Serializer):
    """Serializer pour résumer les interactions sur un contenu"""
    
    content_type = ContentTypeSerializer()
    object_id = serializers.UUIDField()
    total_interactions = serializers.IntegerField()
    interactions_by_type = serializers.DictField()
    user_interactions = serializers.DictField()
    analytics = InteractionAnalyticsSerializer()


class BulkInteractionSerializer(serializers.Serializer):
    """Serializer pour les interactions en lot"""
    
    interactions = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        max_length=100
    )
    
    def validate_interactions(self, value):
        for interaction in value:
            required_fields = ['interaction_type', 'content_type', 'object_id']
            for field in required_fields:
                if field not in interaction:
                    raise serializers.ValidationError(
                        f"Le champ '{field}' est requis pour toutes les interactions."
                    )
        return value


class InteractionFilterSerializer(serializers.Serializer):
    """Serializer pour filtrer les interactions"""
    
    user = serializers.UUIDField(required=False)
    interaction_type = serializers.CharField(required=False)
    content_type = serializers.UUIDField(required=False)
    object_id = serializers.UUIDField(required=False)
    date_from = serializers.DateTimeField(required=False)
    date_to = serializers.DateTimeField(required=False)
    value = serializers.BooleanField(required=False)
    
    def validate(self, attrs):
        if 'date_from' in attrs and 'date_to' in attrs:
            if attrs['date_from'] >= attrs['date_to']:
                raise serializers.ValidationError(
                    "La date de début doit être antérieure à la date de fin."
                )
        return attrs 