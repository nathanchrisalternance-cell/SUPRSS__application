from django.apps import AppConfig


class NotificationsAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.notifications'
    verbose_name = 'Notifications'
    
    def ready(self):
        """Appelé quand l'application est prête"""
        try:
            import apps.notifications.signals
        except ImportError:
            pass
