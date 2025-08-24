import uuid
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator


class UserManager(BaseUserManager):
    """Manager personnalisé pour le modèle User"""
    
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError('L\'email est obligatoire')
        if not username:
            raise ValueError('Le nom d\'utilisateur est obligatoire')
        
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Le superuser doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Le superuser doit avoir is_superuser=True.')
        
        return self.create_user(email, username, password, **extra_fields)


class User(AbstractUser):
    """Modèle utilisateur personnalisé"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, verbose_name="Adresse email")
    username = models.CharField(
        max_length=150, 
        unique=True, 
        verbose_name="Nom d'utilisateur",
        validators=[
            RegexValidator(
                regex=r'^[a-zA-Z0-9_]+$',
                message='Le nom d\'utilisateur ne peut contenir que des lettres, chiffres et underscores.'
            )
        ]
    )
    first_name = models.CharField(max_length=150, blank=True, verbose_name="Prénom")
    last_name = models.CharField(max_length=150, blank=True, verbose_name="Nom")
    bio = models.TextField(blank=True, verbose_name="Biographie")
    avatar = models.URLField(blank=True, verbose_name="URL de l'avatar")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date de naissance")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Téléphone")
    
    # Champs de statut
    is_active = models.BooleanField(default=True, verbose_name="Compte actif")
    is_verified = models.BooleanField(default=False, verbose_name="Email vérifié")
    email_verification_token = models.UUIDField(null=True, blank=True)
    email_verification_expires = models.DateTimeField(null=True, blank=True)
    
    # Champs de sécurité
    last_login = models.DateTimeField(null=True, blank=True)
    last_activity = models.DateTimeField(null=True, blank=True)
    failed_login_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Dernière modification")
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.email})"
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    def get_short_name(self):
        return self.first_name or self.username
    
    def is_locked(self):
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False
    
    def increment_failed_login(self):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.locked_until = timezone.now() + timezone.timedelta(minutes=30)
        self.save()
    
    def reset_failed_login(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save()
    
    def update_last_activity(self):
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])


class UserPreferences(models.Model):
    """Préférences utilisateur"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    
    # Préférences d'affichage
    theme = models.CharField(
        max_length=20, 
        choices=[
            ('light', 'Clair'),
            ('dark', 'Sombre'),
            ('auto', 'Automatique')
        ],
        default='auto',
        verbose_name="Thème"
    )
    font_size = models.PositiveIntegerField(
        choices=[
            (12, 'Très petit'),
            (14, 'Petit'),
            (16, 'Moyen'),
            (18, 'Grand'),
            (20, 'Très grand')
        ],
        default=16,
        verbose_name="Taille de police"
    )
    language = models.CharField(
        max_length=10,
        choices=[
            ('fr', 'Français'),
            ('en', 'English'),
            ('es', 'Español'),
            ('de', 'Deutsch')
        ],
        default='fr',
        verbose_name="Langue"
    )
    timezone = models.CharField(max_length=50, default='Europe/Paris', verbose_name="Fuseau horaire")
    
    # Préférences de notification
    email_notifications = models.BooleanField(default=True, verbose_name="Notifications par email")
    push_notifications = models.BooleanField(default=True, verbose_name="Notifications push")
    digest_frequency = models.CharField(
        max_length=20,
        choices=[
            ('never', 'Jamais'),
            ('daily', 'Quotidien'),
            ('weekly', 'Hebdomadaire')
        ],
        default='daily',
        verbose_name="Fréquence des résumés"
    )
    
    # Préférences de lecture
    auto_mark_read = models.BooleanField(default=False, verbose_name="Marquer automatiquement comme lu")
    show_images = models.BooleanField(default=True, verbose_name="Afficher les images")
    compact_view = models.BooleanField(default=False, verbose_name="Vue compacte")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Préférence utilisateur"
        verbose_name_plural = "Préférences utilisateur"
    
    def __str__(self):
        return f"Préférences de {self.user.username}"


class OAuthProvider(models.Model):
    """Fournisseurs OAuth2"""
    
    PROVIDER_CHOICES = [
        ('google', 'Google'),
        ('github', 'GitHub'),
        ('microsoft', 'Microsoft'),
        ('facebook', 'Facebook'),
        ('linkedin', 'LinkedIn'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='oauth_providers')
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES, verbose_name="Fournisseur")
    provider_user_id = models.CharField(max_length=255, verbose_name="ID utilisateur du fournisseur")
    access_token = models.TextField(verbose_name="Token d'accès")
    refresh_token = models.TextField(blank=True, verbose_name="Token de rafraîchissement")
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Expire le")
    
    # Informations du profil
    provider_username = models.CharField(max_length=255, blank=True, verbose_name="Nom d'utilisateur du fournisseur")
    provider_email = models.EmailField(blank=True, verbose_name="Email du fournisseur")
    provider_avatar = models.URLField(blank=True, verbose_name="Avatar du fournisseur")
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Fournisseur OAuth"
        verbose_name_plural = "Fournisseurs OAuth"
        unique_together = ['provider', 'provider_user_id']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.provider} - {self.user.username}"
    
    def is_expired(self):
        if not self.expires_at:
            return False
        return self.expires_at <= timezone.now()
    
    def needs_refresh(self):
        if not self.expires_at:
            return False
        # Rafraîchir 5 minutes avant expiration
        return self.expires_at <= timezone.now() + timezone.timedelta(minutes=5)


class EmailVerification(models.Model):
    """Vérification d'email"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_verifications')
    email = models.EmailField(verbose_name="Email à vérifier")
    token = models.UUIDField(unique=True, default=uuid.uuid4)
    is_used = models.BooleanField(default=False, verbose_name="Token utilisé")
    expires_at = models.DateTimeField(verbose_name="Expire le")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Vérification d'email"
        verbose_name_plural = "Vérifications d'email"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Vérification {self.email} - {self.user.username}"
    
    def is_expired(self):
        return self.expires_at <= timezone.now()
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()


class PasswordReset(models.Model):
    """Réinitialisation de mot de passe"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_resets')
    token = models.UUIDField(unique=True, default=uuid.uuid4)
    is_used = models.BooleanField(default=False, verbose_name="Token utilisé")
    expires_at = models.DateTimeField(verbose_name="Expire le")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Réinitialisation de mot de passe"
        verbose_name_plural = "Réinitialisations de mot de passe"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Reset {self.user.username} - {self.created_at}"
    
    def is_expired(self):
        return self.expires_at <= timezone.now()
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()
