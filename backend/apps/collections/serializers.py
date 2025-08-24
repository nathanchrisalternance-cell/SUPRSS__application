from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.utils import timezone
from .models import Collection, CollectionMember, CollectionInvitation

User = get_user_model()


class CollectionSerializer(serializers.ModelSerializer):
    """Serializer pour les collections"""
    
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    is_owner = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()
    user_permissions = serializers.SerializerMethodField()
    
    class Meta:
        model = Collection
        fields = [
            'id', 'name', 'slug', 'description', 'created_by', 'created_by_username',
            'created_by_email', 'visibility', 'is_active', 'allow_public_access',
            'require_approval', 'color', 'icon', 'cover_image', 'feeds_count',
            'articles_count', 'members_count', 'last_activity', 'created_at',
            'updated_at', 'is_owner', 'is_member', 'user_permissions'
        ]
        read_only_fields = [
            'id', 'created_by', 'feeds_count', 'articles_count', 'members_count',
            'last_activity', 'created_at', 'updated_at'
        ]
    
    def get_is_owner(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_owner(request.user)
        return False
    
    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_member(request.user)
        return False
    
    def get_user_permissions(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return {
                'can_access': obj.visibility == 'public' or obj.allow_public_access,
                'can_edit': False,
                'can_add_feeds': False,
                'can_manage_members': False,
            }
        
        user = request.user
        return {
            'can_access': obj.can_access(user),
            'can_edit': obj.can_edit(user),
            'can_add_feeds': obj.can_add_feeds(user),
            'can_manage_members': obj.can_manage_members(user),
        }
    
    def validate_slug(self, value):
        """Validation du slug"""
        # Vérifier l'unicité du slug
        if self.instance:
            # En mise à jour, exclure l'instance actuelle
            if Collection.objects.exclude(id=self.instance.id).filter(slug=value).exists():
                raise serializers.ValidationError("Ce slug est déjà utilisé.")
        else:
            # En création
            if Collection.objects.filter(slug=value).exists():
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


class CollectionListSerializer(serializers.ModelSerializer):
    """Serializer simplifié pour la liste des collections"""
    
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    is_owner = serializers.SerializerMethodField()
    is_member = serializers.SerializerMethodField()
    
    class Meta:
        model = Collection
        fields = [
            'id', 'name', 'slug', 'description', 'created_by_username',
            'visibility', 'color', 'icon', 'feeds_count', 'articles_count',
            'members_count', 'last_activity', 'created_at', 'is_owner', 'is_member'
        ]
    
    def get_is_owner(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_owner(request.user)
        return False
    
    def get_is_member(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.is_member(request.user)
        return False


class CollectionMemberSerializer(serializers.ModelSerializer):
    """Serializer pour les membres de collection"""
    
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    avatar = serializers.CharField(source='user.avatar', read_only=True)
    invited_by_username = serializers.CharField(source='invited_by.username', read_only=True)
    
    class Meta:
        model = CollectionMember
        fields = [
            'id', 'user', 'username', 'email', 'full_name', 'avatar',
            'status', 'role', 'can_read', 'can_add_feeds', 'can_edit_feeds',
            'can_delete_feeds', 'can_comment', 'can_edit_collection',
            'can_manage_members', 'invited_by', 'invited_by_username',
            'invitation_message', 'joined_at', 'left_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'invited_by', 'joined_at', 'left_at', 'created_at', 'updated_at'
        ]
    
    def update(self, instance, validated_data):
        # Mettre à jour les permissions selon le rôle si le rôle a changé
        if 'role' in validated_data and validated_data['role'] != instance.role:
            instance.role = validated_data['role']
            instance.set_permissions_by_role()
        
        return super().update(instance, validated_data)


class CollectionMemberCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer/inviter un membre"""
    
    user_email = serializers.EmailField(write_only=True, required=False)
    user_id = serializers.UUIDField(write_only=True, required=False)
    
    class Meta:
        model = CollectionMember
        fields = [
            'user_id', 'user_email', 'role', 'invitation_message'
        ]
    
    def validate(self, attrs):
        if not attrs.get('user_email') and not attrs.get('user_id'):
            raise serializers.ValidationError(
                "Vous devez fournir soit un email soit un ID utilisateur."
            )
        
        if attrs.get('user_email') and attrs.get('user_id'):
            raise serializers.ValidationError(
                "Vous ne pouvez pas fournir à la fois un email et un ID utilisateur."
            )
        
        return attrs
    
    def create(self, validated_data):
        collection = self.context['collection']
        invited_by = self.context['request'].user
        
        # Identifier l'utilisateur cible
        user = None
        email = validated_data.get('user_email')
        user_id = validated_data.get('user_id')
        
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                email = user.email
            except User.DoesNotExist:
                raise serializers.ValidationError("Utilisateur introuvable.")
        elif email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                pass  # L'utilisateur n'existe pas encore, on enverra une invitation par email
        
        # Vérifier si l'utilisateur n'est pas déjà membre
        if user and collection.is_member(user):
            raise serializers.ValidationError("Cet utilisateur est déjà membre de la collection.")
        
        # Créer l'invitation
        invitation = CollectionInvitation.objects.create(
            collection=collection,
            email=email,
            user=user,
            invited_by=invited_by,
            message=validated_data.get('invitation_message', ''),
            proposed_role=validated_data.get('role', 'member'),
            expires_at=timezone.now() + timezone.timedelta(days=7)
        )
        
        # Si l'utilisateur existe et que l'approbation n'est pas requise, créer directement le membre
        if user and not collection.require_approval:
            member = CollectionMember.objects.create(
                collection=collection,
                user=user,
                role=validated_data.get('role', 'member'),
                invited_by=invited_by,
                invitation_message=validated_data.get('invitation_message', ''),
                status='accepted',
                joined_at=timezone.now()
            )
            member.set_permissions_by_role()
            member.save()
            
            # Mettre à jour l'invitation
            invitation.accept(user)
            
            return member
        
        # Sinon, créer un membre en attente
        member = CollectionMember.objects.create(
            collection=collection,
            user=user,
            role=validated_data.get('role', 'member'),
            invited_by=invited_by,
            invitation_message=validated_data.get('invitation_message', ''),
            status='pending'
        )
        member.set_permissions_by_role()
        member.save()
        
        return member


class CollectionInvitationSerializer(serializers.ModelSerializer):
    """Serializer pour les invitations de collection"""
    
    collection_name = serializers.CharField(source='collection.name', read_only=True)
    collection_slug = serializers.CharField(source='collection.slug', read_only=True)
    invited_by_username = serializers.CharField(source='invited_by.username', read_only=True)
    invited_by_full_name = serializers.CharField(source='invited_by.get_full_name', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    is_expired = serializers.SerializerMethodField()
    is_valid = serializers.SerializerMethodField()
    
    class Meta:
        model = CollectionInvitation
        fields = [
            'id', 'collection', 'collection_name', 'collection_slug', 'email',
            'user', 'user_username', 'invited_by', 'invited_by_username',
            'invited_by_full_name', 'message', 'proposed_role', 'status',
            'token', 'expires_at', 'created_at', 'updated_at', 'responded_at',
            'is_expired', 'is_valid'
        ]
        read_only_fields = [
            'id', 'token', 'status', 'created_at', 'updated_at', 'responded_at'
        ]
    
    def get_is_expired(self, obj):
        return obj.is_expired()
    
    def get_is_valid(self, obj):
        return obj.is_valid()


class CollectionInvitationCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une invitation"""
    
    class Meta:
        model = CollectionInvitation
        fields = ['email', 'message', 'proposed_role']
    
    def create(self, validated_data):
        collection = self.context['collection']
        invited_by = self.context['request'].user
        
        # Vérifier si l'utilisateur existe
        user = None
        try:
            user = User.objects.get(email=validated_data['email'])
            if collection.is_member(user):
                raise serializers.ValidationError("Cet utilisateur est déjà membre de la collection.")
        except User.DoesNotExist:
            pass
        
        # Créer l'invitation
        invitation = CollectionInvitation.objects.create(
            collection=collection,
            email=validated_data['email'],
            user=user,
            invited_by=invited_by,
            message=validated_data.get('message', ''),
            proposed_role=validated_data.get('proposed_role', 'member'),
            expires_at=timezone.now() + timezone.timedelta(days=7)
        )
        
        return invitation


class CollectionInvitationResponseSerializer(serializers.Serializer):
    """Serializer pour répondre à une invitation"""
    
    action = serializers.ChoiceField(choices=['accept', 'reject'])
    
    def validate_action(self, value):
        invitation = self.context['invitation']
        if not invitation.is_valid():
            raise serializers.ValidationError("Cette invitation n'est plus valide.")
        return value


class CollectionStatsSerializer(serializers.ModelSerializer):
    """Serializer pour les statistiques de collection"""
    
    class Meta:
        model = Collection
        fields = [
            'id', 'name', 'feeds_count', 'articles_count', 'members_count',
            'last_activity', 'created_at'
        ]


class UserCollectionSummarySerializer(serializers.Serializer):
    """Serializer pour le résumé des collections d'un utilisateur"""
    
    owned_collections = serializers.IntegerField()
    member_collections = serializers.IntegerField()
    total_feeds = serializers.IntegerField()
    total_articles = serializers.IntegerField()
    recent_activity = serializers.DateTimeField()
