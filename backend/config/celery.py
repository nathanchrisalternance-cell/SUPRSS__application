import os
from celery import Celery
from django.conf import settings

# Définir le module de paramètres Django par défaut pour Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Créer l'instance Celery
app = Celery('suprss')

# Charger la configuration depuis les paramètres Django
app.config_from_object('django.conf:settings', namespace='CELERY')

# Découvrir automatiquement les tâches dans les apps Django
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)

# Configuration des tâches périodiques (Beat)
app.conf.beat_schedule = {
    'update-all-feeds': {
        'task': 'apps.feeds.tasks.update_all_feeds',
        'schedule': 300.0,  # Toutes les 5 minutes
    },
    'cleanup-old-articles': {
        'task': 'apps.articles.tasks.cleanup_old_articles',
        'schedule': 3600.0,  # Toutes les heures
    },
    'send-notifications': {
        'task': 'apps.notifications.tasks.send_pending_notifications',
        'schedule': 60.0,  # Toutes les minutes
    },
}

# Configuration des tâches
app.conf.update(
    # Résultats stockés dans Redis
    result_backend='redis://localhost:6379/1',
    
    # Configuration des workers
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    
    # Configuration des tâches
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    
    # Configuration des retry
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    
    # Configuration des timeouts
    task_soft_time_limit=300,  # 5 minutes
    task_time_limit=600,       # 10 minutes
    
    # Configuration des queues
    task_default_queue='default',
    task_default_exchange='default',
    task_default_routing_key='default',
    
    # Configuration des routes
    task_routes={
        'apps.feeds.tasks.*': {'queue': 'feeds'},
        'apps.articles.tasks.*': {'queue': 'articles'},
        'apps.notifications.tasks.*': {'queue': 'notifications'},
    },
)

@app.task(bind=True)
def debug_task(self):
    """Tâche de debug pour tester Celery"""
    print(f'Request: {self.request!r}')
    return 'Celery is working!' 