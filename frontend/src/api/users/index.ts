import { AxiosInstance } from "axios";

// Types pour les utilisateurs
export interface User {
  id: string;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
  is_active: boolean;
  date_joined: string;
  last_login?: string;
}

export interface UserSearch {
  query: string;
  limit?: number;
}

// API pour les utilisateurs
export const users = {
  // Récupérer le profil de l'utilisateur connecté
  getMyProfile: (api: AxiosInstance) => async () => {
    try {
      const response = await api.get('/users/profile/');
      return response.data;
    } catch (error) {
      console.error("Error fetching profile:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Mettre à jour le profil de l'utilisateur
  updateProfile: (api: AxiosInstance) => async (data: Partial<User>) => {
    try {
      const response = await api.patch('/users/profile/', data);
      return response.data;
    } catch (error) {
      console.error("Error updating profile:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Rechercher des utilisateurs
  searchUsers: (api: AxiosInstance) => async (query: string, limit: number = 10) => {
    try {
      const response = await api.get(`/users/search/?q=${encodeURIComponent(query)}&limit=${limit}`);
      return response.data;
    } catch (error) {
      console.error("Error searching users:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Récupérer un utilisateur par ID
  getUserById: (api: AxiosInstance) => async (userId: string) => {
    try {
      const response = await api.get(`/users/${userId}/`);
      return response.data;
    } catch (error) {
      console.error("Error fetching user:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Récupérer la liste des utilisateurs (pour les administrateurs)
  getUsersList: (api: AxiosInstance) => async (page: number = 1, pageSize: number = 20) => {
    try {
      const response = await api.get(`/users/?page=${page}&page_size=${pageSize}`);
      return response.data;
    } catch (error) {
      console.error("Error fetching users list:", error.response?.data || error);
      throw error.response?.data || error;
    }
  }
}; 