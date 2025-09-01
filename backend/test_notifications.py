#!/usr/bin/env python3
"""
Script de test pour vérifier le système de notifications
"""

import os
import sys
import django
from datetime import datetime

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.notifications.models import Notification, NotificationTemplate, NotificationPreference
from apps.notifications.services import NotificationService

User = get_user_model()

def test_notification_system():
    """Tester le système de notifications"""
    print("🧪 Test du système de notifications")
    print("=" * 50)
    
    # 1. Créer un utilisateur de test
    try:
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'is_active': True,
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"✅ Utilisateur de test créé: {user.username}")
        else:
            print(f"✅ Utilisateur de test existant: {user.username}")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'utilisateur: {e}")
        return
    
    # 2. Créer des préférences de notification
    try:
        preferences, created = NotificationPreference.objects.get_or_create(
            user=user,
            defaults={
                'chat_notifications': True,
                'system_notifications': True,
                'email_notifications': True,
                'in_app_notifications': True
            }
        )
        if created:
            print(f"✅ Préférences de notification créées pour {user.username}")
        else:
            print(f"✅ Préférences de notification existantes pour {user.username}")
    except Exception as e:
        print(f"❌ Erreur lors de la création des préférences: {e}")
        return
    
    # 3. Créer un modèle de notification
    try:
        template, created = NotificationTemplate.objects.get_or_create(
            name='test_template',
            defaults={
                'title_template': 'Test: {{ title }}',
                'message_template': 'Message de test: {{ message }}',
                'notification_type': 'system',
                'variables': ['title', 'message'],
                'is_active': True
            }
        )
        if created:
            print(f"✅ Modèle de notification créé: {template.name}")
        else:
            print(f"✅ Modèle de notification existant: {template.name}")
    except Exception as e:
        print(f"❌ Erreur lors de la création du modèle: {e}")
        return
    
    # 4. Tester l'envoi de notifications
    print("\n📨 Test d'envoi de notifications:")
    
    # Notification simple
    try:
        notification = NotificationService.send_notification(
            user=user,
            title="Test de notification",
            message="Ceci est un test du système de notifications",
            notification_type='system',
            data={'test': True, 'timestamp': datetime.now().isoformat()}
        )
        print(f"✅ Notification simple envoyée: {notification.id}")
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de notification simple: {e}")
    
    # Notification de chat
    try:
        chat_notification = NotificationService.send_chat_notification(
            user=user,
            sender=user,  # Même utilisateur pour le test
            conversation_id='test-conv-123',
            message_preview='Message de test du chat'
        )
        if chat_notification:
            print(f"✅ Notification de chat envoyée: {chat_notification.id}")
        else:
            print("⚠️ Notification de chat non envoyée (préférences désactivées)")
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de notification de chat: {e}")
    
    # Notification d'alerte
    try:
        alert_notification = NotificationService.send_alert_notification(
            user=user,
            title="Alerte de test",
            message="Ceci est une alerte de test",
            data={'alert_type': 'test', 'severity': 'low'}
        )
        if alert_notification:
            print(f"✅ Notification d'alerte envoyée: {alert_notification.id}")
        else:
            print("⚠️ Notification d'alerte non envoyée (préférences désactivées)")
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de notification d'alerte: {e}")
    
    # 5. Vérifier les notifications créées
    print(f"\n📊 Statistiques des notifications:")
    total_notifications = Notification.objects.filter(user=user).count()
    unread_notifications = Notification.objects.filter(user=user, is_read=False).count()
    print(f"   Total: {total_notifications}")
    print(f"   Non lues: {unread_notifications}")
    
    # 6. Lister les notifications
    print(f"\n📋 Dernières notifications:")
    notifications = Notification.objects.filter(user=user).order_by('-created_at')[:5]
    for notif in notifications:
        status = "✅" if notif.is_read else "🔴"
        print(f"   {status} [{notif.notification_type}] {notif.title}")
        print(f"      {notif.message}")
        print(f"      Créée: {notif.created_at}")
        print()
    
    print("🎉 Test terminé avec succès!")

if __name__ == '__main__':
    test_notification_system() 