from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count
from django.db import models

from .models import Collection, CollectionMember, CollectionInvitation


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    """Administration des collections"""
    
    list_display = [
        'name', 'slug', 'created_by', 'visibility', 'is_active',
        'members_count', 'feeds_count', 'articles_count', 'created_at'
    ]
    list_filter = [
        'visibility', 'is_active', 'allow_public_access', 'require_approval',
        'created_at', 'updated_at'
    ]
    search_fields = ['name', 'slug', 'description', 'created_by__username', 'created_by__email']
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'slug', 'feeds_count', 'articles_count', 'members_count',
        'last_activity', 'created_at', 'updated_at'
    ]
    prepopulated_fields = {'slug': ('name',)}
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'slug', 'description', 'created_by')
        }),
        ('Configuration', {
            'fields': ('visibility', 'is_active', 'allow_public_access', 'require_approval')
        }),
        ('Apparence', {
            'fields': ('color', 'icon', 'cover_image')
        }),
        ('Statistiques', {
            'fields': ('feeds_count', 'articles_count', 'members_count', 'last_activity'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('created_by').annotate(
            actual_members_count=Count('members', filter=models.Q(members__status='accepted'))
        )
    
    def members_count_display(self, obj):
        return obj.actual_members_count
    members_count_display.short_description = 'Membres actifs'
    
    def view_collection(self, obj):
        url = reverse('admin:collections_collectionmember_changelist')
        return format_html('<a href="{}?collection__id__exact={}">Voir les membres</a>', url, obj.id)
    view_collection.short_description = 'Actions'


class CollectionMemberInline(admin.TabularInline):
    """Inline pour afficher les membres dans l'admin des collections"""
    model = CollectionMember
    extra = 0
    readonly_fields = ['joined_at', 'left_at', 'created_at']
    fields = [
        'user', 'status', 'role', 'can_read', 'can_add_feeds', 
        'can_edit_feeds', 'can_delete_feeds', 'can_comment',
        'can_edit_collection', 'can_manage_members', 'joined_at'
    ]


@admin.register(CollectionMember)
class CollectionMemberAdmin(admin.ModelAdmin):
    """Administration des membres de collection"""
    
    list_display = [
        'user', 'collection', 'status', 'role', 'can_add_feeds',
        'can_manage_members', 'joined_at', 'created_at'
    ]
    list_filter = [
        'status', 'role', 'can_read', 'can_add_feeds', 'can_edit_feeds',
        'can_delete_feeds', 'can_comment', 'can_edit_collection',
        'can_manage_members', 'created_at'
    ]
    search_fields = [
        'user__username', 'user__email', 'collection__name',
        'invited_by__username', 'invitation_message'
    ]
    ordering = ['-created_at']
    readonly_fields = ['id', 'joined_at', 'left_at', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Membre', {
            'fields': ('user', 'collection', 'status', 'role')
        }),
        ('Permissions', {
            'fields': (
                'can_read', 'can_add_feeds', 'can_edit_feeds', 'can_delete_feeds',
                'can_comment', 'can_edit_collection', 'can_manage_members'
            )
        }),
        ('Invitation', {
            'fields': ('invited_by', 'invitation_message'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('joined_at', 'left_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'collection', 'invited_by')
    
    def collection_owner(self, obj):
        return obj.collection.created_by.username
    collection_owner.short_description = 'Propriétaire de la collection'
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    actions = ['accept_members', 'reject_members', 'promote_to_admin', 'demote_to_member']
    
    def accept_members(self, request, queryset):
        updated = 0
        for member in queryset.filter(status='pending'):
            member.accept()
            updated += 1
        self.message_user(request, f'{updated} membres acceptés.')
    accept_members.short_description = 'Accepter les membres sélectionnés'
    
    def reject_members(self, request, queryset):
        updated = 0
        for member in queryset.filter(status='pending'):
            member.reject()
            updated += 1
        self.message_user(request, f'{updated} membres rejetés.')
    reject_members.short_description = 'Rejeter les membres sélectionnés'
    
    def promote_to_admin(self, request, queryset):
        updated = queryset.update(role='admin')
        for member in queryset:
            member.set_permissions_by_role()
            member.save()
        self.message_user(request, f'{updated} membres promus administrateurs.')
    promote_to_admin.short_description = 'Promouvoir en administrateur'
    
    def demote_to_member(self, request, queryset):
        updated = queryset.update(role='member')
        for member in queryset:
            member.set_permissions_by_role()
            member.save()
        self.message_user(request, f'{updated} membres rétrogradés.')
    demote_to_member.short_description = 'Rétrograder en membre'


@admin.register(CollectionInvitation)
class CollectionInvitationAdmin(admin.ModelAdmin):
    """Administration des invitations de collection"""
    
    list_display = [
        'email', 'collection', 'invited_by', 'proposed_role',
        'status', 'is_expired', 'created_at', 'expires_at'
    ]
    list_filter = [
        'status', 'proposed_role', 'created_at', 'expires_at'
    ]
    search_fields = [
        'email', 'collection__name', 'invited_by__username',
        'invited_by__email', 'message'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'token', 'is_expired', 'is_valid', 'created_at', 
        'updated_at', 'responded_at'
    ]
    
    fieldsets = (
        ('Invitation', {
            'fields': ('collection', 'email', 'user', 'invited_by')
        }),
        ('Détails', {
            'fields': ('message', 'proposed_role')
        }),
        ('Statut', {
            'fields': ('status', 'token', 'expires_at', 'is_expired', 'is_valid')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'responded_at'),
            'classes': ('collapse',)
        }),
        ('Métadonnées', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('collection', 'invited_by', 'user')
    
    def is_expired(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expiré</span>')
        else:
            return format_html('<span style="color: green;">Valide</span>')
    is_expired.short_description = 'Statut d\'expiration'
    
    def is_valid(self, obj):
        if obj.is_valid():
            return format_html('<span style="color: green;">✓ Valide</span>')
        else:
            return format_html('<span style="color: red;">✗ Invalide</span>')
    is_valid.short_description = 'Validité'
    
    def token_short(self, obj):
        return str(obj.token)[:8] + '...'
    token_short.short_description = 'Token'
    
    def collection_owner(self, obj):
        return obj.collection.created_by.username
    collection_owner.short_description = 'Propriétaire'
    
    actions = ['mark_as_expired', 'cancel_invitations', 'resend_invitations']
    
    def mark_as_expired(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='expired')
        self.message_user(request, f'{updated} invitations marquées comme expirées.')
    mark_as_expired.short_description = 'Marquer comme expirées'
    
    def cancel_invitations(self, request, queryset):
        updated = 0
        for invitation in queryset.filter(status='pending'):
            invitation.cancel()
            updated += 1
        self.message_user(request, f'{updated} invitations annulées.')
    cancel_invitations.short_description = 'Annuler les invitations'
    
    def resend_invitations(self, request, queryset):
        # TODO: Implémenter la logique de renvoi d'email
        count = queryset.filter(status='pending').count()
        self.message_user(request, f'{count} invitations à renvoyer (fonctionnalité à implémenter).')
    resend_invitations.short_description = 'Renvoyer les invitations'


# Ajouter les inlines à CollectionAdmin
CollectionAdmin.inlines = [CollectionMemberInline]
