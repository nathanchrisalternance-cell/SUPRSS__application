from django.apps import AppConfig


class CategoriesAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.categories'
    verbose_name = 'Catégories'

    def ready(self):
        import apps.categories.signals
