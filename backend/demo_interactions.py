#!/usr/bin/env python3
"""
Script de démonstration des interactions SuprSS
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

def demo_interactions():
    """Démonstration des fonctionnalités d'interactions"""
    
    print("🎭 Démonstration du Système d'Interactions SuprSS")
    print("=" * 60)
    
    # 1. Créer ou récupérer un utilisateur de test
    try:
        user = User.objects.get(username='admin')
        print(f"✅ Utilisateur de test: {user.username} (ID: {user.id})")
    except User.DoesNotExist:
        print("❌ Utilisateur 'admin' non trouvé. Créez-le d'abord.")
        return
    
    # 2. Récupérer un ContentType pour les tests
    try:
        content_type = ContentType.objects.get_for_model(User)
        print(f"✅ ContentType: {content_type.app_label}.{content_type.model}")
    except Exception as e:
        print(f"❌ Erreur ContentType: {e}")
        return
    
    # 3. Créer des interactions de test
    print("\n🔄 Création d'interactions de test...")
    
    # Interaction "like"
    like_interaction, created = UserInteraction.objects.get_or_create(
        user=user,
        content_type=content_type,
        object_id=user.id,
        interaction_type='like',
        defaults={'value': True, 'metadata': {'source': 'demo'}}
    )
    if created:
        print(f"✅ Interaction 'like' créée (ID: {like_interaction.id})")
    else:
        print(f"ℹ️  Interaction 'like' existe déjà (ID: {like_interaction.id})")
    
    # Interaction "view"
    view_interaction, created = UserInteraction.objects.get_or_create(
        user=user,
        content_type=content_type,
        object_id=user.id,
        interaction_type='view',
        defaults={'value': True, 'metadata': {'source': 'demo'}}
    )
    if created:
        print(f"✅ Interaction 'view' créée (ID: {view_interaction.id})")
    else:
        print(f"ℹ️  Interaction 'view' existe déjà (ID: {view_interaction.id})")
    
    # 4. Créer une évaluation
    print("\n⭐ Création d'évaluation...")
    rating, created = UserRating.objects.get_or_create(
        user=user,
        content_type=content_type,
        object_id=user.id,
        defaults={
            'rating': 5,
            'review': 'Excellent système d\'interactions !',
            'is_public': True
        }
    )
    if created:
        print(f"✅ Évaluation créée: {rating.rating}/5 étoiles")
    else:
        print(f"ℹ️  Évaluation existe déjà: {rating.rating}/5 étoiles")
    
    # 5. Créer un marque-page
    print("\n🔖 Création de marque-page...")
    bookmark, created = UserBookmark.objects.get_or_create(
        user=user,
        content_type=content_type,
        object_id=user.id,
        defaults={
            'folder': 'Démo',
            'tags': ['test', 'interactions', 'suprss'],
            'notes': 'Marque-page de démonstration',
            'is_public': False
        }
    )
    if created:
        print(f"✅ Marque-page créé dans le dossier '{bookmark.folder}'")
    else:
        print(f"ℹ️  Marque-page existe déjà dans le dossier '{bookmark.folder}'")
    
    # 6. Créer un tag personnalisé
    print("\n🏷️  Création de tag...")
    tag, created = UserTag.objects.get_or_create(
        user=user,
        content_type=content_type,
        object_id=user.id,
        tag='demo',
        defaults={'color': '#FF6B6B'}
    )
    if created:
        print(f"✅ Tag '{tag.tag}' créé avec la couleur {tag.color}")
    else:
        print(f"ℹ️  Tag '{tag.tag}' existe déjà avec la couleur {tag.color}")
    
    # 7. Vérifier les analytics automatiques
    print("\n📊 Vérification des analytics...")
    analytics, created = InteractionAnalytics.objects.get_or_create(
        content_type=content_type,
        object_id=user.id
    )
    
    if created:
        print(f"✅ Analytics créés automatiquement (ID: {analytics.id})")
    else:
        print(f"ℹ️  Analytics existent déjà (ID: {analytics.id})")
    
    # Mettre à jour les statistiques
    analytics.update_stats()
    print(f"📈 Statistiques mises à jour:")
    print(f"   - Vues: {analytics.total_views}")
    print(f"   - Likes: {analytics.total_likes}")
    print(f"   - Évaluations: {analytics.total_ratings}")
    print(f"   - Note moyenne: {analytics.average_rating}/5")
    
    # 8. Vérifier les activités créées automatiquement
    print("\n📝 Vérification des activités...")
    activities = UserActivity.objects.filter(user=user).order_by('-created_at')[:5]
    print(f"📋 {activities.count()} activités récentes:")
    for activity in activities:
        print(f"   - {activity.activity_type}: {activity.description}")
    
    # 9. Résumé des interactions
    print("\n📊 Résumé des interactions de l'utilisateur:")
    interactions = UserInteraction.objects.filter(user=user)
    print(f"   - Total interactions: {interactions.count()}")
    
    # Interactions par type
    interaction_types = interactions.values('interaction_type').annotate(
        count=django.db.models.Count('id')
    ).order_by('-count')
    
    for it in interaction_types:
        print(f"   - {it['interaction_type']}: {it['count']}")
    
    print("\n🎉 Démonstration terminée avec succès !")
    print("\n🚀 Prochaines étapes:")
    print("1. Tester l'API avec authentification JWT")
    print("2. Créer des interactions sur différents types de contenu")
    print("3. Tester les relations de suivi entre utilisateurs")
    print("4. Vérifier les analytics en temps réel")

if __name__ == "__main__":
    demo_interactions() 