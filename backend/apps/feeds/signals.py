from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from django.core.cache import cache

from .models import Feed, FeedSource, FeedCategory, FeedCollection


@receiver(post_save, sender=Feed)
def update_collection_stats_on_feed_save(sender, instance, created, **kwargs):
    """Mettre à jour les statistiques des collections quand un flux est ajouté/modifié"""
    if created:
        # Nouveau flux créé
        for collection in instance.collections.all():
            collection.update_stats()
    else:
        # Flux modifié, mettre à jour les collections associées
        for collection in instance.collections.all():
            collection.update_stats()


@receiver(post_delete, sender=Feed)
def update_collection_stats_on_feed_delete(sender, instance, **kwargs):
    """Mettre à jour les statistiques des collections quand un flux est supprimé"""
    for collection in instance.collections.all():
        collection.update_stats()


@receiver(post_save, sender=FeedCollection)
def update_collection_stats_on_feed_collection_change(sender, instance, created, **kwargs):
    """Mettre à jour les statistiques de la collection quand un flux y est ajouté/retiré"""
    instance.collection.update_stats()


@receiver(post_delete, sender=FeedCollection)
def update_collection_stats_on_feed_collection_delete(sender, instance, **kwargs):
    """Mettre à jour les statistiques de la collection quand un flux en est retiré"""
    instance.collection.update_stats()


@receiver(post_save, sender=Feed)
def schedule_feed_update_on_creation(sender, instance, created, **kwargs):
    """Programmer la première mise à jour d'un nouveau flux"""
    if created and instance.is_active:
        from .tasks.feed_tasks import update_feed
        # Programmer la première mise à jour dans 1 minute
        update_feed.apply_async(
            args=[str(instance.id)],
            countdown=60
        )


@receiver(post_save, sender=Feed)
def invalidate_feed_cache(sender, instance, **kwargs):
    """Invalider le cache des statistiques des flux"""
    cache_keys = [
        'feed_statistics',
        f'feed_{instance.id}_stats',
        'user_feeds_cache',
    ]
    
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=FeedCategory)
def invalidate_category_cache(sender, instance, **kwargs):
    """Invalider le cache des catégories"""
    cache.delete('feed_categories_tree')
    cache.delete('feed_categories_list')


@receiver(post_save, sender=FeedSource)
def update_source_last_checked(sender, instance, **kwargs):
    """Mettre à jour la date de dernière vérification de la source"""
    if kwargs.get('update_fields') and 'last_checked' not in kwargs['update_fields']:
        instance.last_checked = timezone.now()
        instance.save(update_fields=['last_checked']) 