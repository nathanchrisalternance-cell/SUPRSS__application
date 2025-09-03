from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.core.cache import cache
from django.db.models import Count, Sum
from .models import (
    Article, ArticleContent, ArticleInteraction, 
    ArticleComment, ArticleShare, ArticleCollection
)
from apps.collections.models import Collection
from apps.feeds.models import Feed


@receiver(post_save, sender=Article)
def update_feed_article_count(sender, instance, created, **kwargs):
    """Mettre à jour le compteur d'articles d'un flux"""
    if created:
        # Incrémenter le compteur d'articles du flux
        feed = instance.feed
        # Utiliser le champ existant sur Feed: articles_count
        feed.articles_count = feed.articles.count()
        feed.save(update_fields=['articles_count'])
        
        # Mettre à jour les statistiques de la collection
        update_collection_stats(instance)
        
        # Invalider le cache des statistiques
        cache_keys = [
            f'feed_stats_{feed.id}',
            f'collection_stats_global',
            'article_stats_global'
        ]
        for key in cache_keys:
            cache.delete(key)


@receiver(post_delete, sender=Article)
def decrease_feed_article_count(sender, instance, **kwargs):
    """Diminuer le compteur d'articles d'un flux"""
    feed = instance.feed
    feed.articles_count = feed.articles.count()
    feed.save(update_fields=['articles_count'])
    
    # Mettre à jour les statistiques de la collection
    update_collection_stats(instance)
    
    # Invalider le cache des statistiques
    cache_keys = [
        f'feed_stats_{feed.id}',
        f'collection_stats_global',
        'article_stats_global'
    ]
    for key in cache_keys:
        cache.delete(key)


@receiver(post_save, sender=ArticleInteraction)
def update_article_interaction_stats(sender, instance, created, **kwargs):
    """Mettre à jour les statistiques d'interaction d'un article"""
    article = instance.article
    
    if instance.interaction_type == 'view':
        # Mettre à jour le compteur de vues
        article.view_count = article.user_interactions.filter(
            interaction_type='view'
        ).count()
        article.save(update_fields=['view_count'])
    
    elif instance.interaction_type == 'share':
        # Mettre à jour le compteur de partages
        article.share_count = article.user_interactions.filter(
            interaction_type='share'
        ).count()
        article.save(update_fields=['share_count'])
    
    # Invalider le cache des statistiques de l'article
    cache.delete(f'article_stats_{article.id}')


@receiver(post_save, sender=ArticleComment)
def update_article_comment_count(sender, instance, created, **kwargs):
    """Mettre à jour le compteur de commentaires d'un article"""
    if created:
        article = instance.article
        article.comment_count = article.comments.count()
        article.save(update_fields=['comment_count'])
        
        # Invalider le cache des statistiques de l'article
        cache.delete(f'article_stats_{article.id}')


@receiver(post_delete, sender=ArticleComment)
def decrease_article_comment_count(sender, instance, **kwargs):
    """Diminuer le compteur de commentaires d'un article"""
    article = instance.article
    article.comment_count = article.comments.count()
    article.save(update_fields=['comment_count'])
    
    # Invalider le cache des statistiques de l'article
    cache.delete(f'article_stats_{article.id}')


@receiver(post_save, sender=ArticleShare)
def update_article_share_count(sender, instance, created, **kwargs):
    """Mettre à jour le compteur de partages d'un article"""
    if created:
        article = instance.article
        article.share_count = article.shares.count()
        article.save(update_fields=['share_count'])
        
        # Invalider le cache des statistiques de l'article
        cache.delete(f'article_stats_{article.id}')


@receiver(post_delete, sender=ArticleShare)
def decrease_article_share_count(sender, instance, **kwargs):
    """Diminuer le compteur de partages d'un article"""
    article = instance.article
    article.share_count = article.shares.count()
    article.save(update_fields=['share_count'])
    
    # Invalider le cache des statistiques de l'article
    cache.delete(f'article_stats_{article.id}')


@receiver(post_save, sender=ArticleCollection)
def update_collection_article_stats(sender, instance, created, **kwargs):
    """Mettre à jour les statistiques d'articles d'une collection"""
    if created:
        collection = instance.collection
        
        # Mettre à jour le compteur d'articles de la collection
        if hasattr(collection, 'article_count'):
            collection.article_count = collection.article_memberships.count()
        
        # Mettre à jour le compteur de mots et temps de lecture
        articles = collection.article_memberships.all()
        total_words = sum(article.article.word_count for article in articles)
        total_reading_time = sum(article.article.reading_time for article in articles)
        
        if hasattr(collection, 'total_words'):
            collection.total_words = total_words
        if hasattr(collection, 'total_reading_time'):
            collection.total_reading_time = total_reading_time
        
        update_fields = [f for f in ['article_count', 'total_words', 'total_reading_time'] if hasattr(collection, f)]
        if update_fields:
            collection.save(update_fields=update_fields)
        
        # Invalider le cache des statistiques de la collection
        cache.delete(f'collection_stats_{collection.id}')


@receiver(post_delete, sender=ArticleCollection)
def decrease_collection_article_stats(sender, instance, **kwargs):
    """Diminuer les statistiques d'articles d'une collection"""
    collection = instance.collection
    
    if hasattr(collection, 'article_count'):
        collection.article_count = collection.article_memberships.count()
    
    articles = collection.article_memberships.all()
    total_words = sum(article.article.word_count for article in articles)
    total_reading_time = sum(article.article.reading_time for article in articles)
    
    if hasattr(collection, 'total_words'):
        collection.total_words = total_words
    if hasattr(collection, 'total_reading_time'):
        collection.total_reading_time = total_reading_time
    
    update_fields = [f for f in ['article_count', 'total_words', 'total_reading_time'] if hasattr(collection, f)]
    if update_fields:
        collection.save(update_fields=update_fields)
    
    cache.delete(f'collection_stats_{collection.id}')


@receiver(pre_save, sender=Article)
def calculate_article_metrics(sender, instance, **kwargs):
    """Calculer automatiquement les métriques d'un article"""
    if instance.content:
        # Calculer le nombre de mots
        words = instance.content.split()
        instance.word_count = len(words)
        
        # Calculer le temps de lecture estimé (200 mots par minute)
        instance.reading_time = max(1, instance.word_count // 200)


def update_collection_stats(article):
    """Mettre à jour les statistiques des collections contenant l'article"""
    collections = article.collection_memberships.all()
    
    for article_collection in collections:
        collection = article_collection.collection
        
        if hasattr(collection, 'article_count'):
            collection.article_count = collection.article_memberships.count()
        
        articles = collection.article_memberships.all()
        total_words = sum(article.article.word_count for article in articles)
        total_reading_time = sum(article.article.reading_time for article in articles)
        
        if hasattr(collection, 'total_words'):
            collection.total_words = total_words
        if hasattr(collection, 'total_reading_time'):
            collection.total_reading_time = total_reading_time
        
        update_fields = [f for f in ['article_count', 'total_words', 'total_reading_time'] if hasattr(collection, f)]
        if update_fields:
            collection.save(update_fields=update_fields)
        
        cache.delete(f'collection_stats_{collection.id}')


@receiver(post_save, sender=ArticleContent)
def update_article_content_cache(sender, instance, **kwargs):
    """Invalider le cache du contenu d'un article"""
    if instance.is_primary:
        cache.delete(f'article_content_{instance.article.id}')


@receiver(post_save, sender=Article)
def update_article_search_index(sender, instance, **kwargs):
    """Mettre à jour l'index de recherche pour un article"""
    cache.delete(f'article_search_{instance.id}')
    cache.delete('article_search_results')


@receiver(post_save, sender=Article)
def notify_collection_members(sender, instance, created, **kwargs):
    """Notifier les membres des collections quand un nouvel article est ajouté"""
    if created:
        pass


@receiver(post_save, sender=ArticleInteraction)
def update_user_reading_stats(sender, instance, **kwargs):
    """Mettre à jour les statistiques de lecture d'un utilisateur"""
    if instance.interaction_type == 'read' and instance.value:
        user = instance.user
        
        # Mettre à jour le compteur d'articles lus
        if hasattr(user, 'read_articles_count'):
            user.read_articles_count = user.article_interactions.filter(
                interaction_type='read',
                value=True
            ).count()
        
        # Mettre à jour le temps de lecture total
        if hasattr(user, 'total_reading_time'):
            read_articles = Article.objects.filter(
                user_interactions__user=user,
                user_interactions__interaction_type='read',
                user_interactions__value=True
            )
            total_reading_time = sum(article.reading_time for article in read_articles)
            user.total_reading_time = total_reading_time
        
        update_fields = [f for f in ['read_articles_count', 'total_reading_time'] if hasattr(user, f)]
        if update_fields:
            user.save(update_fields=update_fields)
        
        cache.delete(f'user_stats_{user.id}')


@receiver(post_save, sender=Article)
def update_feed_last_article_date(sender, instance, created, **kwargs):
    """Mettre à jour la date du dernier article d'un flux (si le champ existe)"""
    if created:
        feed = instance.feed
        # Mettre à jour uniquement si le champ existe sur le modèle
        if hasattr(feed, 'last_article_date'):
            if not feed.last_article_date or instance.published_date > feed.last_article_date:
                feed.last_article_date = instance.published_date
                feed.save(update_fields=['last_article_date'])
        cache.delete(f'feed_stats_{feed.id}')


@receiver(post_save, sender=Article)
def update_category_article_count(sender, instance, created, **kwargs):
    """Mettre à jour le compteur d'articles des catégories"""
    if created:
        for category in instance.categories.all():
            if hasattr(category, 'article_count'):
                category.article_count = category.articles.count()
                category.save(update_fields=['article_count'])
            cache.delete(f'category_stats_{category.id}')


@receiver(post_delete, sender=Article)
def decrease_category_article_count(sender, instance, **kwargs):
    """Diminuer le compteur d'articles des catégories"""
    for category in instance.categories.all():
        if hasattr(category, 'article_count'):
            category.article_count = category.articles.count()
            category.save(update_fields=['article_count'])
        cache.delete(f'category_stats_{category.id}') 