# 🔄 Système d'Interactions - SuprSS

## 📋 Vue d'ensemble

Le système d'Interactions de SuprSS permet aux utilisateurs d'interagir avec tout type de contenu (articles, collections, catégories, etc.) de manière flexible et extensible. Il utilise le système de ContentTypes de Django pour une approche générique.

## 🏗️ Architecture

### **Modèles Principaux**

#### **1. UserInteraction** - Interactions de base
- **Fonction** : Gère toutes les interactions utilisateur (like, dislike, view, read, etc.)
- **Caractéristiques** :
  - Contenu générique (ContentType + object_id)
  - Types d'interaction extensibles
  - Métadonnées JSON flexibles
  - Traçabilité IP et User-Agent

#### **2. UserRating** - Évaluations numériques
- **Fonction** : Système de notation 1-5 avec avis optionnels
- **Caractéristiques** :
  - Notes de 1 à 5 étoiles
  - Avis détaillés
  - Visibilité publique/privée
  - Métadonnées personnalisées

#### **3. UserBookmark** - Marques-pages organisés
- **Fonction** : Organisation personnelle du contenu
- **Caractéristiques** :
  - Dossiers de rangement
  - Tags personnalisés
  - Notes privées
  - Visibilité publique/privée

#### **4. UserActivity** - Traçage des activités
- **Fonction** : Historique complet des actions utilisateur
- **Caractéristiques** :
  - Types d'activité prédéfinis
  - Contexte complet (IP, User-Agent, session)
  - Métadonnées riches
  - Flux d'activité social

#### **5. UserFollow** - Relations de suivi
- **Fonction** : Système de suivi entre utilisateurs
- **Caractéristiques** :
  - Suivi unidirectionnel
  - Détection automatique des suivis mutuels
  - Gestion des notifications
  - Métadonnées de relation

#### **6. UserTag** - Tags personnalisés
- **Fonction** : Organisation personnelle avec tags colorés
- **Caractéristiques** :
  - Tags textuels
  - Couleurs personnalisées
  - Application à tout type de contenu
  - Métadonnées extensibles

#### **7. InteractionAnalytics** - Statistiques
- **Fonction** : Agrégation des interactions pour l'analyse
- **Caractéristiques** :
  - Compteurs par type d'interaction
  - Notes moyennes
  - Mise à jour automatique
  - Métadonnées d'analyse

## 🔌 API Endpoints

### **Interactions**
- `GET /api/v1/interactions/` - Liste des interactions
- `POST /api/v1/interactions/` - Créer une interaction
- `GET /api/v1/interactions/summary/` - Résumé des interactions utilisateur
- `GET /api/v1/interactions/my/` - Interactions de l'utilisateur
- `POST /api/v1/interactions/bulk/` - Créer plusieurs interactions

### **Évaluations**
- `GET /api/v1/ratings/` - Liste des évaluations
- `POST /api/v1/ratings/` - Créer une évaluation
- `GET /api/v1/ratings/content/` - Évaluations d'un contenu
- `GET /api/v1/ratings/average/` - Note moyenne d'un contenu

### **Marques-pages**
- `GET /api/v1/bookmarks/` - Liste des marques-pages
- `POST /api/v1/bookmarks/` - Créer un marque-page
- `GET /api/v1/bookmarks/folders/` - Dossiers disponibles
- `GET /api/v1/bookmarks/by-folder/` - Marques-pages par dossier

### **Activités**
- `GET /api/v1/activities/` - Liste des activités
- `GET /api/v1/activities/my/` - Activités de l'utilisateur
- `GET /api/v1/activities/feed/` - Flux d'activité social

### **Suivis**
- `GET /api/v1/follows/` - Liste des relations de suivi
- `POST /api/v1/follows/` - Suivre un utilisateur
- `GET /api/v1/follows/following/` - Utilisateurs suivis
- `GET /api/v1/follows/followers/` - Followers
- `GET /api/v1/follows/mutual/` - Suivis mutuels

### **Tags**
- `GET /api/v1/tags/` - Liste des tags
- `POST /api/v1/tags/` - Créer un tag
- `GET /api/v1/tags/my/` - Tags de l'utilisateur
- `GET /api/v1/tags/suggestions/` - Suggestions de tags

### **Analytics**
- `GET /api/v1/analytics/` - Liste des analytics
- `GET /api/v1/analytics/content/` - Analytics d'un contenu
- `POST /api/v1/analytics/update/` - Mettre à jour les analytics

## 🚀 Utilisation

### **Créer une interaction simple**

```python
from apps.interactions.models import UserInteraction
from django.contrib.contenttypes.models import ContentType

# Récupérer le ContentType d'un article
content_type = ContentType.objects.get_for_model(Article)

# Créer une interaction "like"
interaction = UserInteraction.objects.create(
    user=request.user,
    content_type=content_type,
    object_id=article.id,
    interaction_type='like',
    value=True,
    metadata={'source': 'web_interface'}
)
```

### **Créer une évaluation**

```python
from apps.interactions.models import UserRating

rating = UserRating.objects.create(
    user=request.user,
    content_type=content_type,
    object_id=article.id,
    rating=5,
    review="Article excellent et très informatif !",
    is_public=True
)
```

### **Créer un marque-page**

```python
from apps.interactions.models import UserBookmark

bookmark = UserBookmark.objects.create(
    user=request.user,
    content_type=content_type,
    object_id=article.id,
    folder="Technologie",
    tags=["AI", "Machine Learning", "Python"],
    notes="À relire pour le projet ML",
    is_public=False
)
```

### **Suivre un utilisateur**

```python
from apps.interactions.models import UserFollow

follow = UserFollow.objects.create(
    follower=request.user,
    followed=other_user,
    notifications_enabled=True
)
```

## 🔧 Configuration

### **Types d'interaction disponibles**

```python
INTERACTION_TYPES = [
    # Interactions de base
    ('view', 'Vue'),
    ('read', 'Lu'),
    ('like', 'J\'aime'),
    ('dislike', 'Je n\'aime pas'),
    ('favorite', 'Favori'),
    ('bookmark', 'Marque-page'),
    ('share', 'Partage'),
    ('save', 'Sauvegarde'),
    
    # Interactions de contenu
    ('comment', 'Commentaire'),
    ('rate', 'Évaluation'),
    ('flag', 'Signaler'),
    ('follow', 'Suivre'),
    ('subscribe', 'S\'abonner'),
    
    # Interactions sociales
    ('mention', 'Mention'),
    ('tag', 'Tagger'),
    ('invite', 'Inviter'),
    ('join', 'Rejoindre'),
    ('leave', 'Quitter'),
    
    # Interactions de modération
    ('moderate', 'Modérer'),
    ('approve', 'Approuver'),
    ('reject', 'Rejeter'),
    ('ban', 'Bannir'),
    ('warn', 'Avertir'),
]
```

### **Types d'activité disponibles**

```python
ACTIVITY_TYPES = [
    # Activités de contenu
    ('article_read', 'Article lu'),
    ('article_liked', 'Article aimé'),
    ('article_shared', 'Article partagé'),
    ('comment_posted', 'Commentaire posté'),
    ('rating_given', 'Évaluation donnée'),
    
    # Activités de gestion
    ('feed_added', 'Flux ajouté'),
    ('collection_created', 'Collection créée'),
    ('category_created', 'Catégorie créée'),
    
    # Activités sociales
    ('user_followed', 'Utilisateur suivi'),
    ('invitation_sent', 'Invitation envoyée'),
    ('invitation_accepted', 'Invitation acceptée'),
    
    # Activités système
    ('login', 'Connexion'),
    ('logout', 'Déconnexion'),
    ('password_changed', 'Mot de passe changé'),
    ('profile_updated', 'Profil mis à jour'),
]
```

## 📊 Analytics et Métriques

### **Statistiques automatiques**

Le système met automatiquement à jour les analytics à chaque interaction :

- **Compteurs** : vues, lectures, likes, dislikes, favoris, marques-pages, partages, commentaires, évaluations
- **Moyennes** : notes moyennes calculées automatiquement
- **Métadonnées** : informations contextuelles stockées en JSON

### **Mise à jour des analytics**

```python
# Mise à jour manuelle
analytics = InteractionAnalytics.objects.get(
    content_type=content_type,
    object_id=object_id
)
analytics.update_stats()

# Ou via l'API
POST /api/v1/analytics/update/
{
    "content_type": "content_type_id",
    "object_id": "object_id"
}
```

## 🔐 Permissions et Sécurité

### **Permissions par défaut**

- **Authentification** : Toutes les opérations nécessitent une connexion
- **Propriété** : Les utilisateurs ne peuvent modifier que leurs propres interactions
- **Visibilité** : Contrôle granulaire de la visibilité publique/privée
- **Taux limite** : Limitation à 100 interactions par heure par utilisateur

### **Permissions personnalisées**

```python
class CanCreateInteraction(permissions.BasePermission):
    def has_permission(self, request, view):
        # Vérifications personnalisées
        return request.user.is_authenticated and request.user.is_active

class IsInteractionOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Vérifier la propriété de l'interaction
        return obj.user == request.user
```

## 🚀 Fonctionnalités Avancées

### **Interactions en lot**

```python
POST /api/v1/interactions/bulk/
{
    "interactions": [
        {
            "interaction_type": "view",
            "value": true,
            "content_type": "content_type_id",
            "object_id": "object_id_1"
        },
        {
            "interaction_type": "like",
            "value": true,
            "content_type": "content_type_id",
            "object_id": "object_id_2"
        }
    ]
}
```

### **Flux d'activité social**

```python
GET /api/v1/activities/feed/
# Retourne les activités de l'utilisateur et de ses suivis
# Avec pagination et filtrage par type d'activité
```

### **Suggestions de tags**

```python
GET /api/v1/tags/suggestions/
# Retourne les tags les plus utilisés par l'utilisateur
# Basé sur l'historique d'utilisation
```

## 🔄 Signaux et Automatisation

### **Signaux automatiques**

Le système utilise des signaux Django pour :

1. **Mise à jour des analytics** à chaque interaction
2. **Création d'activités** pour chaque action
3. **Gestion des suivis mutuels** automatique
4. **Notifications** (préparé pour le système de notifications)

### **Exemple de signal**

```python
@receiver(post_save, sender=UserInteraction)
def create_interaction_activity(sender, instance, created, **kwargs):
    if created:
        # Créer automatiquement une activité
        UserActivity.objects.create(
            user=instance.user,
            activity_type='article_liked',
            description=f"A aimé du contenu",
            content_type=instance.content_type,
            object_id=instance.object_id
        )
```

## 🧪 Tests

### **Exécution des tests**

```bash
# Tests unitaires
python manage.py test apps.interactions.tests

# Tests avec couverture
coverage run --source='apps.interactions' manage.py test apps.interactions
coverage report
coverage html
```

### **Types de tests**

- **Tests de modèles** : Validation, contraintes, méthodes
- **Tests d'API** : Endpoints, permissions, sérialisation
- **Tests d'intégration** : Workflows complets
- **Tests de signaux** : Automatisation et réactivité

## 📈 Performance et Optimisation

### **Index de base de données**

```python
class Meta:
    indexes = [
        models.Index(fields=['user', 'interaction_type']),
        models.Index(fields=['content_type', 'object_id', 'interaction_type']),
        models.Index(fields=['created_at']),
        models.Index(fields=['interaction_type', 'created_at']),
    ]
```

### **Optimisations de requêtes**

- **select_related** pour les relations ForeignKey
- **prefetch_related** pour les relations ManyToMany
- **Filtrage** par utilisateur et type d'interaction
- **Pagination** pour les listes longues

### **Cache et agrégation**

```python
# Utilisation du cache Django
from django.core.cache import cache

def get_user_interaction_summary(user):
    cache_key = f"user_interactions_{user.id}"
    summary = cache.get(cache_key)
    
    if not summary:
        # Calculer le résumé
        summary = calculate_interaction_summary(user)
        cache.set(cache_key, summary, 300)  # Cache 5 minutes
    
    return summary
```

## 🔮 Extensions Futures

### **Fonctionnalités prévues**

1. **Notifications en temps réel** via WebSockets
2. **Machine Learning** pour les recommandations
3. **Analytics avancés** avec graphiques et rapports
4. **Intégration sociale** avec partage externe
5. **Gamification** avec badges et points

### **Intégrations possibles**

- **Redis** pour le cache et les sessions
- **Celery** pour le traitement asynchrone
- **Elasticsearch** pour la recherche avancée
- **GraphQL** pour les requêtes complexes

## 📚 Ressources

### **Documentation Django**

- [ContentTypes](https://docs.djangoproject.com/en/stable/ref/contrib/contenttypes/)
- [Signals](https://docs.djangoproject.com/en/stable/topics/signals/)
- [Permissions](https://docs.djangoproject.com/en/stable/topics/auth/customizing/)

### **Documentation DRF**

- [ViewSets](https://www.django-rest-framework.org/api-guide/viewsets/)
- [Permissions](https://www.django-rest-framework.org/api-guide/permissions/)
- [Serializers](https://www.django-rest-framework.org/api-guide/serializers/)

---

**Développé avec ❤️ pour SuprSS**  
*Système d'interactions flexible et extensible pour une expérience utilisateur riche* 