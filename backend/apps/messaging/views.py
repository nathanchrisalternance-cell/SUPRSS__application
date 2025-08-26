from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone

from .models import Conversation, Message, ConversationMember
from .serializers import (
    ConversationSerializer, ConversationCreateSerializer, ConversationSummarySerializer,
    MessageSerializer, MessageCreateSerializer, ConversationMemberSerializer
)


class ConversationViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des conversations"""
    
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Conversation.objects.none()
        
        user = self.request.user
        return Conversation.objects.filter(participants=user).order_by('-last_message_at')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ConversationCreateSerializer
        elif self.action == 'list':
            return ConversationSummarySerializer
        return ConversationSerializer
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Marquer tous les messages d'une conversation comme lus"""
        conversation = self.get_object()
        user = request.user
        
        # Marquer tous les messages non lus comme lus
        unread_messages = conversation.messages.filter(
            is_read=False
        ).exclude(sender=user)
        
        unread_messages.update(is_read=True)
        
        # Mettre à jour le statut de lecture du membre
        member, created = ConversationMember.objects.get_or_create(
            conversation=conversation,
            user=user
        )
        member.last_read_at = timezone.now()
        member.save()
        
        return Response({
            'message': f'{unread_messages.count()} messages marqués comme lus',
            'conversation_id': str(conversation.id)
        })
    
    @action(detail=False, methods=['get'])
    def my_conversations(self, request):
        """Récupérer les conversations de l'utilisateur connecté"""
        user = request.user
        conversations = Conversation.objects.filter(
            participants=user
        ).order_by('-last_message_at')
        
        serializer = ConversationSummarySerializer(conversations, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def start_conversation(self, request):
        """Démarrer une nouvelle conversation avec un utilisateur"""
        serializer = ConversationCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            conversation = serializer.save()
            
            # Créer les membres de conversation
            for participant in conversation.participants.all():
                ConversationMember.objects.get_or_create(
                    conversation=conversation,
                    user=participant
                )
            
            return Response(
                ConversationSerializer(conversation, context={'request': request}).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des messages"""
    
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Message.objects.none()
        
        user = self.request.user
        return Message.objects.filter(
            conversation__participants=user
        ).order_by('created_at')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    def perform_create(self, serializer):
        """Créer un message et marquer les autres comme lus"""
        message = serializer.save()
        
        # Marquer les autres messages de la conversation comme lus pour l'expéditeur
        Message.objects.filter(
            conversation=message.conversation,
            is_read=False
        ).exclude(sender=message.sender).update(is_read=True)
        
        return message
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marquer un message comme lu"""
        message = self.get_object()
        user = request.user
        
        if message.sender != user:
            message.is_read = True
            message.save(update_fields=['is_read'])
            
            # Mettre à jour le statut de lecture du membre
            member, created = ConversationMember.objects.get_or_create(
                conversation=message.conversation,
                user=user
            )
            member.last_read_at = timezone.now()
            member.save()
        
        return Response({
            'message': 'Message marqué comme lu',
            'message_id': str(message.id)
        })
    
    @action(detail=False, methods=['get'])
    def conversation_messages(self, request):
        """Récupérer tous les messages d'une conversation"""
        conversation_id = request.query_params.get('conversation_id')
        if not conversation_id:
            return Response(
                {'error': 'conversation_id est requis'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            conversation = Conversation.objects.get(
                id=conversation_id,
                participants=request.user
            )
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation non trouvée'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        messages = conversation.messages.order_by('created_at')
        serializer = MessageSerializer(messages, many=True)
        
        return Response(serializer.data)


class ConversationMemberViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour la gestion des membres de conversation"""
    
    serializer_class = ConversationMemberSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ConversationMember.objects.none()
        
        user = self.request.user
        return ConversationMember.objects.filter(
            conversation__participants=user
        )
    
    @action(detail=False, methods=['get'])
    def conversation_members(self, request):
        """Récupérer les membres d'une conversation"""
        conversation_id = request.query_params.get('conversation_id')
        if not conversation_id:
            return Response(
                {'error': 'conversation_id est requis'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            conversation = Conversation.objects.get(
                id=conversation_id,
                participants=request.user
            )
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation non trouvée'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        members = conversation.memberships.all()
        serializer = ConversationMemberSerializer(members, many=True)
        
        return Response(serializer.data)
