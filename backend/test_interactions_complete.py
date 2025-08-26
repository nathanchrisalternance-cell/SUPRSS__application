#!/usr/bin/env python3
"""
Script de test complet des interactions SuprSS
"""

import os
import django
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.interactions.models import (
    UserInteraction, UserRating, UserBookmark, UserActivity,
    UserFollow, UserTag, InteractionAnalytics
)

User = get_user_model()

def test_interactions_system():
    """Test complet du système d'interactions"""
    
    print("🧪 Test Complet du Système d'Interactions SuprSS")
    print("=" * 60)
    
    # 1. Vérifier que tous les modèles sont accessibles
    print("\n🔍 Vérification des modèles...")
    try:
        models = [UserInteraction, UserRating, UserBookmark, UserActivity, UserFollow, UserTag, InteractionAnalytics]
        for model in models:
            model_name = model.__name__
            count = model.objects.count()
            print(f"✅ {model_name}: {count} objets")
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des modèles: {e}")
        return
    
    # 2. Créer ou récupérer un utilisateur de test
    print("\n👤 Création de l'utilisateur de test...")
    try:
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@suprss.com',
                'first_name': 'Test',
                'last_name': 'User',
                'is_active': True
            }
        )
        if created:
            user.set_password('testpass123')
            user.save()
            print(f"✅ Utilisateur créé: {user.username} (ID: {user.id})")
        else:
            print(f"ℹ️  Utilisateur existant: {user.username} (ID: {user.id})")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'utilisateur: {e}")
        return
    
    # 3. Créer un ContentType pour les tests
    print("\n📋 Configuration du ContentType...")
    try:
        content_type = ContentType.objects.get_for_model(User)
        print(f"✅ ContentType: {content_type.app_label}.{content_type.model}")
    except Exception as e:
        print(f"❌ Erreur ContentType: {e}")
        return
    
    # 4. Test des interactions de base
    print("\n🔄 Test des interactions de base...")
    try:
        # Créer une interaction "like"
        like_interaction = UserInteraction.objects.create(
            user=user,
            content_type=content_type,
            object_id=user.id,
            interaction_type='like',
            value=True,
            metadata={'source': 'test', 'test_type': 'basic'}
        )
        print(f"✅ Interaction 'like' créée (ID: {like_interaction.id})")
        
        # Créer une interaction "view"
        view_interaction = UserInteraction.objects.create(
            user=user,
            content_type=content_type,
            object_id=user.id,
            interaction_type='view',
            value=True,
            metadata={'source': 'test', 'test_type': 'basic'}
        )
        print(f"✅ Interaction 'view' créée (ID: {view_interaction.id})")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des interactions: {e}")
    
    # 5. Test des évaluations
    print("\n⭐ Test des évaluations...")
    try:
        rating = UserRating.objects.create(
            user=user,
            content_type=content_type,
            object_id=user.id,
            rating=4,
            review='Très bon système de test !',
            is_public=True,
            metadata={'test': True}
        )
        print(f"✅ Évaluation créée: {rating.rating}/5 étoiles")
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'évaluation: {e}")
    
    # 6. Test des marques-pages
    print("\n🔖 Test des marques-pages...")
    try:
        bookmark = UserBookmark.objects.create(
            user=user,
            content_type=content_type,
            object_id=user.id,
            folder='Tests',
            tags=['test', 'interactions', 'demo'],
            notes='Marque-page de test pour les interactions',
            is_public=False,
            metadata={'test': True}
        )
        print(f"✅ Marque-page créé dans le dossier '{bookmark.folder}'")
    except Exception as e:
        print(f"❌ Erreur lors de la création du marque-page: {e}")
    
    # 7. Test des tags
    print("\n🏷️  Test des tags...")
    try:
        tag = UserTag.objects.create(
            user=user,
            content_type=content_type,
            object_id=user.id,
            tag='test_tag',
            color='#FF6B6B',
            metadata={'test': True}
        )
        print(f"✅ Tag '{tag.tag}' créé avec la couleur {tag.color}")
    except Exception as e:
        print(f"❌ Erreur lors de la création du tag: {e}")
    
    # 8. Vérifier les analytics automatiques
    print("\n📊 Vérification des analytics...")
    try:
        analytics = InteractionAnalytics.objects.get(
            content_type=content_type,
            object_id=user.id
        )
        
        # Mettre à jour les statistiques
        analytics.update_stats()
        
        print(f"📈 Analytics mis à jour:")
        print(f"   - Vues: {analytics.total_views}")
        print(f"   - Likes: {analytics.total_likes}")
        print(f"   - Évaluations: {analytics.total_ratings}")
        print(f"   - Note moyenne: {analytics.average_rating}/5")
        print(f"   - Marques-pages: {analytics.total_bookmarks}")
        print(f"   - Tags: {analytics.total_tags}")
        
    except InteractionAnalytics.DoesNotExist:
        print("⚠️  Analytics non trouvés - ils devraient être créés automatiquement")
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des analytics: {e}")
    
    # 9. Vérifier les activités créées automatiquement
    print("\n📝 Vérification des activités...")
    try:
        activities = UserActivity.objects.filter(user=user).order_by('-created_at')[:5]
        print(f"📋 {activities.count()} activités récentes:")
        for activity in activities:
            print(f"   - {activity.activity_type}: {activity.description}")
    except Exception as e:
        print(f"❌ Erreur lors de la vérification des activités: {e}")
    
    # 10. Test des relations de suivi
    print("\n👥 Test des relations de suivi...")
    try:
        # Créer un autre utilisateur pour le test de suivi
        other_user, created = User.objects.get_or_create(
            username='otheruser',
            defaults={
                'email': 'other@suprss.com',
                'first_name': 'Other',
                'last_name': 'User',
                'is_active': True
            }
        )
        if created:
            other_user.set_password('otherpass123')
            other_user.save()
            print(f"✅ Utilisateur 'other' créé: {other_user.username}")
        
        # Créer une relation de suivi
        follow = UserFollow.objects.create(
            follower=user,
            followed=other_user,
            notifications_enabled=True,
            metadata={'test': True}
        )
        print(f"✅ Relation de suivi créée: {user.username} suit {other_user.username}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de la relation de suivi: {e}")
    
    # 11. Résumé final
    print("\n📊 Résumé des tests:")
    print("=" * 40)
    
    try:
        total_interactions = UserInteraction.objects.filter(user=user).count()
        total_ratings = UserRating.objects.filter(user=user).count()
        total_bookmarks = UserBookmark.objects.filter(user=user).count()
        total_tags = UserTag.objects.filter(user=user).count()
        total_follows = UserFollow.objects.filter(follower=user).count()
        
        print(f"✅ Interactions créées: {total_interactions}")
        print(f"✅ Évaluations créées: {total_ratings}")
        print(f"✅ Marques-pages créés: {total_bookmarks}")
        print(f"✅ Tags créés: {total_tags}")
        print(f"✅ Relations de suivi: {total_follows}")
        
    except Exception as e:
        print(f"❌ Erreur lors du résumé: {e}")
    
    print("\n🎉 Test complet terminé !")
    print("\n🚀 Prochaines étapes:")
    print("1. Tester l'API avec authentification")
    print("2. Vérifier les performances avec de gros volumes")
    print("3. Tester les signaux et automatisations")
    print("4. Intégrer dans l'interface utilisateur")

if __name__ == "__main__":
    test_interactions_system() 