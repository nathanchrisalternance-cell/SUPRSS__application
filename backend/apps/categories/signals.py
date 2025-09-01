from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.core.cache import cache
from django.db.models import Count, Sum
from .models import (
    Category, CategoryHierarchy, CategoryPermission, 
    CategoryTag, CategoryCollection
)
from apps.feeds.models import Feed
from apps.articles.models import Article
import logging


logger = logging.getLogger(__name__)
# Import conditionnel pour éviter les imports circulaires
try:
    from apps.collections.models import Collection
except ImportError:
    Collection = None


@receiver(post_save, sender=Feed)
def update_feed_category_counts(sender, instance, created, **kwargs):
    """Mettre à jour les compteurs de flux des catégories"""
    try:
        if instance.category and instance.category_id:
            # Mettre à jour le compteur de la catégorie
            instance.category.update_counts()
            
            # Mettre à jour les compteurs des catégories parentes
            if instance.category.parent and instance.category.parent_id:
                instance.category.parent.update_counts()
            
            # Invalider le cache
            cache.delete(f'category_stats_{instance.category.id}')
    except (Category.DoesNotExist, AttributeError) as e:
        # Gérer les exceptions silencieusement ou logger l'erreur
        logger.error(f"Erreur lors de la mise à jour des compteurs de catégorie: {e}")
        print(f"Erreur lors de la mise à jour des compteurs de catégorie: {e}")

# @receiver(post_save, sender=Category)
# def update_category_counts(sender, instance, created, **kwargs):
#     """Mettre à jour les compteurs d'une catégorie"""
#     if created:
#         # Mettre à jour les compteurs de la catégorie
#         instance.update_counts()
        
#         # Mettre à jour les compteurs des catégories parentes
#         if instance.parent:
#             instance.parent.update_counts()
        
#         # Invalider le cache des statistiques
#         cache_keys = [
#             'category_stats_global',
#             f'category_stats_{instance.id}',
#             'category_tree_cache'
#         ]
#         for key in cache_keys:
#             cache.delete(key)


@receiver(post_delete, sender=Category)
def decrease_parent_category_counts(sender, instance, **kwargs):
    """Diminuer les compteurs des catégories parentes"""
    if instance.parent:
        instance.parent.update_counts()
    
    # Invalider le cache des statistiques
    cache_keys = [
        'category_stats_global',
        f'category_stats_{instance.id}',
        'category_tree_cache'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=Feed)
def update_feed_category_counts(sender, instance, created, **kwargs):
    """Mettre à jour les compteurs de flux des catégories"""
    if hasattr(instance, 'category') and instance.category:
        # Mettre à jour le compteur de la catégorie
        instance.category.update_counts()
        
        # Mettre à jour les compteurs des catégories parentes
        if instance.category.parent:
            instance.category.parent.update_counts()
        
        # Invalider le cache
        cache.delete(f'category_stats_{instance.category.id}')


@receiver(post_delete, sender=Feed)
def decrease_feed_category_counts(sender, instance, **kwargs):
    """Diminuer les compteurs de flux des catégories"""
    if hasattr(instance, 'category') and instance.category:
        # Mettre à jour le compteur de la catégorie
        instance.category.update_counts()
        
        # Mettre à jour les compteurs des catégories parentes
        if instance.category.parent:
            instance.category.parent.update_counts()
        
        # Invalider le cache
        cache.delete(f'category_stats_{instance.category.id}')


@receiver(post_save, sender=Article)
def update_article_category_counts(sender, instance, created, **kwargs):
    """Mettre à jour les compteurs d'articles des catégories"""
    if created and instance.categories.exists():
        for category in instance.categories.all():
            # Mettre à jour le compteur de la catégorie
            category.update_counts()
            
            # Mettre à jour les compteurs des catégories parentes
            if category.parent:
                category.parent.update_counts()
            
            # Invalider le cache
            cache.delete(f'category_stats_{category.id}')


@receiver(post_delete, sender=Article)
def decrease_article_category_counts(sender, instance, **kwargs):
    """Diminuer les compteurs d'articles des catégories"""
    if instance.categories.exists():
        for category in instance.categories.all():
            # Mettre à jour le compteur de la catégorie
            category.update_counts()
            
            # Mettre à jour les compteurs des catégories parentes
            if category.parent:
                category.parent.update_counts()
            
            # Invalider le cache
            cache.delete(f'category_stats_{category.id}')


@receiver(post_save, sender=CategoryHierarchy)
def update_hierarchy_cache(sender, instance, created, **kwargs):
    """Mettre à jour le cache de la hiérarchie"""
    if created:
        # Invalider le cache de l'arbre des catégories
        cache_keys = [
            'category_tree_cache',
            'category_hierarchy_cache',
            f'category_children_{instance.parent.id}',
            f'category_ancestors_{instance.child.id}'
        ]
        for key in cache_keys:
            cache.delete(key)


@receiver(post_delete, sender=CategoryHierarchy)
def clear_hierarchy_cache(sender, instance, **kwargs):
    """Nettoyer le cache de la hiérarchie"""
    cache_keys = [
        'category_tree_cache',
        'category_hierarchy_cache',
        f'category_children_{instance.parent.id}',
        f'category_ancestors_{instance.child.id}'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=CategoryPermission)
def update_permission_cache(sender, instance, created, **kwargs):
    """Mettre à jour le cache des permissions"""
    if created or instance.is_valid != getattr(instance, '_previous_is_valid', None):
        # Invalider le cache des permissions
        cache_keys = [
            f'category_permissions_{instance.category.id}',
            f'user_category_permissions_{instance.user.id}',
            'category_permissions_cache'
        ]
        for key in cache_keys:
            cache.delete(key)
        
        # Stocker la valeur actuelle pour la prochaine comparaison
        instance._previous_is_valid = instance.is_valid


@receiver(post_delete, sender=CategoryPermission)
def clear_permission_cache(sender, instance, **kwargs):
    """Nettoyer le cache des permissions"""
    cache_keys = [
        f'category_permissions_{instance.category.id}',
        f'user_category_permissions_{instance.user.id}',
        'category_permissions_cache'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=CategoryTag)
def update_tag_cache(sender, instance, created, **kwargs):
    """Mettre à jour le cache des tags"""
    if created:
        # Invalider le cache des tags
        cache_keys = [
            f'category_tags_{instance.category.id}',
            'category_tags_cache',
            f'category_tags_by_type_{instance.tag_type}'
        ]
        for key in cache_keys:
            cache.delete(key)


@receiver(post_delete, sender=CategoryTag)
def clear_tag_cache(sender, instance, **kwargs):
    """Nettoyer le cache des tags"""
    cache_keys = [
        f'category_tags_{instance.category.id}',
        'category_tags_cache',
        f'category_tags_by_type_{instance.tag_type}'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=CategoryCollection)
def update_collection_category_cache(sender, instance, created, **kwargs):
    """Mettre à jour le cache des collections de catégories"""
    if created:
        # Invalider le cache des collections
        cache_keys = [
            f'collection_categories_{instance.collection.id}',
            f'category_collections_{instance.category.id}',
            'category_collections_cache'
        ]
        for key in cache_keys:
            cache.delete(key)


@receiver(post_delete, sender=CategoryCollection)
def clear_collection_category_cache(sender, instance, **kwargs):
    """Nettoyer le cache des collections de catégories"""
    cache_keys = [
        f'collection_categories_{instance.collection.id}',
        f'category_collections_{instance.category.id}',
        'category_collections_cache'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(pre_save, sender=Category)
def store_previous_values(sender, instance, **kwargs):
    """Stocker les valeurs précédentes pour la comparaison"""
    if instance.pk:
        try:
            old_instance = Category.objects.get(pk=instance.pk)
            instance._previous_parent = old_instance.parent
            instance._previous_is_active = old_instance.is_active
            instance._previous_is_public = old_instance.is_public
        except Category.DoesNotExist:
            pass


@receiver(post_save, sender=Category)
def handle_category_changes(sender, instance, created, **kwargs):
    """Gérer les changements de catégorie"""
    if not created:
        # Vérifier si la hiérarchie a changé
        if hasattr(instance, '_previous_parent') and instance._previous_parent != instance.parent:
            # Mettre à jour les compteurs des anciennes et nouvelles catégories parentes
            if instance._previous_parent:
                instance._previous_parent.update_counts()
            if instance.parent:
                instance.parent.update_counts()
            
            # Invalider le cache de l'arbre
            cache.delete('category_tree_cache')
        
        # Vérifier si la visibilité a changé
        if hasattr(instance, '_previous_is_public') and instance._previous_is_public != instance.is_public:
            # Invalider le cache des catégories publiques
            cache.delete('public_categories_cache')
        
        # Vérifier si le statut actif a changé
        if hasattr(instance, '_previous_is_active') and instance._previous_is_active != instance.is_active:
            # Invalider le cache des catégories actives
            cache.delete('active_categories_cache')
    
    # Mettre à jour les compteurs
    instance.update_counts()
    
    # Invalider le cache général
    cache_keys = [
        'category_stats_global',
        f'category_stats_{instance.id}',
        'category_tree_cache'
    ]
    for key in cache_keys:
        cache.delete(key)


def invalidate_category_cache(category_id=None):
    """Fonction utilitaire pour invalider le cache des catégories"""
    cache_keys = [
        'category_stats_global',
        'category_tree_cache',
        'category_hierarchy_cache',
        'category_permissions_cache',
        'category_tags_cache',
        'category_collections_cache',
        'public_categories_cache',
        'active_categories_cache'
    ]
    
    if category_id:
        cache_keys.extend([
            f'category_stats_{category_id}',
            f'category_permissions_{category_id}',
            f'category_tags_{category_id}',
            f'category_collections_{category_id}',
            f'category_children_{category_id}',
            f'category_ancestors_{category_id}'
        ])
    
    for key in cache_keys:
        cache.delete(key) 