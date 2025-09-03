from rest_framework import status, generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import login, logout
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.db import models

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


class AuthViewSet(viewsets.GenericViewSet):
    """ViewSet pour l'authentification"""
    
    permission_classes = [AllowAny,]
    
    @action(detail=False, methods=['post'], serializer_class=UserCreateSerializer)
    def register(self, request):
        """Inscription d'un nouvel utilisateur"""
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
    
    @action(detail=False, methods=['post'], serializer_class=LoginSerializer)
    def login(self, request):
        """Connexion utilisateur"""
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
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """Déconnexion utilisateur"""
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logout(request)
            return Response({'message': 'Déconnexion réussie'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], serializer_class=RequestEmailVerificationSerializer)
    def request_verification(self, request):
        """Demander une vérification d'email"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
                if not user.is_verified:
                    self._send_verification_email(user)
                    return Response({
                        'message': 'Email de vérification envoyé'
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({
                        'message': 'Cet email est déjà vérifié'
                    }, status=status.HTTP_400_BAD_REQUEST)
            except User.DoesNotExist:
                return Response({
                    'message': 'Aucun utilisateur trouvé avec cet email'
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], serializer_class=EmailVerificationSerializer)
    def verify_email(self, request):
        """Vérifier un email avec un token"""
        token = request.data.get('token')
        if not token:
            return Response({'error': 'Token requis'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            verification = EmailVerification.objects.get(token=token, is_used=False)
            if verification.is_expired():
                return Response({'error': 'Token expiré'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Marquer l'email comme vérifié
            user = verification.user
            user.is_verified = True
            user.save()
            
            # Marquer le token comme utilisé
            verification.is_used = True
            verification.save()
            
            return Response({'message': 'Email vérifié avec succès'}, status=status.HTTP_200_OK)
        
        except EmailVerification.DoesNotExist:
            return Response({'error': 'Token invalide'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], serializer_class=PasswordResetRequestSerializer)
    def request_password_reset(self, request):
        """Demander une réinitialisation de mot de passe"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
                self._send_password_reset_email(user)
                return Response({
                    'message': 'Email de réinitialisation envoyé'
                }, status=status.HTTP_200_OK)
            except User.DoesNotExist:
                return Response({
                    'message': 'Si cet email existe, un lien de réinitialisation a été envoyé'
                }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], serializer_class=PasswordResetConfirmSerializer)
    def confirm_password_reset(self, request):
        """Confirmer une réinitialisation de mot de passe"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            new_password = serializer.validated_data['new_password']
            
            try:
                reset_request = PasswordReset.objects.get(token=token, is_used=False)
                if reset_request.is_expired():
                    return Response({'error': 'Token expiré'}, status=status.HTTP_400_BAD_REQUEST)
                
                # Changer le mot de passe
                user = reset_request.user
                user.set_password(new_password)
                user.save()
                
                # Marquer le token comme utilisé
                reset_request.is_used = True
                reset_request.save()
                
                return Response({'message': 'Mot de passe modifié avec succès'}, status=status.HTTP_200_OK)
            
            except PasswordReset.DoesNotExist:
                return Response({'error': 'Token invalide'}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _send_verification_email(self, user):
        """Envoyer un email de vérification"""
        # Créer ou récupérer le token de vérification
        verification, created = EmailVerification.objects.get_or_create(
            user=user,
            email=user.email,
            defaults={
                'expires_at': timezone.now() + timezone.timedelta(hours=24)
            }
        )
        
        if not created:
            verification.expires_at = timezone.now() + timezone.timedelta(hours=24)
            verification.save()
        
        # TODO: Implémenter l'envoi d'email
        # send_mail(
        #     'Vérifiez votre email - SUPRSS',
        #     f'Cliquez sur ce lien pour vérifier votre email: {settings.FRONTEND_URL}/verify-email?token={verification.token}',
        #     settings.DEFAULT_FROM_EMAIL,
        #     [user.email],
        #     fail_silently=False,
        # )
    
    def _send_password_reset_email(self, user):
        """Envoyer un email de réinitialisation de mot de passe"""
        # Créer ou récupérer le token de réinitialisation
        reset_request, created = PasswordReset.objects.get_or_create(
            user=user,
            defaults={
                'expires_at': timezone.now() + timezone.timedelta(hours=1)
            }
        )
        
        if not created:
            reset_request.expires_at = timezone.now() + timezone.timedelta(hours=1)
            reset_request.save()
        
        # TODO: Implémenter l'envoi d'email
        # send_mail(
        #     'Réinitialisation de mot de passe - SUPRSS',
        #     f'Cliquez sur ce lien pour réinitialiser votre mot de passe: {settings.FRONTEND_URL}/reset-password?token={reset_request.token}',
        #     settings.DEFAULT_FROM_EMAIL,
        #     [user.email],
        #     fail_silently=False,
        # )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des utilisateurs"""
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsUserOrAdminForList]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'profile':
            return UserProfileSerializer
        return UserSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Récupérer le profil de l'utilisateur connecté"""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get', 'patch'], permission_classes=[IsAuthenticated])
    def profile(self, request):
        """GET: profil complet, PATCH: mise à jour partielle du profil"""
        if request.method.lower() == 'patch':
            serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(UserSerializer(request.user).data)
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'], permission_classes=[IsAuthenticated])
    def update_profile(self, request):
        """Mettre à jour le profil de l'utilisateur connecté"""
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Profil mis à jour avec succès',
                'user': UserSerializer(request.user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        """Changer le mot de passe de l'utilisateur connecté"""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response({'message': 'Mot de passe modifié avec succès'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def search(self, request):
        """Rechercher des utilisateurs par nom, prénom, email ou nom d'utilisateur"""
        query = request.query_params.get('q', '').strip()
        limit = int(request.query_params.get('limit', 10))
        
        if not query:
            return Response({'results': []})
        
        # Recherche dans username, first_name, last_name, email
        users = User.objects.filter(
            models.Q(username__icontains=query) |
            models.Q(first_name__icontains=query) |
            models.Q(last_name__icontains=query) |
            models.Q(email__icontains=query)
        ).exclude(id=request.user.id)  # Exclure l'utilisateur connecté
        
        # Limiter le nombre de résultats
        users = users[:limit]
        
        serializer = UserSerializer(users, many=True)
        return Response({
            'results': serializer.data,
            'count': len(serializer.data)
        })


class UserPreferencesViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des préférences utilisateur"""
    
    serializer_class = UserPreferencesSerializer
    permission_classes = [IsUserOrReadOnly]
    
    def get_queryset(self):
        # Gérer le cas Swagger
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset.model.objects.none()
        
        return UserPreferences.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_preferences(self, request):
        """Récupérer les préférences de l'utilisateur connecté"""
        preferences, created = UserPreferences.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(preferences)
        return Response(serializer.data)


class OAuthProviderViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des fournisseurs OAuth"""
    
    serializer_class = OAuthProviderSerializer
    permission_classes = [IsAuthenticated, CanManageOAuth]
    
    def get_queryset(self):
        return OAuthProvider.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['post'], serializer_class=OAuthLoginSerializer)
    def login(self, request):
        """Connexion via OAuth"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # TODO: Implémenter la logique OAuth complète
            # Pour l'instant, on simule une connexion réussie
            
            provider = serializer.validated_data['provider']
            provider_user_id = serializer.validated_data['provider_user_id']
            
            # Vérifier si l'utilisateur existe déjà
            try:
                oauth_provider = OAuthProvider.objects.get(
                    provider=provider,
                    provider_user_id=provider_user_id
                )
                user = oauth_provider.user
            except OAuthProvider.DoesNotExist:
                # Créer un nouvel utilisateur ou lier à un compte existant
                # TODO: Implémenter cette logique
                return Response({
                    'error': 'Compte OAuth non trouvé. Veuillez d\'abord lier votre compte.'
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Créer les tokens JWT
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'message': f'Connexion via {provider} réussie',
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
