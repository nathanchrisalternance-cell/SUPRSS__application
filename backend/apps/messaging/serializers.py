from rest_framework import serializers
from .models import Conversation, Message, ConversationMember


class UserMinimalSerializer(serializers.ModelSerializer):
    """Serializer minimal pour les utilisateurs"""
    
    class Meta:
        model = Conversation.participants.field.related_model
        fields = ['id', 'username', 'first_name', 'last_name', 'avatar']
        ref_name = "MessagingUserMinimal"


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer pour les conversations"""
    
    participants = UserMinimalSerializer(many=True, read_only=True)
    created_by = UserMinimalSerializer(read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'name', 'participants', 'created_by', 
            'created_at', 'updated_at', 'last_message_at',
            'last_message', 'unread_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_message_at']
    
    def get_last_message(self, obj):
        """Récupère le dernier message de la conversation"""
        last_message = obj.messages.order_by('-created_at').first()
        if last_message:
            return {
                'id': str(last_message.id),
                'content': last_message.content[:100] + '...' if len(last_message.content) > 100 else last_message.content,
                'sender': last_message.sender.username,
                'created_at': last_message.created_at
            }
        return None
    
    def get_unread_count(self, obj):
        """Compte les messages non lus pour l'utilisateur actuel"""
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.messages.filter(is_read=False).exclude(sender=user).count()
        return 0


class ConversationCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer une conversation"""
    
    participant_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        help_text="Liste des IDs des participants"
    )
    
    class Meta:
        model = Conversation
        fields = ['name', 'participant_ids']
    
    def create(self, validated_data):
        participant_ids = validated_data.pop('participant_ids')
        user = self.context['request'].user
        
        # Créer la conversation
        conversation = Conversation.objects.create(
            created_by=user,
            **validated_data
        )
        
        # Ajouter les participants
        conversation.participants.add(user)  # Ajouter le créateur
        conversation.participants.add(*participant_ids)
        
        return conversation


class MessageSerializer(serializers.ModelSerializer):
    """Serializer pour les messages"""
    
    sender = UserMinimalSerializer(read_only=True)
    conversation = serializers.PrimaryKeyRelatedField(
        queryset=Conversation.objects.all(),
        write_only=True
    )
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'sender', 'content', 
            'is_read', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'sender', 'is_read', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Créer un message avec l'expéditeur actuel"""
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)


class MessageCreateSerializer(serializers.ModelSerializer):
    """Serializer pour créer un message"""
    
    class Meta:
        model = Message
        fields = ['conversation', 'content']
    
    def create(self, validated_data):
        """Créer un message avec l'expéditeur actuel"""
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)


class ConversationMemberSerializer(serializers.ModelSerializer):
    """Serializer pour les membres de conversation"""
    
    user = UserMinimalSerializer(read_only=True)
    
    class Meta:
        model = ConversationMember
        fields = [
            'id', 'user', 'is_active', 'joined_at', 'last_read_at'
        ]
        read_only_fields = ['id', 'joined_at']


class ConversationSummarySerializer(serializers.ModelSerializer):
    """Serializer résumé pour les conversations"""
    
    participants = UserMinimalSerializer(many=True, read_only=True)
    participants_count = serializers.SerializerMethodField()
    last_message_preview = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'name', 'participants', 'participants_count', 'last_message_preview',
            'last_message_at', 'created_at'
        ]
    
    def get_participants_count(self, obj):
        return obj.participants.count()
    
    def get_last_message_preview(self, obj):
        last_message = obj.messages.order_by('-created_at').first()
        if last_message:
            return {
                'content': last_message.content[:50] + '...' if len(last_message.content) > 50 else last_message.content,
                'sender': last_message.sender.username,
                'created_at': last_message.created_at
            }
        return None 