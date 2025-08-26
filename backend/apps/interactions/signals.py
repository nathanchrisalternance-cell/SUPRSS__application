from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import (
    UserInteraction, UserRating, UserBookmark, UserActivity,
    UserFollow, UserTag, InteractionAnalytics
)


@receiver(post_save, sender=UserInteraction)
def create_or_update_interaction_analytics(sender, instance, created, **kwargs):
    """
    Créer ou mettre à jour les analytics d'interaction quand une interaction est créée/modifiée
    """
    try:
        analytics, created = InteractionAnalytics.objects.get_or_create(
            content_type=instance.content_type,
            object_id=instance.object_id
        )
        analytics.update_stats()
    except Exception as e:
        # Log l'erreur mais ne pas faire échouer la sauvegarde
        print(f"Erreur lors de la mise à jour des analytics: {e}")


@receiver(post_delete, sender=UserInteraction)
def update_interaction_analytics_on_delete(sender, instance, **kwargs):
    """
    Mettre à jour les analytics d'interaction quand une interaction est supprimée
    """
    try:
        analytics = InteractionAnalytics.objects.filter(
            content_type=instance.content_type,
            object_id=instance.object_id
        ).first()
        
        if analytics:
            analytics.update_stats()
    except Exception as e:
        print(f"Erreur lors de la mise à jour des analytics après suppression: {e}")


@receiver(post_save, sender=UserRating)
def create_or_update_rating_analytics(sender, instance, created, **kwargs):
    """
    Créer ou mettre à jour les analytics d'interaction quand une évaluation est créée/modifiée
    """
    try:
        analytics, created = InteractionAnalytics.objects.get_or_create(
            content_type=instance.content_type,
            object_id=instance.object_id
        )
        analytics.update_stats()
    except Exception as e:
        print(f"Erreur lors de la mise à jour des analytics d'évaluation: {e}")


@receiver(post_delete, sender=UserRating)
def update_rating_analytics_on_delete(sender, instance, **kwargs):
    """
    Mettre à jour les analytics d'interaction quand une évaluation est supprimée
    """
    try:
        analytics = InteractionAnalytics.objects.filter(
            content_type=instance.content_type,
            object_id=instance.object_id
        ).first()
        
        if analytics:
            analytics.update_stats()
    except Exception as e:
        print(f"Erreur lors de la mise à jour des analytics d'évaluation après suppression: {e}")


@receiver(post_save, sender=UserBookmark)
def create_or_update_bookmark_analytics(sender, instance, created, **kwargs):
    """
    Créer ou mettre à jour les analytics d'interaction quand un marque-page est créé/modifié
    """
    try:
        analytics, created = InteractionAnalytics.objects.get_or_create(
            content_type=instance.content_type,
            object_id=instance.object_id
        )
        analytics.update_stats()
    except Exception as e:
        print(f"Erreur lors de la mise à jour des analytics de marque-page: {e}")


@receiver(post_delete, sender=UserBookmark)
def update_bookmark_analytics_on_delete(sender, instance, **kwargs):
    """
    Mettre à jour les analytics d'interaction quand un marque-page est supprimé
    """
    try:
        analytics = InteractionAnalytics.objects.filter(
            content_type=instance.content_type,
            object_id=instance.object_id
        ).first()
        
        if analytics:
            analytics.update_stats()
    except Exception as e:
        print(f"Erreur lors de la mise à jour des analytics de marque-page après suppression: {e}")


@receiver(post_save, sender=UserFollow)
def handle_follow_notification(sender, instance, created, **kwargs):
    """
    Gérer les notifications lors de la création d'une relation de suivi
    """
    if created:
        # Ici, vous pourriez envoyer une notification à l'utilisateur suivi
        # Par exemple, via le système de notifications
        pass


@receiver(post_save, sender=UserFollow)
def update_mutual_follow_status(sender, instance, **kwargs):
    """
    Mettre à jour le statut de suivi mutuel
    """
    try:
        # Vérifier si c'est un suivi mutuel
        if UserFollow.objects.filter(
            follower=instance.followed,
            followed=instance.follower
        ).exists():
            # Marquer les deux relations comme mutuelles
            instance.is_mutual = True
            instance.save(update_fields=['is_mutual'])
            
            other_follow = UserFollow.objects.get(
                follower=instance.followed,
                followed=instance.follower
            )
            other_follow.is_mutual = True
            other_follow.save(update_fields=['is_mutual'])
    except Exception as e:
        print(f"Erreur lors de la mise à jour du statut de suivi mutuel: {e}")


@receiver(post_save, sender=UserActivity)
def handle_activity_notification(sender, instance, created, **kwargs):
    """
    Gérer les notifications lors de la création d'une activité
    """
    if created:
        # Ici, vous pourriez envoyer des notifications basées sur le type d'activité
        # Par exemple, notifier les followers d'un utilisateur
        if instance.activity_type in ['article_liked', 'comment_posted', 'rating_given']:
            # Notifier les followers
            followers = UserFollow.objects.filter(
                followed=instance.user,
                notifications_enabled=True
            ).values_list('follower', flat=True)
            
            # Ici, vous pourriez créer des notifications pour chaque follower
            # via le système de notifications
            pass


@receiver(post_save, sender=UserTag)
def handle_tag_activity(sender, instance, created, **kwargs):
    """
    Créer une activité quand un tag est créé
    """
    if created:
        try:
            UserActivity.objects.create(
                user=instance.user,
                activity_type='tag',
                description=f"A tagué du contenu avec '{instance.tag}'",
                content_type=instance.content_type,
                object_id=instance.object_id,
                metadata={'tag': instance.tag, 'color': instance.color}
            )
        except Exception as e:
            print(f"Erreur lors de la création de l'activité de tag: {e}")


@receiver(post_save, sender=UserInteraction)
def create_interaction_activity(sender, instance, created, **kwargs):
    """
    Créer une activité quand une interaction est créée
    """
    if created:
        try:
            # Mapper les types d'interaction aux types d'activité
            activity_type_mapping = {
                'like': 'article_liked',
                'dislike': 'article_disliked',
                'favorite': 'article_favorited',
                'bookmark': 'article_bookmarked',
                'share': 'article_shared',
                'comment': 'comment_posted',
                'rate': 'rating_given',
                'view': 'article_viewed',
                'read': 'article_read',
            }
            
            activity_type = activity_type_mapping.get(instance.interaction_type)
            if activity_type:
                description = f"A {instance.get_interaction_type_display().lower()} du contenu"
                
                UserActivity.objects.create(
                    user=instance.user,
                    activity_type=activity_type,
                    description=description,
                    content_type=instance.content_type,
                    object_id=instance.object_id,
                    metadata={
                        'interaction_type': instance.interaction_type,
                        'value': instance.value
                    }
                )
        except Exception as e:
            print(f"Erreur lors de la création de l'activité d'interaction: {e}")


@receiver(post_save, sender=UserRating)
def create_rating_activity(sender, instance, created, **kwargs):
    """
    Créer une activité quand une évaluation est créée
    """
    if created:
        try:
            UserActivity.objects.create(
                user=instance.user,
                activity_type='rating_given',
                description=f"A évalué du contenu avec {instance.rating}/5",
                content_type=instance.content_type,
                object_id=instance.object_id,
                metadata={
                    'rating': instance.rating,
                    'review': instance.review,
                    'is_public': instance.is_public
                }
            )
        except Exception as e:
            print(f"Erreur lors de la création de l'activité d'évaluation: {e}")


@receiver(post_save, sender=UserBookmark)
def create_bookmark_activity(sender, instance, created, **kwargs):
    """
    Créer une activité quand un marque-page est créé
    """
    if created:
        try:
            UserActivity.objects.create(
                user=instance.user,
                activity_type='article_bookmarked',
                description=f"A marqué du contenu dans le dossier '{instance.folder or 'Sans dossier'}'",
                content_type=instance.content_type,
                object_id=instance.object_id,
                metadata={
                    'folder': instance.folder,
                    'tags': instance.tags,
                    'is_public': instance.is_public
                }
            )
        except Exception as e:
            print(f"Erreur lors de la création de l'activité de marque-page: {e}")


@receiver(post_save, sender=UserFollow)
def create_follow_activity(sender, instance, created, **kwargs):
    """
    Créer une activité quand une relation de suivi est créée
    """
    if created:
        try:
            UserActivity.objects.create(
                user=instance.follower,
                activity_type='user_followed',
                description=f"A commencé à suivre {instance.followed.username}",
                metadata={
                    'followed_user_id': str(instance.followed.id),
                    'followed_username': instance.followed.username,
                    'notifications_enabled': instance.notifications_enabled
                }
            )
        except Exception as e:
            print(f"Erreur lors de la création de l'activité de suivi: {e}")


# Signaux pour la gestion des erreurs et du logging
@receiver(post_save, sender=UserInteraction)
def log_interaction_creation(sender, instance, created, **kwargs):
    """
    Logger la création d'interactions pour le debugging
    """
    if created:
        print(f"Interaction créée: {instance.user.username} - {instance.interaction_type} - {instance.content_type}")


@receiver(post_save, sender=UserActivity)
def log_activity_creation(sender, instance, created, **kwargs):
    """
    Logger la création d'activités pour le debugging
    """
    if created:
        print(f"Activité créée: {instance.user.username} - {instance.activity_type}") 