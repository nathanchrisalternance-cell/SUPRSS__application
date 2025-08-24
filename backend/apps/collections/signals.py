from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

from .models import Collection, CollectionMember


@receiver(post_save, sender=CollectionMember)
def update_collection_stats_on_member_save(sender, instance, created, **kwargs):
    """Mettre à jour les statistiques de la collection quand un membre est ajouté/modifié"""
    instance.collection.update_stats()


@receiver(post_delete, sender=CollectionMember)
def update_collection_stats_on_member_delete(sender, instance, **kwargs):
    """Mettre à jour les statistiques de la collection quand un membre est supprimé"""
    instance.collection.update_stats()


@receiver(post_save, sender=Collection)
def update_collection_activity(sender, instance, created, **kwargs):
    """Mettre à jour l'activité de la collection lors de sa modification"""
    if not created and not instance.last_activity:
        instance.last_activity = timezone.now()
        instance.save(update_fields=['last_activity']) 