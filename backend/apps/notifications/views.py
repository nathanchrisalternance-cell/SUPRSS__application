from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import Notification, NotificationTemplate, NotificationPreference
from .serializers import (
    NotificationSerializer, NotificationCreateSerializer, NotificationUpdateSerializer,
    NotificationTemplateSerializer, NotificationPreferenceSerializer, 
    NotificationPreferenceUpdateSerializer, NotificationSummarySerializer
)
from .services import NotificationService

User = get_user_model()


class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des notifications"""
    
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Notification.objects.none()
        
        user = self.request.user
        return Notification.objects.filter(user=user).order_by('-created_at')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return NotificationCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return NotificationUpdateSerializer
        elif self.action == 'list':
            return NotificationSummarySerializer
        return NotificationSerializer
    
    def perform_create(self, serializer):
        """Créer une notification pour l'utilisateur connecté"""
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_notifications(self, request):
        """Récupérer les notifications de l'utilisateur connecté"""
        notifications = self.get_queryset()
        
        # Filtres optionnels
        notification_type = request.query_params.get('type')
        if notification_type:
            notifications = notifications.filter(notification_type=notification_type)
        
        is_read = request.query_params.get('is_read')
        if is_read is not None:
            is_read_bool = is_read.lower() == 'true'
            notifications = notifications.filter(is_read=is_read_bool)
        
        # Pagination
        page = self.paginate_queryset(notifications)
        if page is not None:
            serializer = NotificationSummarySerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = NotificationSummarySerializer(notifications, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Récupérer le nombre de notifications non lues"""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'count': count})
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Marquer une notification comme lue"""
        notification = self.get_object()
        notification.mark_as_read()
        
        return Response({
            'message': 'Notification marquée comme lue',
            'notification_id': str(notification.id)
        })
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Marquer toutes les notifications comme lues"""
        user = request.user
        count = self.get_queryset().filter(is_read=False).update(is_read=True)
        
        return Response({
            'message': f'{count} notifications marquées comme lues',
            'count': count
        })
    
    @action(detail=False, methods=['post'])
    def mark_type_read(self, request):
        """Marquer toutes les notifications d'un type comme lues"""
        notification_type = request.data.get('type')
        if not notification_type:
            return Response(
                {'error': 'Le type de notification est requis'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = request.user
        count = self.get_queryset().filter(
            notification_type=notification_type,
            is_read=False
        ).update(is_read=True)
        
        return Response({
            'message': f'{count} notifications de type {notification_type} marquées comme lues',
            'count': count
        })
    
    @action(detail=False, methods=['delete'])
    def delete_read(self, request):
        """Supprimer toutes les notifications lues"""
        user = request.user
        count = self.get_queryset().filter(is_read=True).delete()[0]
        
        return Response({
            'message': f'{count} notifications lues supprimées',
            'count': count
        })
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Récupérer les statistiques des notifications"""
        user = request.user
        queryset = self.get_queryset()
        
        # Comptage par type
        type_stats = queryset.values('notification_type').annotate(
            total=Count('id'),
            unread=Count('id', filter=Q(is_read=False))
        ).order_by('notification_type')
        
        # Comptage total
        total_count = queryset.count()
        unread_count = queryset.filter(is_read=False).count()
        
        # Notifications récentes (7 derniers jours)
        week_ago = timezone.now() - timezone.timedelta(days=7)
        recent_count = queryset.filter(created_at__gte=week_ago).count()
        
        return Response({
            'total_count': total_count,
            'unread_count': unread_count,
            'recent_count': recent_count,
            'by_type': type_stats
        })


class NotificationTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour les modèles de notifications (lecture seule)"""
    
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]
    queryset = NotificationTemplate.objects.filter(is_active=True)
    
    @action(detail=True, methods=['post'])
    def test_render(self, request, pk=None):
        """Tester le rendu d'un modèle avec des données de test"""
        template = self.get_object()
        test_data = request.data.get('test_data', {})
        
        try:
            title, message = template.render(test_data)
            return Response({
                'rendered_title': title,
                'rendered_message': message,
                'template_variables': template.variables
            })
        except Exception as e:
            return Response(
                {'error': f'Erreur de rendu: {str(e)}'}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """ViewSet pour les préférences de notification"""
    
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return NotificationPreference.objects.none()
        
        user = self.request.user
        return NotificationPreference.objects.filter(user=user)
    
    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return NotificationPreferenceUpdateSerializer
        return NotificationPreferenceSerializer
    
    def get_object(self):
        """Récupérer ou créer les préférences de l'utilisateur"""
        user = self.request.user
        preferences, created = NotificationPreference.objects.get_or_create(user=user)
        return preferences
    
    @action(detail=False, methods=['get'])
    def my_preferences(self, request):
        """Récupérer les préférences de l'utilisateur connecté"""
        preferences = self.get_object()
        serializer = self.get_serializer(preferences)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def update_preferences(self, request):
        """Mettre à jour les préférences de notification"""
        preferences = self.get_object()
        serializer = NotificationPreferenceUpdateSerializer(
            preferences, 
            data=request.data, 
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Préférences mises à jour',
                'preferences': NotificationPreferenceSerializer(preferences).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def reset_to_defaults(self, request):
        """Réinitialiser les préférences aux valeurs par défaut"""
        preferences = self.get_object()
        
        # Supprimer les préférences existantes
        preferences.delete()
        
        # Créer de nouvelles préférences avec les valeurs par défaut
        new_preferences = NotificationPreference.objects.create(user=request.user)
        
        serializer = NotificationPreferenceSerializer(new_preferences)
        return Response({
            'message': 'Préférences réinitialisées aux valeurs par défaut',
            'preferences': serializer.data
        })


class NotificationServiceViewSet(viewsets.ViewSet):
    """ViewSet pour les services de notification"""
    
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def send_notification(self, request):
        """Envoyer une notification à un utilisateur"""
        user_id = request.data.get('user_id')
        title = request.data.get('title')
        message = request.data.get('message')
        notification_type = request.data.get('notification_type', 'system')
        data = request.data.get('data', {})
        
        if not all([user_id, title, message]):
            return Response(
                {'error': 'user_id, title et message sont requis'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
            notification = NotificationService.send_notification(
                user=user,
                title=title,
                message=message,
                notification_type=notification_type,
                data=data
            )
            
            serializer = NotificationSerializer(notification)
            return Response({
                'message': 'Notification envoyée avec succès',
                'notification': serializer.data
            }, status=status.HTTP_201_CREATED)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Erreur lors de l\'envoi: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def send_bulk_notifications(self, request):
        """Envoyer des notifications en masse"""
        notifications_data = request.data.get('notifications', [])
        
        if not notifications_data:
            return Response(
                {'error': 'La liste des notifications est requise'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        results = []
        for notif_data in notifications_data:
            try:
                user_id = notif_data.get('user_id')
                title = notif_data.get('title')
                message = notif_data.get('message')
                notification_type = notif_data.get('notification_type', 'system')
                data = notif_data.get('data', {})
                
                if not all([user_id, title, message]):
                    results.append({
                        'user_id': user_id,
                        'success': False,
                        'error': 'Données incomplètes'
                    })
                    continue
                
                user = User.objects.get(id=user_id)
                notification = NotificationService.send_notification(
                    user=user,
                    title=title,
                    message=message,
                    notification_type=notification_type,
                    data=data
                )
                
                results.append({
                    'user_id': user_id,
                    'success': True,
                    'notification_id': str(notification.id)
                })
                
            except User.DoesNotExist:
                results.append({
                    'user_id': user_id,
                    'success': False,
                    'error': 'Utilisateur non trouvé'
                })
            except Exception as e:
                results.append({
                    'user_id': user_id,
                    'success': False,
                    'error': str(e)
                })
        
        success_count = sum(1 for r in results if r['success'])
        return Response({
            'message': f'{success_count}/{len(results)} notifications envoyées avec succès',
            'results': results
        })
