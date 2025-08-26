"""
Configuration personnalisée pour drf-yasg
Définit des schémas et exemples personnalisés pour l'API SuprSS
"""

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status


# Paramètres communs pour la pagination et le filtrage
PAGINATION_PARAMETERS = [
    openapi.Parameter(
        'page',
        openapi.IN_QUERY,
        description='Numéro de page',
        type=openapi.TYPE_INTEGER,
        example=1
    ),
    openapi.Parameter(
        'page_size',
        openapi.IN_QUERY,
        description='Nombre d\'éléments par page (max 100)',
        type=openapi.TYPE_INTEGER,
        example=20
    )
]

SEARCH_PARAMETERS = [
    openapi.Parameter(
        'search',
        openapi.IN_QUERY,
        description='Terme de recherche textuelle',
        type=openapi.TYPE_STRING,
        example='intelligence artificielle'
    ),
    openapi.Parameter(
        'ordering',
        openapi.IN_QUERY,
        description='Tri des résultats (préfixer avec - pour l\'ordre décroissant)',
        type=openapi.TYPE_STRING,
        example='-created_at'
    )
]

FILTER_PARAMETERS = [
    openapi.Parameter(
        'is_active',
        openapi.IN_QUERY,
        description='Filtrer par statut actif',
        type=openapi.TYPE_BOOLEAN,
        example=True
    ),
    openapi.Parameter(
        'created_after',
        openapi.IN_QUERY,
        description='Filtrer par date de création (format: YYYY-MM-DD)',
        type=openapi.TYPE_STRING,
        example='2024-01-01'
    ),
    openapi.Parameter(
        'created_before',
        openapi.IN_QUERY,
        description='Filtrer par date de création (format: YYYY-MM-DD)',
        type=openapi.TYPE_STRING,
        example='2024-12-31'
    )
]


# Exemples de réponses d'erreur
ERROR_RESPONSES = {
    '400': openapi.Response(
        description='Erreur de validation',
        examples={
            'application/json': {
                'error': 'validation_error',
                'message': 'Les données fournies sont invalides',
                'details': {
                    'username': ['Ce nom d\'utilisateur est déjà utilisé.'],
                    'email': ['Cette adresse email est déjà utilisée.']
                }
            }
        }
    ),
    '401': openapi.Response(
        description='Erreur d\'authentification',
        examples={
            'application/json': {
                'error': 'authentication_error',
                'message': 'Identifiants invalides'
            }
        }
    ),
    '403': openapi.Response(
        description='Erreur de permission',
        examples={
            'application/json': {
                'error': 'permission_error',
                'message': 'Vous n\'avez pas les permissions nécessaires'
            }
        }
    ),
    '404': openapi.Response(
        description='Ressource non trouvée',
        examples={
            'application/json': {
                'error': 'not_found',
                'message': 'La ressource demandée n\'existe pas'
            }
        }
    ),
    '429': openapi.Response(
        description='Trop de requêtes',
        examples={
            'application/json': {
                'error': 'rate_limit_exceeded',
                'message': 'Vous avez dépassé la limite de requêtes'
            }
        }
    ),
    '500': openapi.Response(
        description='Erreur serveur',
        examples={
            'application/json': {
                'error': 'server_error',
                'message': 'Une erreur interne s\'est produite'
            }
        }
    )
}


# Schémas de réponses personnalisés
RESPONSE_SCHEMAS = {
    # Réponses d'authentification
    'UserCreateResponse': openapi.Response(
        description='Utilisateur créé avec succès',
        examples={
            'application/json': {
                'message': 'Utilisateur créé avec succès. Vérifiez votre email.',
                'user': {
                    'id': 'uuid',
                    'username': 'john_doe',
                    'email': 'john@example.com',
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'is_active': True,
                    'is_verified': False,
                    'created_at': '2024-01-15T10:30:00Z'
                },
                'tokens': {
                    'access': 'jwt_access_token',
                    'refresh': 'jwt_refresh_token'
                }
            }
        }
    ),
    
    'UserLoginResponse': openapi.Response(
        description='Connexion réussie',
        examples={
            'application/json': {
                'message': 'Connexion réussie',
                'user': {
                    'id': 'uuid',
                    'username': 'john_doe',
                    'email': 'john@example.com',
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'is_active': True,
                    'is_verified': True,
                    'last_login': '2024-01-15T10:30:00Z'
                },
                'tokens': {
                    'access': 'jwt_access_token',
                    'refresh': 'jwt_refresh_token'
                }
            }
        }
    ),
    
    # Réponses de flux RSS
    'FeedCreateResponse': openapi.Response(
        description='Flux RSS créé avec succès',
        examples={
            'application/json': {
                'id': 'uuid',
                'title': 'TechCrunch',
                'url': 'https://techcrunch.com/feed/',
                'description': 'Actualités technologiques et startups',
                'status': 'pending',
                'update_frequency': 60,
                'max_articles': 100,
                'created_by': 'uuid',
                'created_at': '2024-01-15T10:30:00Z'
            }
        }
    ),
    
    # Réponses d'articles
    'ArticleListResponse': openapi.Response(
        description='Liste des articles',
        examples={
            'application/json': {
                'count': 150,
                'next': 'http://localhost:8000/api/v1/articles/?page=2',
                'previous': None,
                'results': [
                    {
                        'id': 'uuid',
                        'title': 'L\'intelligence artificielle révolutionne la médecine',
                        'description': 'Nouvelles avancées en IA médicale...',
                        'author': 'Dr. Smith',
                        'published_date': '2024-01-15T10:30:00Z',
                        'feed': {
                            'id': 'uuid',
                            'title': 'TechCrunch',
                            'url': 'https://techcrunch.com/feed/'
                        },
                        'view_count': 1250,
                        'comment_count': 23
                    }
                ]
            }
        }
    ),
    
    # Réponses de collections
    'CollectionCreateResponse': openapi.Response(
        description='Collection créée avec succès',
        examples={
            'application/json': {
                'id': 'uuid',
                'name': 'Technologie & Innovation',
                'slug': 'technologie-innovation',
                'description': 'Collection dédiée aux actualités technologiques',
                'visibility': 'shared',
                'color': '#007bff',
                'icon': 'fas fa-microchip',
                'created_by': 'uuid',
                'created_at': '2024-01-15T10:30:00Z'
            }
        }
    )
}


# Décorateurs personnalisés pour les vues
def accounts_schema(**kwargs):
    """Décorateur pour les endpoints d'authentification et utilisateurs"""
    return swagger_auto_schema(
        tags=['accounts'],
        **kwargs
    )


def feeds_schema(**kwargs):
    """Décorateur pour les endpoints de gestion des flux RSS"""
    return swagger_auto_schema(
        tags=['feeds'],
        **kwargs
    )


def articles_schema(**kwargs):
    """Décorateur pour les endpoints de gestion des articles"""
    return swagger_auto_schema(
        tags=['articles'],
        **kwargs
    )


def collections_schema(**kwargs):
    """Décorateur pour les endpoints de gestion des collections"""
    return swagger_auto_schema(
        tags=['collections'],
        **kwargs
    )


def categories_schema(**kwargs):
    """Décorateur pour les endpoints de gestion des catégories"""
    return swagger_auto_schema(
        tags=['categories'],
        **kwargs
    )


# Schémas de requêtes personnalisés
REQUEST_SCHEMAS = {
    'UserCreate': openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['username', 'email', 'password', 'password_confirm'],
        properties={
            'username': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Nom d\'utilisateur unique',
                example='john_doe',
                max_length=150
            ),
            'email': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_EMAIL,
                description='Adresse email unique',
                example='john@example.com'
            ),
            'first_name': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Prénom',
                example='John',
                max_length=150
            ),
            'last_name': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Nom de famille',
                example='Doe',
                max_length=150
            ),
            'password': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Mot de passe (min 8 caractères)',
                example='securepassword123',
                min_length=8
            ),
            'password_confirm': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Confirmation du mot de passe',
                example='securepassword123'
            ),
            'bio': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Biographie de l\'utilisateur',
                example='Passionné de technologie et de RSS'
            ),
            'phone': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Numéro de téléphone',
                example='+33123456789',
                max_length=20
            )
        }
    ),
    
    'UserLogin': openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['email', 'password'],
        properties={
            'email': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_EMAIL,
                description='Adresse email',
                example='john@example.com'
            ),
            'password': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Mot de passe',
                example='securepassword123'
            )
        }
    ),
    
    'FeedCreate': openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['title', 'url'],
        properties={
            'title': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Titre du flux RSS',
                example='TechCrunch',
                max_length=200
            ),
            'url': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_URI,
                description='URL du flux RSS',
                example='https://techcrunch.com/feed/',
                max_length=500
            ),
            'description': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Description du flux',
                example='Actualités technologiques et startups'
            ),
            'category': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_UUID,
                description='ID de la catégorie (optionnel)',
                example='uuid-category-id'
            ),
            'update_frequency': openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description='Fréquence de mise à jour en minutes',
                example=60,
                enum=[5, 15, 30, 60, 180, 360, 720, 1440]
            ),
            'max_articles': openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description='Nombre maximum d\'articles à conserver',
                example=100,
                minimum=1,
                maximum=1000
            )
        }
    ),
    
    'CollectionCreate': openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['name'],
        properties={
            'name': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Nom de la collection',
                example='Technologie & Innovation',
                max_length=255
            ),
            'description': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Description de la collection',
                example='Collection dédiée aux actualités technologiques et innovations'
            ),
            'visibility': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Visibilité de la collection',
                example='shared',
                enum=['private', 'shared', 'public']
            ),
            'color': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Couleur de la collection (format hexadécimal)',
                example='#007bff',
                pattern='^#[0-9A-Fa-f]{6}$'
            ),
            'icon': openapi.Schema(
                type=openapi.TYPE_STRING,
                description='Icône de la collection',
                example='fas fa-microchip',
                max_length=50
            )
        }
    )
}


# Configuration des composants de sécurité
SECURITY_SCHEMES = {
    'Bearer': {
        'type': 'http',
        'scheme': 'bearer',
        'bearerFormat': 'JWT',
        'description': 'JWT token obtenu lors de la connexion'
    }
}


# Configuration des serveurs
SERVERS = [
    {
        'url': 'http://localhost:8000',
        'description': 'Serveur de développement local'
    },
    {
        'url': 'https://api.suprss.com',
        'description': 'Serveur de production'
    },
    {
        'url': 'https://staging-api.suprss.com',
        'description': 'Serveur de staging'
    }
] 