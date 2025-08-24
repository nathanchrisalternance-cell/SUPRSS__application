from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserPreferences, OAuthProvider, EmailVerification, PasswordReset


class UserSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle User"""
    
    full_name = serializers.SerializerMethodField()
    preferences = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'bio', 'avatar', 'date_of_birth', 'phone', 'is_active', 'is_verified',
            'last_login', 'last_activity', 'created_at', 'updated_at', 'preferences'
        ]
        read_only_fields = [
            'id', 'is_verified', 'last_login', 'last_activity', 
            'created_at', 'updated_at'
        ]
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_preferences(self, obj):
        if hasattr(obj, 'preferences'):
            return UserPreferencesSerializer(obj.preferences).data
        return None


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'utilisateur"""
    
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 'password', 
            'password_confirm', 'bio', 'phone'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        
        # Validation du mot de passe
        try:
            validate_password(attrs['password'])
        except ValidationError as e:
            raise serializers.ValidationError({'password': e.messages})
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        
        # Créer les préférences par défaut
        UserPreferences.objects.create(user=user)
        
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour la mise à jour d'utilisateur"""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'bio', 'avatar', 'date_of_birth', 'phone'
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer pour le changement de mot de passe"""
    
    current_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Les nouveaux mots de passe ne correspondent pas.")
        
        # Validation du nouveau mot de passe
        try:
            validate_password(attrs['new_password'])
        except ValidationError as e:
            raise serializers.ValidationError({'new_password': e.messages})
        
        return attrs
    
    def validate_current_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Le mot de passe actuel est incorrect.")
        return value


class LoginSerializer(serializers.Serializer):
    """Serializer pour la connexion"""
    
    email = serializers.EmailField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(request=self.context.get('request'),
                              username=email, password=password)
            
            if not user:
                raise serializers.ValidationError(
                    "Impossible de se connecter avec les identifiants fournis."
                )
            
            if not user.is_active:
                raise serializers.ValidationError(
                    "Ce compte a été désactivé."
                )
            
            if user.is_locked():
                raise serializers.ValidationError(
                    "Ce compte est temporairement verrouillé suite à trop de tentatives de connexion échouées."
                )
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError(
                "Les champs email et mot de passe sont requis."
            )


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Serializer pour les préférences utilisateur"""
    
    class Meta:
        model = UserPreferences
        fields = [
            'theme', 'font_size', 'language', 'timezone', 'email_notifications',
            'push_notifications', 'digest_frequency', 'auto_mark_read',
            'show_images', 'compact_view', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class OAuthProviderSerializer(serializers.ModelSerializer):
    """Serializer pour les fournisseurs OAuth"""
    
    provider_display = serializers.CharField(source='get_provider_display', read_only=True)
    
    class Meta:
        model = OAuthProvider
        fields = [
            'id', 'provider', 'provider_display', 'provider_username',
            'provider_email', 'provider_avatar', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class OAuthLoginSerializer(serializers.Serializer):
    """Serializer pour la connexion OAuth"""
    
    provider = serializers.ChoiceField(choices=OAuthProvider.PROVIDER_CHOICES)
    access_token = serializers.CharField()
    provider_user_id = serializers.CharField()
    provider_username = serializers.CharField(required=False, allow_blank=True)
    provider_email = serializers.EmailField(required=False, allow_blank=True)
    provider_avatar = serializers.URLField(required=False, allow_blank=True)


class EmailVerificationSerializer(serializers.ModelSerializer):
    """Serializer pour la vérification d'email"""
    
    class Meta:
        model = EmailVerification
        fields = ['email', 'token', 'is_used', 'expires_at', 'created_at']
        read_only_fields = ['token', 'is_used', 'expires_at', 'created_at']


class RequestEmailVerificationSerializer(serializers.Serializer):
    """Serializer pour demander une vérification d'email"""
    
    email = serializers.EmailField()


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer pour demander une réinitialisation de mot de passe"""
    
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer pour confirmer une réinitialisation de mot de passe"""
    
    token = serializers.UUIDField()
    new_password = serializers.CharField(min_length=8)
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")
        
        # Validation du nouveau mot de passe
        try:
            validate_password(attrs['new_password'])
        except ValidationError as e:
            raise serializers.ValidationError({'new_password': e.messages})
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer pour le profil utilisateur complet"""
    
    preferences = UserPreferencesSerializer(read_only=True)
    oauth_providers = OAuthProviderSerializer(many=True, read_only=True)
    collections_count = serializers.SerializerMethodField()
    feeds_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'bio', 'avatar',
            'date_of_birth', 'phone', 'is_active', 'is_verified', 'last_login',
            'last_activity', 'created_at', 'updated_at', 'preferences',
            'oauth_providers', 'collections_count', 'feeds_count'
        ]
        read_only_fields = [
            'id', 'is_verified', 'last_login', 'last_activity', 
            'created_at', 'updated_at'
        ]
    
    def get_collections_count(self, obj):
        # À implémenter quand l'app collections sera créée
        return 0
    
    def get_feeds_count(self, obj):
        # À implémenter quand l'app feeds sera créée
        return 0 