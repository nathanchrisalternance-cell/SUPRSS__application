from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import User, UserPreferences, OAuthProvider, EmailVerification, PasswordReset


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Administration des utilisateurs"""
    
    list_display = [
        'username', 'email', 'full_name', 'is_active', 'is_verified', 
        'is_staff', 'is_superuser', 'created_at', 'last_login'
    ]
    list_filter = [
        'is_active', 'is_verified', 'is_staff', 'is_superuser', 
        'created_at', 'last_login', 'groups'
    ]
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-created_at']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_login', 'last_activity']
    
    fieldsets = (
        (None, {
            'fields': ('username', 'email', 'password')
        }),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'bio', 'avatar', 'date_of_birth', 'phone')
        }),
        ('Statut et sécurité', {
            'fields': ('is_active', 'is_verified', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at', 'updated_at', 'last_login', 'last_activity'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )
    
    def full_name(self, obj):
        return obj.get_full_name()
    full_name.short_description = 'Nom complet'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('preferences')


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    """Administration des préférences utilisateur"""
    
    list_display = [
        'user', 'theme', 'font_size', 'language', 'timezone', 
        'email_notifications', 'push_notifications'
    ]
    list_filter = [
        'theme', 'font_size', 'language', 'email_notifications', 
        'push_notifications', 'digest_frequency'
    ]
    search_fields = ['user__username', 'user__email']
    ordering = ['user__username']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Préférences d\'affichage', {
            'fields': ('theme', 'font_size', 'language', 'timezone')
        }),
        ('Notifications', {
            'fields': ('email_notifications', 'push_notifications', 'digest_frequency')
        }),
        ('Préférences de lecture', {
            'fields': ('auto_mark_read', 'show_images', 'compact_view')
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(OAuthProvider)
class OAuthProviderAdmin(admin.ModelAdmin):
    """Administration des fournisseurs OAuth"""
    
    list_display = [
        'user', 'provider', 'provider_username', 'provider_email', 
        'is_expired', 'created_at'
    ]
    list_filter = ['provider', 'created_at']
    search_fields = [
        'user__username', 'user__email', 'provider_username', 'provider_email'
    ]
    ordering = ['-created_at']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Fournisseur', {
            'fields': ('provider', 'provider_user_id')
        }),
        ('Informations du profil', {
            'fields': ('provider_username', 'provider_email', 'provider_avatar')
        }),
        ('Tokens', {
            'fields': ('access_token', 'refresh_token', 'expires_at'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_expired(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expiré</span>')
        elif obj.needs_refresh():
            return format_html('<span style="color: orange;">À rafraîchir</span>')
        else:
            return format_html('<span style="color: green;">Valide</span>')
    is_expired.short_description = 'Statut du token'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    """Administration des vérifications d'email"""
    
    list_display = [
        'user', 'email', 'token_short', 'is_used', 'is_expired', 'created_at'
    ]
    list_filter = ['is_used', 'created_at']
    search_fields = ['user__username', 'user__email', 'email']
    ordering = ['-created_at']
    readonly_fields = ['id', 'token', 'created_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user', 'email')
        }),
        ('Vérification', {
            'fields': ('token', 'is_used', 'expires_at')
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def token_short(self, obj):
        return str(obj.token)[:8] + '...'
    token_short.short_description = 'Token'
    
    def is_expired(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expiré</span>')
        else:
            return format_html('<span style="color: green;">Valide</span>')
    is_expired.short_description = 'Statut'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(PasswordReset)
class PasswordResetAdmin(admin.ModelAdmin):
    """Administration des réinitialisations de mot de passe"""
    
    list_display = [
        'user', 'token_short', 'is_used', 'is_expired', 'created_at'
    ]
    list_filter = ['is_used', 'created_at']
    search_fields = ['user__username', 'user__email']
    ordering = ['-created_at']
    readonly_fields = ['id', 'token', 'created_at']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Réinitialisation', {
            'fields': ('token', 'is_used', 'expires_at')
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def token_short(self, obj):
        return str(obj.token)[:8] + '...'
    token_short.short_description = 'Token'
    
    def is_expired(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expiré</span>')
        else:
            return format_html('<span style="color: green;">Valide</span>')
    is_expired.short_description = 'Statut'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
