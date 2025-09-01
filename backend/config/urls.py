
from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django_prometheus import exports


from prometheus_client import generate_latest
from django.http import HttpResponse


def metrics_view(request):
    """Expose Prometheus metrics, including log counters."""
    metrics = generate_latest()  # Generate all Prometheus metrics
    return HttpResponse(metrics, content_type='text/plain')


# Configuration de la documentation Swagger
schema_view = get_schema_view(
    openapi.Info(
        title="SuprSS API",
        default_version='v1',
        description="""
        # 🚀 API SuprSS - Gestion de Flux RSS
        
        ## 📋 Description
        
        API complète pour la gestion de flux RSS et d'articles avec système d'authentification, 
        catégorisation hiérarchique, collections thématiques et interactions utilisateur.
        
        ## 🔑 Authentification
        
        L'API utilise l'authentification JWT (JSON Web Tokens). Pour accéder aux endpoints protégés :
        
        1. **Inscription** : `POST /api/v1/accounts/register/`
        2. **Connexion** : `POST /api/v1/accounts/login/`
        3. **Utilisation** : Inclure le token dans le header `Authorization: Bearer <token>`
        
        ## 📚 Endpoints Principaux
        
        ### 🔐 **Accounts** - Gestion des utilisateurs
        - Inscription et connexion
        - Gestion des profils et préférences
        - Intégration OAuth2
        - Vérification email et réinitialisation de mot de passe
        
        ### 📰 **Feeds** - Gestion des flux RSS
        - Création et gestion de flux RSS
        - Catégorisation hiérarchique
        - Surveillance et mise à jour automatique
        - Gestion des sources et métadonnées
        
        ### 📄 **Articles** - Contenu des articles
        - Stockage persistant des articles RSS
        - Système de commentaires hiérarchique
        - Interactions utilisateur (favoris, partages, etc.)
        - Gestion des versions de contenu
        
        ### 📚 **Collections** - Organisation thématique
        - Création de collections thématiques
        - Gestion des permissions et rôles
        - Système d'invitation et de collaboration
        - Organisation des flux et articles
        
        ### 🏷️ **Categories** - Système de catégorisation
        - Hiérarchie des catégories
        - Gestion des permissions par catégorie
        - Organisation des flux et articles
        
        ## 🛠️ Technologies
        
        - **Backend** : Django 5.2 + Django REST Framework
        - **Base de données** : SQLite (dev) / PostgreSQL (prod)
        - **Authentification** : JWT (JSON Web Tokens)
        - **Traitement asynchrone** : Celery + Redis
        - **Documentation** : OpenAPI 3.0 (Swagger)
        
        ## 🔍 Fonctionnalités Avancées
        
        - **Recherche textuelle** : Recherche avancée dans les articles
        - **Filtrage** : Par catégorie, flux, statut, date
        - **Pagination** : Gestion intelligente des résultats
        - **Permissions** : Système de rôles et permissions granulaire
        - **Notifications** : Système de notifications en temps réel (à venir)
        - **Messagerie** : Communication entre utilisateurs (à venir)
        
        ## 📖 Utilisation
        
        1. **Explorer l'API** : Utilisez cette interface Swagger pour tester les endpoints
        2. **Authentification** : Commencez par créer un compte ou vous connecter
        3. **Gestion des flux** : Ajoutez vos flux RSS préférés
        4. **Organisation** : Créez des collections thématiques
        5. **Interaction** : Commentez, partagez et interagissez avec les articles
        
        ## 🚧 Développement
        
        Cette API est conçue pour être extensible et modulaire. Les packages suivants sont en cours de développement :
        - **Interactions** : Système d'interactions avancées entre utilisateurs
        - **Messaging** : Messagerie privée entre utilisateurs
        - **Notifications** : Notifications push et email en temps réel
        
        ---
        
        **Version** : 1.0.0  
        **Contact** : support@suprss.com  
        **Documentation** : https://docs.suprss.com
        """,
        terms_of_service="https://suprss.com/terms/",
        contact=openapi.Contact(
            email="support@suprss.com",
            name="Support SuprSS",
            url="https://suprss.com/support"
        ),
        license=openapi.License(
            name="MIT License",
            url="https://opensource.org/licenses/MIT"
        ),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API URLs
    path('api/v1/', include('apps.accounts.urls')),
    path('api/v1/', include('apps.collections.urls')),
    path('api/v1/', include('apps.feeds.urls')),
    path('api/v1/', include('apps.articles.urls')),
    path('api/v1/', include('apps.categories.urls')),
    path('api/v1/', include('apps.interactions.urls')),
    path('api/v1/', include('apps.messaging.urls')),
    path('api/v1/', include('apps.notifications.urls')),
    
    # Documentation Swagger/OpenAPI
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', 
            schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='api-docs'),
    
    # path('metrics/', exports.ExportToDjangoView, name='prometheus-metrics'),
    path('', include('django_prometheus.urls')),
    path('metrics/', metrics_view, name='metrics'),
]
