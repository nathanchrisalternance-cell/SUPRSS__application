"""
Exemple d'utilisation des décorateurs Swagger dans les vues d'authentification
Ce fichier montre comment documenter les API avec drf-yasg
"""

from rest_framework import status, generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login, logout
from django.utils import timezone

from .models import User, UserPreferences, OAuthProvider, EmailVerification, PasswordReset
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer, UserProfileSerializer,
    ChangePasswordSerializer, LoginSerializer, UserPreferencesSerializer,
    OAuthProviderSerializer, OAuthLoginSerializer, EmailVerificationSerializer,
    RequestEmailVerificationSerializer, PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer
)
from .permissions import (
    IsUserOrReadOnly, IsUserOrAdmin, IsUserOrAdminForList, CanManageOAuth,
    IsNotAuthenticated, IsAuthenticatedAndVerified, IsAuthenticatedAndActive
)

# Import des décorateurs Swagger personnalisés
from config.swagger_config import (
    accounts_schema, REQUEST_SCHEMAS, RESPONSE_SCHEMAS, ERROR_RESPONSES,
    PAGINATION_PARAMETERS, SEARCH_PARAMETERS
)
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class AuthViewSetSwaggerExample(viewsets.GenericViewSet):
    """ViewSet pour l'authentification avec documentation Swagger complète"""
    
    permission_classes = [AllowAny,]
    
    @accounts_schema(
        operation_description="""
        ## 🔐 Inscription d'un nouvel utilisateur
        
        Crée un nouveau compte utilisateur avec les informations fournies.
        
        ### 📋 Processus d'inscription :
        1. Validation des données d'entrée
        2. Vérification de l'unicité du nom d'utilisateur et email
        3. Création du compte utilisateur
        4. Création des préférences par défaut
        5. Envoi d'un email de vérification
        6. Retour des tokens JWT d'authentification
        
        ### ⚠️ Notes importantes :
        - Le mot de passe doit contenir au moins 8 caractères
        - L'email doit être unique dans le système
        - Le nom d'utilisateur ne peut contenir que des lettres, chiffres et underscores
        """,
        request_body=REQUEST_SCHEMAS['UserCreate'],
        responses={
            201: RESPONSE_SCHEMAS['UserCreateResponse'],
            400: ERROR_RESPONSES['400'],
            429: ERROR_RESPONSES['429']
        },
        operation_summary="Inscription d'un nouvel utilisateur",
        operation_id="user_register"
    )
    @action(detail=False, methods=['post'], serializer_class=UserCreateSerializer)
    def register(self, request):
        """Inscription d'un nouvel utilisateur avec documentation Swagger"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Créer les tokens JWT
            refresh = RefreshToken.for_user(user)
            
            # Envoyer l'email de vérification
            self._send_verification_email(user)
            
            return Response({
                'message': 'Utilisateur créé avec succès. Vérifiez votre email.',
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @accounts_schema(
        operation_description="""
        ## 🔑 Connexion utilisateur
        
        Authentifie un utilisateur avec ses identifiants et retourne les tokens JWT.
        
        ### 📋 Processus de connexion :
        1. Validation des identifiants
        2. Vérification du statut du compte (actif, non verrouillé)
        3. Réinitialisation des tentatives de connexion échouées
        4. Mise à jour de la dernière activité
        5. Génération des tokens JWT
        6. Retour des informations utilisateur et tokens
        
        ### 🔒 Sécurité :
        - Le compte est verrouillé après 5 tentatives de connexion échouées
        - Le verrouillage dure 30 minutes
        - Les tokens JWT expirent selon la configuration
        """,
        request_body=REQUEST_SCHEMAS['UserLogin'],
        responses={
            200: RESPONSE_SCHEMAS['UserLoginResponse'],
            400: ERROR_RESPONSES['400'],
            401: ERROR_RESPONSES['401'],
            429: ERROR_RESPONSES['429']
        },
        operation_summary="Connexion utilisateur",
        operation_id="user_login"
    )
    @action(detail=False, methods=['post'], serializer_class=LoginSerializer)
    def login(self, request):
        """Connexion utilisateur avec documentation Swagger"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Réinitialiser les tentatives de connexion échouées
            user.reset_failed_login()
            
            # Mettre à jour la dernière activité
            user.update_last_activity()
            
            # Créer les tokens JWT
            refresh = RefreshToken.for_user(user)
            
            # Connexion Django (pour la compatibilité)
            login(request, user)
            
            return Response({
                'message': 'Connexion réussie',
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @accounts_schema(
        operation_description="""
        ## 🚪 Déconnexion utilisateur
        
        Déconnecte l'utilisateur actuel et invalide ses tokens JWT.
        
        ### 📋 Processus de déconnexion :
        1. Vérification de l'authentification
        2. Blacklist du token de rafraîchissement
        3. Déconnexion de la session Django
        4. Nettoyage des cookies de session
        
        ### ⚠️ Notes importantes :
        - Nécessite une authentification valide
        - Le token de rafraîchissement est ajouté à la blacklist
        - La session Django est fermée
        """,
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'refresh_token': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Token de rafraîchissement à invalider',
                    example='eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description='Déconnexion réussie',
                examples={
                    'application/json': {
                        'message': 'Déconnexion réussie'
                    }
                }
            ),
            400: ERROR_RESPONSES['400'],
            401: ERROR_RESPONSES['401']
        },
        operation_summary="Déconnexion utilisateur",
        operation_id="user_logout"
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """Déconnexion utilisateur avec documentation Swagger"""
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logout(request)
            return Response({'message': 'Déconnexion réussie'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @accounts_schema(
        operation_description="""
        ## 📧 Demande de vérification d'email
        
        Envoie un email de vérification à l'adresse spécifiée.
        
        ### 📋 Processus :
        1. Validation de l'adresse email
        2. Vérification que l'utilisateur existe
        3. Génération d'un token de vérification unique
        4. Envoi de l'email avec le lien de vérification
        5. Stockage du token avec expiration
        
        ### ⏰ Expiration :
        - Le token expire après 24 heures
        - Un seul token actif par utilisateur à la fois
        """,
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['email'],
            properties={
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    format=openapi.FORMAT_EMAIL,
                    description='Adresse email à vérifier',
                    example='john@example.com'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description='Email de vérification envoyé',
                examples={
                    'application/json': {
                        'message': 'Email de vérification envoyé avec succès'
                    }
                }
            ),
            400: ERROR_RESPONSES['400'],
            404: ERROR_RESPONSES['404']
        },
        operation_summary="Demande de vérification d'email",
        operation_id="request_email_verification"
    )
    @action(detail=False, methods=['post'], serializer_class=RequestEmailVerificationSerializer)
    def request_verification(self, request):
        """Demande de vérification d'email avec documentation Swagger"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            
            try:
                user = User.objects.get(email=email)
                self._send_verification_email(user)
                
                return Response({
                    'message': 'Email de vérification envoyé avec succès'
                }, status=status.HTTP_200_OK)
            except User.DoesNotExist:
                return Response({
                    'error': 'Aucun utilisateur trouvé avec cette adresse email'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _send_verification_email(self, user):
        """Envoie un email de vérification à l'utilisateur"""
        # Logique d'envoi d'email (à implémenter)
        pass


class UserViewSetSwaggerExample(viewsets.ModelViewSet):
    """ViewSet pour la gestion des utilisateurs avec documentation Swagger"""
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsUserOrAdmin]
    
    @accounts_schema(
        operation_description="""
        ## 👤 Récupération du profil utilisateur
        
        Récupère les informations complètes du profil de l'utilisateur connecté.
        
        ### 📋 Informations retournées :
        - Données de base (nom, email, bio, etc.)
        - Préférences utilisateur (thème, langue, notifications)
        - Fournisseurs OAuth connectés
        - Statistiques (collections, flux)
        - Métadonnées (dates de création, dernière activité)
        
        ### 🔒 Permissions :
        - L'utilisateur peut voir son propre profil
        - Les administrateurs peuvent voir tous les profils
        """,
        responses={
            200: UserProfileSerializer,
            401: ERROR_RESPONSES['401'],
            403: ERROR_RESPONSES['403'],
            404: ERROR_RESPONSES['404']
        },
        operation_summary="Récupération du profil utilisateur",
        operation_id="get_user_profile"
    )
    @action(detail=False, methods=['get'], serializer_class=UserProfileSerializer)
    def profile(self, request):
        """Récupération du profil utilisateur avec documentation Swagger"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @accounts_schema(
        operation_description="""
        ## ✏️ Mise à jour du profil utilisateur
        
        Met à jour les informations du profil de l'utilisateur connecté.
        
        ### 📋 Champs modifiables :
        - Informations personnelles (prénom, nom, bio)
        - Avatar et photo de profil
        - Date de naissance et téléphone
        - Préférences utilisateur
        
        ### ⚠️ Restrictions :
        - L'email et le nom d'utilisateur ne peuvent pas être modifiés
        - Certains champs nécessitent une vérification
        """,
        request_body=UserUpdateSerializer,
        responses={
            200: UserSerializer,
            400: ERROR_RESPONSES['400'],
            401: ERROR_RESPONSES['401'],
            403: ERROR_RESPONSES['403']
        },
        operation_summary="Mise à jour du profil utilisateur",
        operation_id="update_user_profile"
    )
    @action(detail=False, methods=['put', 'patch'], serializer_class=UserUpdateSerializer)
    def update_profile(self, request):
        """Mise à jour du profil utilisateur avec documentation Swagger"""
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @accounts_schema(
        operation_description="""
        ## 🔒 Changement de mot de passe
        
        Permet à l'utilisateur de changer son mot de passe.
        
        ### 📋 Processus :
        1. Vérification du mot de passe actuel
        2. Validation du nouveau mot de passe
        3. Confirmation du nouveau mot de passe
        4. Mise à jour du mot de passe
        5. Invalidation des sessions existantes
        
        ### 🔐 Sécurité :
        - Le mot de passe actuel doit être correct
        - Le nouveau mot de passe doit respecter les règles de sécurité
        - Les deux mots de passe doivent correspondre
        """,
        request_body=ChangePasswordSerializer,
        responses={
            200: openapi.Response(
                description='Mot de passe changé avec succès',
                examples={
                    'application/json': {
                        'message': 'Mot de passe changé avec succès'
                    }
                }
            ),
            400: ERROR_RESPONSES['400'],
            401: ERROR_RESPONSES['401']
        },
        operation_summary="Changement de mot de passe",
        operation_id="change_user_password"
    )
    @action(detail=False, methods=['post'], serializer_class=ChangePasswordSerializer)
    def change_password(self, request):
        """Changement de mot de passe avec documentation Swagger"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            
            # Vérifier le mot de passe actuel
            if not user.check_password(serializer.validated_data['current_password']):
                return Response({
                    'error': 'Le mot de passe actuel est incorrect'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Changer le mot de passe
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'message': 'Mot de passe changé avec succès'
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @accounts_schema(
        operation_description="""
        ## 📋 Liste des utilisateurs (Admin uniquement)
        
        Récupère la liste de tous les utilisateurs du système.
        
        ### 📋 Fonctionnalités :
        - Pagination des résultats
        - Filtrage par statut et date
        - Recherche textuelle
        - Tri par différents critères
        
        ### 🔒 Permissions :
        - Administrateurs uniquement
        - Informations sensibles masquées
        """,
        manual_parameters=[
            *PAGINATION_PARAMETERS,
            *SEARCH_PARAMETERS,
            openapi.Parameter(
                'is_active',
                openapi.IN_QUERY,
                description='Filtrer par statut actif',
                type=openapi.TYPE_BOOLEAN
            ),
            openapi.Parameter(
                'is_verified',
                openapi.IN_QUERY,
                description='Filtrer par statut de vérification',
                type=openapi.TYPE_BOOLEAN
            )
        ],
        responses={
            200: openapi.Response(
                description='Liste des utilisateurs',
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'count': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'next': openapi.Schema(type=openapi.TYPE_STRING, nullable=True),
                        'previous': openapi.Schema(type=openapi.TYPE_STRING, nullable=True),
                        'results': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=UserSerializer
                        )
                    }
                )
            ),
            401: ERROR_RESPONSES['401'],
            403: ERROR_RESPONSES['403']
        },
        operation_summary="Liste des utilisateurs (Admin)",
        operation_id="list_users"
    )
    def list(self, request, *args, **kwargs):
        """Liste des utilisateurs avec documentation Swagger"""
        return super().list(request, *args, **kwargs) 