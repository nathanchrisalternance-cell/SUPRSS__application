// api/collections.ts
import api from '@/api';
import { Collection, CollectionFormData, CollectionMember } from '@/types/collection';

// Fonction utilitaire pour convertir un nom en slug
const stringToSlug = (str: string): string => {
  return str
    .toLowerCase()
    .trim()
    .replace(/[^\w\s-]/g, '')
    .replace(/[\s_-]+/g, '-')
    .replace(/^-+|-+$/g, '');
};

// Interface pour les invitations (locale car différente de CollectionInvitation)
interface Invitation {
  id: string;
  email: string;
  proposed_role: string;
  status: string;
  created_at: string;
  is_expired: boolean;
  collection?: string;
  collection_name?: string;
}

export const collectionsApi = {
  // Récupérer les collections de l'utilisateur connecté
  getUserCollections: async (): Promise<Collection[]> => {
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
      console.error('Error fetching user collections:', error);
      if (error.response?.status === 401) {
        console.error('Authentication error - token may be invalid');
      }
      throw error;
    }
  },

  // Récupérer le résumé des collections de l'utilisateur
  getUserCollectionsSummary: async (): Promise<Collection[]> => {
    try {
      const response = await api.get('/collections/summary/');
      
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
      console.error('Error fetching user collections summary:', error);
      throw error;
    }
  },

  // Créer une nouvelle collection pour l'utilisateur connecté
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

  // Récupérer une collection spécifique (vérifie que l'utilisateur y a accès)
  getCollection: async (id: string): Promise<Collection> => {
    try {
      const response = await api.get(`/collections/${id}/`);
      return response.data;
    } catch (error) {
      console.error('Error fetching collection:', error);
      throw error;
    }
  },
// 🔹 Récupérer le nombre total de collections
getCollectionsCount: async (): Promise<number> => {
  try {
    const response = await api.get('/collections/', {
      params: { page_size: 1 } // On ne veut que le `count`, pas les données
    });
    return response.data.count || 0;
  } catch (error) {
    console.error('Erreur lors de la récupération du nombre de collections :', error);
    return 0; // fallback silencieux
  }
},
  // Mettre à jour une collection (vérifie les permissions)
  updateCollection: async (id: string, data: Partial<CollectionFormData>): Promise<Collection> => {
    try {
      const response = await api.patch(`/collections/${id}/`, data);
      return response.data;
    } catch (error) {
      console.error('Error updating collection:', error);
      throw error;
    }
  },

  // Supprimer une collection (vérifie les permissions)
  deleteCollection: async (id: string): Promise<void> => {
    try {
      await api.delete(`/collections/${id}/`);
    } catch (error) {
      console.error('Error deleting collection:', error);
      throw error;
    }
  },

  // Ajouter un article à une collection de l'utilisateur
  addArticleToCollection: async (collectionId: string, articleData: any): Promise<any> => {
    try {
      const response = await api.post(`/collections/${collectionId}/articles/`, articleData);
      return response.data;
    } catch (error) {
      console.error('Error adding article to collection:', error);
      throw error;
    }
  },

  // Récupérer les articles d'une collection de l'utilisateur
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

  // === MÉTHODES CORRIGÉES POUR LA GESTION DES MEMBRES ET INVITATIONS ===

  // Récupérer les membres d'une collection
  getCollectionMembers: async (collectionId: string): Promise<CollectionMember[]> => {
    try {
      const response = await api.get(`/collections/${collectionId}/members/`);
      return response.data.results || response.data;
    } catch (error) {
      console.error('Error fetching collection members:', error);
      throw error;
    }
  },

// api/collections/collections.ts
inviteToCollection: async (collectionId: string, email: string, role: string = 'member', message?: string): Promise<any> => {
  const payload = {
    email: email.trim().toLowerCase(),
    proposed_role: role,
    message: message || ""
  };

  try {
    console.log("Try primary endpoint /collections/:id/invite", payload);
    const response = await api.post(`/collections/${collectionId}/invite/`, payload);
    return response.data;
  } catch (primaryError: any) {
    console.warn("Primary endpoint failed, trying /invitations/", primaryError?.response?.data || primaryError);
    try {
      const response = await api.post(`/invitations/`, payload);  // ⚡ on garde collection ici
      return response.data;
    } catch (fallbackError: any) {
      console.error("Both invitation endpoints failed:", { primaryError, fallbackError: fallbackError?.response?.data || fallbackError });
      throw fallbackError;
    }
  }
},


  // Quitter une collection
  leaveCollection: async (collectionId: string): Promise<void> => {
    try {
      await api.post(`/collections/${collectionId}/leave/`);
    } catch (error) {
      console.error('Error leaving collection:', error);
      throw error;
    }
  },

  // Supprimer un membre d'une collection (seulement pour owners/admins)
  removeMember: async (collectionId: string, userId: string): Promise<void> => {
    try {
      await api.delete(`/collections/${collectionId}/members/${userId}/`);
    } catch (error) {
      console.error('Error removing member:', error);
      throw error;
    }
  },

  // Accepter une invitation - CORRIGÉ (bon endpoint)
  acceptInvitation: async (invitationId: string): Promise<any> => {
    try {
      const response = await api.post(`/invitations/${invitationId}/accept/`);
      return response.data;
    } catch (error) {
      console.error('Error accepting invitation:', error);
      throw error;
    }
  },

  // Refuser une invitation - CORRIGÉ (bon endpoint)
  declineInvitation: async (invitationId: string): Promise<void> => {
    try {
      await api.post(`/invitations/${invitationId}/reject/`);
    } catch (error) {
      console.error('Error declining invitation:', error);
      throw error;
    }
  },

  // Annuler une invitation - NOUVELLE MÉTHODE
  cancelInvitation: async (invitationId: string): Promise<void> => {
    try {
      await api.post(`/invitations/${invitationId}/cancel/`);
    } catch (error) {
      console.error('Error canceling invitation:', error);
      throw error;
    }
  },

  // Récupérer les invitations d'une collection - CORRIGÉ (bon endpoint)
  getCollectionInvitations: async (collectionId: string): Promise<Invitation[]> => {
    try {
      const response = await api.get('/invitations/', {
        params: { collection: collectionId }
      });
      return response.data.results || response.data;
    } catch (error) {
      console.error('Error fetching collection invitations:', error);
      throw error;
    }
  },

  // Récupérer les invitations en attente de l'utilisateur
  getPendingInvitations: async (): Promise<Invitation[]> => {
    try {
      const response = await api.get('/invitations/pending/');
      return response.data.results || response.data;
    } catch (error) {
      console.error('Error fetching pending invitations:', error);
      throw error;
    }
  },

  // Récupérer les invitations envoyées par l'utilisateur
  getSentInvitations: async (): Promise<Invitation[]> => {
    try {
      const response = await api.get('/invitations/sent/');
      return response.data.results || response.data;
    } catch (error) {
      console.error('Error fetching sent invitations:', error);
      throw error;
    }
  }
};