from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message, ConversationMember

User = get_user_model()


class ChatConsumer(AsyncJsonWebsocketConsumer):
    """Consommateur WebSocket JSON pour la messagerie en temps réel"""
    
    async def connect(self):
        """Connexion WebSocket"""
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.conversation_group_name = f'chat_{self.conversation_id}'
        
        # Vérifier que l'utilisateur est connecté
        if self.scope["user"] is None or self.scope["user"].is_anonymous:
            await self.close()
            return
        
        # Vérifier que l'utilisateur fait partie de la conversation
        if not await self.is_user_in_conversation():
            await self.close()
            return
        
        # Rejoindre le groupe de la conversation
        await self.channel_layer.group_add(
            self.conversation_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Envoyer un message de connexion
        await self.send_json({
            'type': 'connection_established',
            'message': f'Connecté à la conversation {self.conversation_id}'
        })
    
    async def disconnect(self, close_code):
        """Déconnexion WebSocket"""
        # Quitter le groupe de la conversation
        await self.channel_layer.group_discard(
            self.conversation_group_name,
            self.channel_name
        )
    
    async def receive_json(self, content):
        """Réception d'un message JSON WebSocket"""
        message_type = content.get('type', 'chat_message')
        
        if message_type == 'chat_message':
            await self.handle_chat_message(content)
        elif message_type == 'typing':
            await self.handle_typing(content)
        elif message_type == 'read_receipt':
            await self.handle_read_receipt(content)
        else:
            await self.send_json({
                'type': 'error',
                'message': f'Type de message inconnu: {message_type}'
            })
    
    async def handle_chat_message(self, data):
        """Gérer l'envoi d'un message de chat"""
        message_content = data.get('message', '').strip()
        
        if not message_content:
            await self.send_json({
                'type': 'error',
                'message': 'Le contenu du message ne peut pas être vide'
            })
            return
        
        # Créer le message en base de données
        message = await self.save_message(message_content)
        
        # Envoyer le message à tous les participants
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': str(message.id),
                    'content': message.content,
                    'sender': message.sender.username,
                    'sender_id': str(message.sender.id),
                    'timestamp': message.created_at.isoformat(),
                    'conversation_id': str(message.conversation.id)
                }
            }
        )
    
    async def handle_typing(self, data):
        """Gérer l'indicateur de frappe"""
        is_typing = data.get('is_typing', False)
        user_id = str(self.scope["user"].id)
        
        # Envoyer l'indicateur de frappe aux autres participants
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'user_typing',
                'user_id': user_id,
                'username': self.scope["user"].username,
                'is_typing': is_typing
            }
        )
    
    async def handle_read_receipt(self, data):
        """Gérer la confirmation de lecture"""
        message_id = data.get('message_id')
        
        if not message_id:
            await self.send_json({
                'type': 'error',
                'message': 'ID du message requis pour la confirmation de lecture'
            })
            return
        
        # Marquer le message comme lu
        await self.mark_message_as_read(message_id)
        
        # Envoyer la confirmation aux autres participants
        await self.channel_layer.group_send(
            self.conversation_group_name,
            {
                'type': 'read_receipt',
                'message_id': message_id,
                'user_id': str(self.scope["user"].id),
                'username': self.scope["user"].username
            }
        )
    
    async def chat_message(self, event):
        """Envoyer un message de chat au WebSocket"""
        await self.send_json({
            'type': 'chat_message',
            'message': event['message']
        })
    
    async def user_typing(self, event):
        """Envoyer l'indicateur de frappe au WebSocket"""
        await self.send_json({
            'type': 'user_typing',
            'user_id': event['user_id'],
            'username': event['username'],
            'is_typing': event['is_typing']
        })
    
    async def read_receipt(self, event):
        """Envoyer la confirmation de lecture au WebSocket"""
        await self.send_json({
            'type': 'read_receipt',
            'message_id': event['message_id'],
            'user_id': event['user_id'],
            'username': event['username']
        })
    
    async def system_notification(self, event):
        """Envoyer une notification système au WebSocket"""
        await self.send_json({
            'type': 'system_notification',
            'notification': event['notification']
        })
    
    @database_sync_to_async
    def is_user_in_conversation(self):
        """Vérifier que l'utilisateur fait partie de la conversation"""
        try:
            conversation = Conversation.objects.get(id=self.conversation_id)
            return conversation.participants.filter(id=self.scope["user"].id).exists()
        except Conversation.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, content):
        """Sauvegarder un message en base de données"""
        conversation = Conversation.objects.get(id=self.conversation_id)
        message = Message.objects.create(
            conversation=conversation,
            sender=self.scope["user"],
            content=content
        )
        return message
    
    @database_sync_to_async
    def mark_message_as_read(self, message_id):
        """Marquer un message comme lu"""
        try:
            message = Message.objects.get(id=message_id)
            if message.sender != self.scope["user"]:
                message.is_read = True
                message.save(update_fields=['is_read'])
                
                # Mettre à jour le statut de lecture du membre
                member, created = ConversationMember.objects.get_or_create(
                    conversation=message.conversation,
                    user=self.scope["user"]
                )
                member.last_read_at = message.created_at
                member.save(update_fields=['last_read_at'])
        except Message.DoesNotExist:
            pass


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    """Consommateur WebSocket JSON pour les notifications en temps réel"""
    
    async def connect(self):
        """Connexion WebSocket pour les notifications"""
        if self.scope["user"].is_anonymous:
            await self.close()
            return
        
        self.user_id = str(self.scope["user"].id)
        self.user_group_name = f'user_{self.user_id}'
        
        # Rejoindre le groupe personnel de l'utilisateur
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        await self.send_json({
            'type': 'notification_connected',
            'message': 'Connecté aux notifications'
        })
    
    async def disconnect(self, close_code):
        """Déconnexion WebSocket"""
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )
    
    async def receive_json(self, content):
        """Réception d'un message JSON WebSocket"""
        # Les notifications sont généralement envoyées par le serveur
        # L'utilisateur peut juste envoyer des pings pour maintenir la connexion
        message_type = content.get('type')
        
        if message_type == 'ping':
            await self.send_json({
                'type': 'pong',
                'timestamp': 'now'
            })
    
    async def notification_message(self, event):
        """Envoyer une notification au WebSocket"""
        await self.send_json({
            'type': 'notification',
            'notification': event['notification']
        })
    
    async def chat_notification(self, event):
        """Envoyer une notification de chat au WebSocket"""
        await self.send_json({
            'type': 'chat_notification',
            'conversation_id': event['conversation_id'],
            'sender': event['sender'],
            'message_preview': event['message_preview']
        }) 