from django.apps import AppConfig


class InteractionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.interactions'
    verbose_name = 'Interactions Utilisateur'
    
    def ready(self):
        """Appelé quand l'application est prête"""
        try:
            import apps.interactions.signals  # noqa
        except ImportError:
            pass
