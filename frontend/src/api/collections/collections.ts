// api/collections.ts
import api from '@/api';
import { Collection, CollectionFormData } from '@/types/collection';

// Fonction utilitaire pour convertir un nom en slug
const stringToSlug = (str: string): string => {
  return str
    .toLowerCase()
    .trim()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
};

export const collectionsApi = {
  // Récupérer toutes les collections
  getCollections: async (): Promise<Collection[]> => {
    try {
      const response = await api.get('/collections/');
      
      // Gérer différents formats de réponse API
      if (Array.isArray(response.data)) {
        return response.data;
      } else if (response.data.results && Array.isArray(response.data.results)) {
        return response.data.results;
      } else if (response.data.items && Array.isArray(response.data.items)) {
        return response.data.items;
      } else {
        console.error('Unexpected API response format:', response.data);
        return [];
      }
    } catch (error) {
      console.error('Error fetching collections:', error);
      if (error.response?.status === 401) {
        console.error('Authentication error - token may be invalid');
      }
      throw error;
    }
  },

  // Créer une nouvelle collection
  createCollection: async (data: CollectionFormData): Promise<Collection> => {
    try {
      // Préparer les données selon le format attendu par le backend
      const payload = {
        name: data.name,
        slug: data.slug || stringToSlug(data.name),
        description: data.description,
        visibility: data.visibility,
        color: data.color || '#3b82f6',
        icon: data.icon,
        cover_image: data.cover_image,
        allow_public_access: data.allow_public_access || false,
        require_approval: data.require_approval || false,
      };
      
      console.log('Sending payload to backend:', payload);
      
      const response = await api.post('/collections/', payload);
      return response.data;
    } catch (error) {
      console.error('Error creating collection:', error);
      if (error.response) {
        console.error('Backend response:', error.response.data);
        console.error('Status:', error.response.status);
        
        // Afficher les détails de l'erreur de validation
        if (error.response.data) {
          Object.keys(error.response.data).forEach(key => {
            console.error(`Erreur sur le champ ${key}:`, error.response.data[key]);
          });
        }
      }
      throw error;
    }
  },

  // Récupérer une collection spécifique
  getCollection: async (id: string): Promise<Collection> => {
    try {
      const response = await api.get(`/collections/${id}/`);
      return response.data;
    } catch (error) {
      console.error('Error fetching collection:', error);
      throw error;
    }
  },

  // Mettre à jour une collection
  updateCollection: async (id: string, data: Partial<CollectionFormData>): Promise<Collection> => {
    try {
      const response = await api.patch(`/collections/${id}/`, data);
      return response.data;
    } catch (error) {
      console.error('Error updating collection:', error);
      throw error;
    }
  },

  // Supprimer une collection
  deleteCollection: async (id: string): Promise<void> => {
    try {
      await api.delete(`/collections/${id}/`);
    } catch (error) {
      console.error('Error deleting collection:', error);
      throw error;
    }
  },

  // Ajouter un article à une collection
  addArticleToCollection: async (collectionId: string, articleData: any): Promise<any> => {
    try {
      const response = await api.post(`/collections/${collectionId}/articles/`, articleData);
      return response.data;
    } catch (error) {
      console.error('Error adding article to collection:', error);
      throw error;
    }
  },

  // Récupérer les articles d'une collection
  getCollectionArticles: async (collectionId: string): Promise<any[]> => {
    try {
      const response = await api.get(`/collections/${collectionId}/articles/`);
      
      // Gérer différents formats de réponse API
      if (Array.isArray(response.data)) {
        return response.data;
      } else if (response.data.results && Array.isArray(response.data.results)) {
        return response.data.results;
      } else if (response.data.items && Array.isArray(response.data.items)) {
        return response.data.items;
      } else {
        console.error('Unexpected API response format:', response.data);
        return [];
      }
    } catch (error) {
      console.error('Error fetching collection articles:', error);
      // Ne pas throw l'erreur pour ne pas bloquer le chargement des collections
      return [];
    }
  },
};