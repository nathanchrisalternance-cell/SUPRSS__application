from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import (
    UserInteraction, UserRating, UserBookmark, UserActivity,
    UserFollow, UserTag, InteractionAnalytics
)

User = get_user_model()


class UserInteractionModelTest(TestCase):
    """Tests pour le modèle UserInteraction"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
    
    def test_create_interaction(self):
        """Test de création d'une interaction"""
        interaction = UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='like',
            value=True
        )
        
        self.assertEqual(interaction.user, self.user)
        self.assertEqual(interaction.interaction_type, 'like')
        self.assertTrue(interaction.value)
        self.assertIsNotNone(interaction.created_at)
    
    def test_interaction_str(self):
        """Test de la représentation string de l'interaction"""
        interaction = UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='view',
            value=True
        )
        
        expected_str = f"{self.user.username} - Vue - {self.user}"
        self.assertEqual(str(interaction), expected_str)
    
    def test_unique_interaction_constraint(self):
        """Test de la contrainte d'unicité des interactions"""
        # Créer la première interaction
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='like',
            value=True
        )
        
        # Tenter de créer une interaction identique
        with self.assertRaises(Exception):
            UserInteraction.objects.create(
                user=self.user,
                content_type=self.content_type,
                object_id=self.user.id,
                interaction_type='like',
                value=False
            )


class UserRatingModelTest(TestCase):
    """Tests pour le modèle UserRating"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
    
    def test_create_rating(self):
        """Test de création d'une évaluation"""
        rating = UserRating.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            rating=5,
            review="Excellent utilisateur !"
        )
        
        self.assertEqual(rating.user, self.user)
        self.assertEqual(rating.rating, 5)
        self.assertEqual(rating.review, "Excellent utilisateur !")
        self.assertTrue(rating.is_public)
    
    def test_rating_validation(self):
        """Test de validation de la note"""
        # Note valide
        rating = UserRating.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            rating=3
        )
        self.assertEqual(rating.rating, 3)
        
        # Note invalide (0)
        with self.assertRaises(Exception):
            UserRating.objects.create(
                user=self.user,
                content_type=self.content_type,
                object_id=self.user.id,
                rating=0
            )
        
        # Note invalide (6)
        with self.assertRaises(Exception):
            UserRating.objects.create(
                user=self.user,
                content_type=self.content_type,
                object_id=self.user.id,
                rating=6
            )


class UserBookmarkModelTest(TestCase):
    """Tests pour le modèle UserBookmark"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
    
    def test_create_bookmark(self):
        """Test de création d'un marque-page"""
        bookmark = UserBookmark.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            folder="Favoris",
            tags=["important", "utilisateur"],
            notes="Utilisateur de test"
        )
        
        self.assertEqual(bookmark.user, self.user)
        self.assertEqual(bookmark.folder, "Favoris")
        self.assertEqual(bookmark.tags, ["important", "utilisateur"])
        self.assertEqual(bookmark.notes, "Utilisateur de test")
        self.assertFalse(bookmark.is_public)


class UserFollowModelTest(TestCase):
    """Tests pour le modèle UserFollow"""
    
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123'
        )
    
    def test_create_follow(self):
        """Test de création d'une relation de suivi"""
        follow = UserFollow.objects.create(
            follower=self.user1,
            followed=self.user2
        )
        
        self.assertEqual(follow.follower, self.user1)
        self.assertEqual(follow.followed, self.user2)
        self.assertFalse(follow.is_mutual)
        self.assertTrue(follow.notifications_enabled)
    
    def test_mutual_follow(self):
        """Test de suivi mutuel"""
        # User1 suit User2
        follow1 = UserFollow.objects.create(
            follower=self.user1,
            followed=self.user2
        )
        
        # User2 suit User1
        follow2 = UserFollow.objects.create(
            follower=self.user2,
            followed=self.user1
        )
        
        # Vérifier que les deux relations sont marquées comme mutuelles
        follow1.refresh_from_db()
        follow2.refresh_from_db()
        
        self.assertTrue(follow1.is_mutual)
        self.assertTrue(follow2.is_mutual)


class UserActivityModelTest(TestCase):
    """Tests pour le modèle UserActivity"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
    
    def test_create_activity(self):
        """Test de création d'une activité"""
        activity = UserActivity.objects.create(
            user=self.user,
            activity_type='article_read',
            description="A lu un article intéressant",
            ip_address='127.0.0.1'
        )
        
        self.assertEqual(activity.user, self.user)
        self.assertEqual(activity.activity_type, 'article_read')
        self.assertEqual(activity.description, "A lu un article intéressant")
        self.assertEqual(activity.ip_address, '127.0.0.1')


class UserTagModelTest(TestCase):
    """Tests pour le modèle UserTag"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
    
    def test_create_tag(self):
        """Test de création d'un tag"""
        tag = UserTag.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            tag="important",
            color="#FF0000"
        )
        
        self.assertEqual(tag.user, self.user)
        self.assertEqual(tag.tag, "important")
        self.assertEqual(tag.color, "#FF0000")


class InteractionAnalyticsModelTest(TestCase):
    """Tests pour le modèle InteractionAnalytics"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.analytics = InteractionAnalytics.objects.create(
            content_type=self.content_type,
            object_id=self.user.id
        )
    
    def test_create_analytics(self):
        """Test de création d'analytics"""
        self.assertEqual(self.analytics.total_views, 0)
        self.assertEqual(self.analytics.total_likes, 0)
        self.assertEqual(self.analytics.average_rating, 0.00)
    
    def test_update_stats(self):
        """Test de mise à jour des statistiques"""
        # Créer quelques interactions
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='view',
            value=True
        )
        
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='like',
            value=True
        )
        
        UserRating.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            rating=5
        )
        
        # Mettre à jour les statistiques
        self.analytics.update_stats()
        
        # Vérifier les statistiques mises à jour
        self.assertEqual(self.analytics.total_views, 1)
        self.assertEqual(self.analytics.total_likes, 1)
        self.assertEqual(self.analytics.total_ratings, 1)
        self.assertEqual(self.analytics.average_rating, 5.00)


class UserInteractionAPITest(APITestCase):
    """Tests API pour les interactions utilisateur"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.client.force_authenticate(user=self.user)
    
    def test_create_interaction(self):
        """Test de création d'interaction via API"""
        url = reverse('interactions:interaction-list')
        data = {
            'interaction_type': 'like',
            'value': True,
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que l'interaction a été créée
        self.assertEqual(UserInteraction.objects.count(), 1)
        interaction = UserInteraction.objects.first()
        self.assertEqual(interaction.interaction_type, 'like')
        self.assertTrue(interaction.value)
    
    def test_list_my_interactions(self):
        """Test de récupération des interactions de l'utilisateur"""
        # Créer quelques interactions
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='view',
            value=True
        )
        
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='like',
            value=True
        )
        
        url = reverse('interactions:my-interactions')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_interaction_summary(self):
        """Test de récupération du résumé des interactions"""
        # Créer des interactions pour le résumé
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='view',
            value=True
        )
        
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='like',
            value=True
        )
        
        url = reverse('interactions:interaction-summary')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_interactions'], 2)
        self.assertIn('reading_stats', response.data)


class UserRatingAPITest(APITestCase):
    """Tests API pour les évaluations utilisateur"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.client.force_authenticate(user=self.user)
    
    def test_create_rating(self):
        """Test de création d'évaluation via API"""
        url = reverse('interactions:rating-list')
        data = {
            'rating': 5,
            'review': 'Excellent contenu !',
            'is_public': True,
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que l'évaluation a été créée
        self.assertEqual(UserRating.objects.count(), 1)
        rating = UserRating.objects.first()
        self.assertEqual(rating.rating, 5)
        self.assertEqual(rating.review, 'Excellent contenu !')
    
    def test_average_rating(self):
        """Test de récupération de la note moyenne"""
        # Créer quelques évaluations
        UserRating.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            rating=5,
            is_public=True
        )
        
        UserRating.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            rating=3,
            is_public=True
        )
        
        url = reverse('interactions:average-rating')
        response = self.client.get(url, {
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['average_rating'], 4.0)
        self.assertEqual(response.data['total_ratings'], 2)


class UserBookmarkAPITest(APITestCase):
    """Tests API pour les marques-pages utilisateur"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.client.force_authenticate(user=self.user)
    
    def test_create_bookmark(self):
        """Test de création de marque-page via API"""
        url = reverse('interactions:bookmark-list')
        data = {
            'folder': 'Favoris',
            'tags': ['important', 'test'],
            'notes': 'Marque-page de test',
            'is_public': False,
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que le marque-page a été créé
        self.assertEqual(UserBookmark.objects.count(), 1)
        bookmark = UserBookmark.objects.first()
        self.assertEqual(bookmark.folder, 'Favoris')
        self.assertEqual(bookmark.tags, ['important', 'test'])
    
    def test_get_folders(self):
        """Test de récupération des dossiers"""
        # Créer des marques-pages dans différents dossiers
        UserBookmark.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            folder='Favoris'
        )
        
        UserBookmark.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            folder='À lire'
        )
        
        url = reverse('interactions:bookmark-folders')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('Favoris', response.data['folders'])
        self.assertIn('À lire', response.data['folders'])


class UserFollowAPITest(APITestCase):
    """Tests API pour les relations de suivi"""
    
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user1)
    
    def test_follow_user(self):
        """Test de suivi d'un utilisateur via API"""
        url = reverse('interactions:follow-list')
        data = {
            'followed_username': 'user2',
            'notifications_enabled': True
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que la relation de suivi a été créée
        self.assertEqual(UserFollow.objects.count(), 1)
        follow = UserFollow.objects.first()
        self.assertEqual(follow.follower, self.user1)
        self.assertEqual(follow.followed, self.user2)
    
    def test_cannot_follow_self(self):
        """Test qu'un utilisateur ne peut pas se suivre lui-même"""
        url = reverse('interactions:follow-list')
        data = {
            'followed_username': 'user1',
            'notifications_enabled': True
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_get_following(self):
        """Test de récupération des utilisateurs suivis"""
        # Créer une relation de suivi
        UserFollow.objects.create(
            follower=self.user1,
            followed=self.user2
        )
        
        url = reverse('interactions:following')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['followed']['username'], 'user2')


class UserTagAPITest(APITestCase):
    """Tests API pour les tags personnalisés"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.client.force_authenticate(user=self.user)
    
    def test_create_tag(self):
        """Test de création de tag via API"""
        url = reverse('interactions:tag-list')
        data = {
            'tag': 'important',
            'color': '#FF0000',
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que le tag a été créé
        self.assertEqual(UserTag.objects.count(), 1)
        tag = UserTag.objects.first()
        self.assertEqual(tag.tag, 'important')
        self.assertEqual(tag.color, '#FF0000')
    
    def test_get_my_tags(self):
        """Test de récupération des tags de l'utilisateur"""
        # Créer quelques tags
        UserTag.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            tag='important'
        )
        
        UserTag.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            tag='test'
        )
        
        url = reverse('interactions:my-tags')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        tags = [tag['tag'] for tag in response.data]
        self.assertIn('important', tags)
        self.assertIn('test', tags)


class InteractionAnalyticsAPITest(APITestCase):
    """Tests API pour les analytics d'interaction"""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.content_type = ContentType.objects.get_for_model(User)
        self.client.force_authenticate(user=self.user)
        
        # Créer des analytics
        self.analytics = InteractionAnalytics.objects.create(
            content_type=self.content_type,
            object_id=self.user.id
        )
    
    def test_get_content_analytics(self):
        """Test de récupération des analytics d'un contenu"""
        url = reverse('interactions:content-analytics')
        response = self.client.get(url, {
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.analytics.id))
    
    def test_update_content_analytics(self):
        """Test de mise à jour des analytics d'un contenu"""
        # Créer des interactions pour mettre à jour les stats
        UserInteraction.objects.create(
            user=self.user,
            content_type=self.content_type,
            object_id=self.user.id,
            interaction_type='view',
            value=True
        )
        
        url = reverse('interactions:update-analytics')
        data = {
            'content_type': self.content_type.id,
            'object_id': str(self.user.id)
        }
        
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier que les stats ont été mises à jour
        self.analytics.refresh_from_db()
        self.assertEqual(self.analytics.total_views, 1)
