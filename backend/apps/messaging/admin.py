from django.contrib import admin
from .models import Conversation, Message, ConversationMember


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'created_by', 'participants_count', 'last_message_at', 'created_at']
    list_filter = ['created_at', 'last_message_at']
    search_fields = ['name', 'created_by__username', 'participants__username']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_message_at']
    
    def participants_count(self, obj):
        return obj.participants.count()
    participants_count.short_description = "Nombre de participants"


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender', 'conversation', 'content_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at', 'sender']
    search_fields = ['content', 'sender__username', 'conversation__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = "Aperçu du contenu"


@admin.register(ConversationMember)
class ConversationMemberAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'conversation', 'is_active', 'joined_at', 'last_read_at']
    list_filter = ['is_active', 'joined_at', 'last_read_at']
    search_fields = ['user__username', 'conversation__name']
    readonly_fields = ['id', 'joined_at']
