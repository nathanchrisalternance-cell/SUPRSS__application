# Diagramme de Classe SuprSS - Vue d'ensemble

## Architecture du Système

```mermaid
classDiagram
    %% Package Accounts
    class AbstractUser {
        +username: str
        +first_name: str
        +last_name: str
        +is_active: bool
        +date_joined: datetime
        +last_login: datetime
    }
    
    class User {
        +id: UUID
        +email: str
        +username: str
        +bio: str
        +avatar: URL
        +date_of_birth: date
        +phone: str
        +is_verified: bool
        +last_activity: datetime
        +failed_login_attempts: int
        +locked_until: datetime
        +created_at: datetime
        +updated_at: datetime
        +get_full_name() str
        +is_locked() bool
        +increment_failed_login()
        +reset_failed_login()
        +update_last_activity()
    }
    
    class UserPreferences {
        +id: UUID
        +theme: str
        +font_size: int
        +language: str
        +timezone: str
        +email_notifications: bool
        +push_notifications: bool
        +digest_frequency: str
        +auto_mark_read: bool
        +show_images: bool
        +compact_view: bool
    }
    
    class OAuthProvider {
        +id: UUID
        +provider: str
        +provider_user_id: str
        +access_token: str
        +refresh_token: str
        +expires_at: datetime
        +provider_username: str
        +provider_email: str
        +provider_avatar: URL
        +is_expired() bool
        +needs_refresh() bool
    }
    
    class EmailVerification {
        +id: UUID
        +email: str
        +token: UUID
        +is_used: bool
        +expires_at: datetime
        +is_expired() bool
        +is_valid() bool
    }
    
    class PasswordReset {
        +id: UUID
        +token: UUID
        +is_used: bool
        +expires_at: datetime
        +is_expired() bool
        +is_valid() bool
    }
    
    %% Package Feeds
    class FeedCategory {
        +id: UUID
        +name: str
        +slug: str
        +description: str
        +color: str
        +icon: str
        +parent: FeedCategory
        +is_active: bool
        +get_full_path() str
        +get_descendants() list
        +get_ancestors() list
    }
    
    class FeedSource {
        +id: UUID
        +name: str
        +url: URL
        +description: str
        +language: str
        +country: str
        +timezone: str
        +last_checked: datetime
        +is_active: bool
    }
    
    class Feed {
        +id: UUID
        +title: str
        +url: URL
        +description: str
        +status: str
        +update_frequency: int
        +max_articles: int
        +feed_type: str
        +language: str
        +articles_count: int
        +last_fetch: datetime
        +next_fetch: datetime
        +error_count: int
        +last_error: str
        +is_active: bool
        +update_next_fetch()
        +mark_as_fetched()
        +get_collections_count() int
    }
    
    class FeedCollection {
        +id: UUID
        +is_active: bool
        +added_at: datetime
    }
    
    class FeedSubscription {
        +id: UUID
        +is_active: bool
        +notify_on_new_articles: bool
        +auto_mark_read: bool
        +subscribed_at: datetime
        +last_read: datetime
    }
    
    %% Package Articles
    class Article {
        +id: UUID
        +guid: str
        +title: str
        +description: str
        +content: str
        +content_type: str
        +link: URL
        +image_url: URL
        +audio_url: URL
        +video_url: URL
        +author: str
        +author_email: str
        +published_date: datetime
        +status: str
        +language: str
        +tags: JSON
        +word_count: int
        +reading_time: int
        +view_count: int
        +share_count: int
        +comment_count: int
        +is_recent bool
        +is_popular bool
    }
    
    class ArticleContent {
        +id: UUID
        +content_type: str
        +content: str
        +language: str
        +is_primary: bool
    }
    
    class ArticleInteraction {
        +id: UUID
        +interaction_type: str
        +value: bool
        +metadata: JSON
    }
    
    class ArticleComment {
        +id: UUID
        +content: str
        +is_public: bool
        +is_moderated: bool
        +reply_count int
    }
    
    class ArticleShare {
        +id: UUID
        +share_type: str
        +target: str
        +metadata: JSON
    }
    
    class ArticleCollection {
        +id: UUID
        +is_featured: bool
        +notes: str
        +added_at: datetime
    }
    
    %% Package Collections
    class Collection {
        +id: UUID
        +name: str
        +slug: str
        +description: str
        +visibility: str
        +is_active: bool
        +allow_public_access: bool
        +require_approval: bool
        +color: str
        +icon: str
        +cover_image: URL
        +feeds_count: int
        +articles_count: int
        +members_count: int
        +last_activity: datetime
        +is_owner() bool
        +is_member() bool
        +can_access() bool
        +can_edit() bool
        +update_stats()
    }
    
    class CollectionMember {
        +id: UUID
        +status: str
        +role: str
        +can_read: bool
        +can_add_feeds: bool
        +can_edit_feeds: bool
        +can_delete_feeds: bool
        +can_comment: bool
        +can_edit_collection: bool
        +can_manage_members: bool
        +joined_at: datetime
        +accept()
        +reject()
        +leave()
        +remove()
    }
    
    class CollectionInvitation {
        +id: UUID
        +email: str
        +message: str
        +proposed_role: str
        +status: str
        +token: UUID
        +expires_at: datetime
        +is_expired() bool
        +is_valid() bool
        +accept() CollectionMember
        +reject()
        +cancel()
    }
    
    %% Relations d'héritage
    User --|> AbstractUser
    
    %% Relations de composition
    User ||--|| UserPreferences
    User ||--o{ OAuthProvider
    User ||--o{ EmailVerification
    User ||--o{ PasswordReset
    User ||--o{ Feed : created_by
    User ||--o{ FeedCategory : created_by
    User ||--o{ Collection : created_by
    User ||--o{ FeedSubscription
    User ||--o{ ArticleInteraction
    User ||--o{ ArticleComment
    User ||--o{ ArticleShare
    User ||--o{ ArticleCollection : added_by
    User ||--o{ CollectionMember
    User ||--o{ CollectionInvitation : invited_by
    
    %% Relations Feed
    FeedCategory ||--o{ FeedCategory : parent
    FeedCategory ||--o{ Feed
    FeedSource ||--o{ Feed
    Feed ||--o{ Article
    Feed ||--o{ FeedCollection
    Feed ||--o{ FeedSubscription
    
    %% Relations Article
    Article ||--o{ ArticleContent
    Article ||--o{ ArticleInteraction
    Article ||--o{ ArticleComment
    Article ||--o{ ArticleShare
    Article ||--o{ ArticleCollection
    ArticleComment ||--o{ ArticleComment : parent_comment
    FeedCategory ||--o{ Article : categories
    
    %% Relations Collection
    Collection ||--o{ FeedCollection
    Collection ||--o{ ArticleCollection
    Collection ||--o{ CollectionMember
    Collection ||--o{ CollectionInvitation
    CollectionMember ||--o{ CollectionInvitation : invited_by
```

## Résumé des Packages

### 📱 **Accounts** - Gestion des utilisateurs
- **User** : Modèle utilisateur principal avec authentification et sécurité
- **UserPreferences** : Préférences personnalisées (thème, langue, notifications)
- **OAuthProvider** : Intégration avec les réseaux sociaux
- **EmailVerification** : Vérification des adresses email
- **PasswordReset** : Réinitialisation des mots de passe

### 📰 **Feeds** - Gestion des flux RSS
- **FeedCategory** : Hiérarchie des catégories de flux
- **FeedSource** : Sources des flux (sites web, blogs)
- **Feed** : Flux RSS avec configuration et statistiques
- **FeedCollection** : Association flux-collections
- **FeedSubscription** : Abonnements utilisateur aux flux

### 📄 **Articles** - Contenu des articles RSS
- **Article** : Stockage persistant des articles avec métadonnées
- **ArticleContent** : Versions multiples du contenu
- **ArticleInteraction** : Interactions utilisateur (vues, favoris, etc.)
- **ArticleComment** : Système de commentaires hiérarchique
- **ArticleShare** : Partage d'articles
- **ArticleCollection** : Association articles-collections

### 📚 **Collections** - Organisation thématique
- **Collection** : Groupes thématiques de flux avec permissions
- **CollectionMember** : Membres avec rôles et permissions détaillées
- **CollectionInvitation** : Système d'invitation avec tokens

### 🔄 **Interactions** - À implémenter
- Modèles pour les interactions avancées entre utilisateurs

### 💬 **Messaging** - À implémenter
- Système de messagerie privée entre utilisateurs

### 🔔 **Notifications** - À implémenter
- Système de notifications en temps réel

## Points Clés de l'Architecture

1. **Modularité** : Chaque package a une responsabilité claire
2. **Extensibilité** : Structure prête pour les futures fonctionnalités
3. **Sécurité** : Gestion des permissions et authentification robuste
4. **Performance** : Indexation et relations optimisées
5. **Flexibilité** : Support multi-langue et multi-thème 