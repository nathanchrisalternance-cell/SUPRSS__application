import { AxiosInstance } from "axios";

// Types pour la messagerie
export interface Conversation {
  id: string;
  name: string;
  participants: User[];
  created_by: User;
  created_at: string;
  updated_at: string;
  last_message_at: string | null;
}

export interface Message {
  id: string;
  conversation: string;
  sender: User;
  content: string;
  is_read: boolean;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: string;
  username: string;
  email: string;
  first_name?: string;
  last_name?: string;
}

export interface ConversationCreate {
  participant_ids: string[];
  name?: string;
}

export interface MessageCreate {
  content: string;
  conversation: string;
}

// API pour les conversations
export const conversations = {
  // Récupérer toutes les conversations de l'utilisateur
  getMyConversations: (api: AxiosInstance) => async () => {
    try {
      const response = await api.get('/conversations/my_conversations/');
      return response.data;
    } catch (error) {
      console.error("Error fetching conversations:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Créer une nouvelle conversation
  createConversation: (api: AxiosInstance) => async (data: ConversationCreate) => {
    try {
      const response = await api.post('/conversations/start_conversation/', data);
      return response.data;
    } catch (error) {
      console.error("Error creating conversation:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Récupérer une conversation spécifique
  getConversation: (api: AxiosInstance) => async (conversationId: string) => {
    try {
      const response = await api.get(`/conversations/${conversationId}/`);
      return response.data;
    } catch (error) {
      console.error("Error fetching conversation:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Marquer une conversation comme lue
  markAsRead: (api: AxiosInstance) => async (conversationId: string) => {
    try {
      const response = await api.post(`/conversations/${conversationId}/mark_as_read/`);
      return response.data;
    } catch (error) {
      console.error("Error marking conversation as read:", error.response?.data || error);
      throw error.response?.data || error;
    }
  }
};

// API pour les messages
export const messages = {
  // Récupérer les messages d'une conversation
  getConversationMessages: (api: AxiosInstance) => async (conversationId: string) => {
    try {
      const response = await api.get(`/messages/conversation_messages/?conversation_id=${conversationId}`);
      return response.data;
    } catch (error) {
      console.error("Error fetching conversation messages:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Envoyer un message
  sendMessage: (api: AxiosInstance) => async (data: MessageCreate) => {
    try {
      const response = await api.post('/messages/', data);
      return response.data;
    } catch (error) {
      console.error("Error sending message:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Marquer un message comme lu
  markAsRead: (api: AxiosInstance) => async (messageId: string) => {
    try {
      const response = await api.post(`/api/v1/messages/${messageId}/mark_read/`);
      return response.data;
    } catch (error) {
      console.error("Error marking message as read:", error.response?.data || error);
      throw error.response?.data || error;
    }
  }
};

// API pour les membres de conversation
export const members = {
  // Récupérer les membres d'une conversation
  getConversationMembers: (api: AxiosInstance) => async (conversationId: string) => {
    try {
      const response = await api.get(`/members/conversation_members/?conversation_id=${conversationId}`);
      return response.data;
    } catch (error) {
      console.error("Error fetching conversation members:", error.response?.data || error);
      throw error.response?.data || error;
    }
  }
};

// Export par défaut pour la compatibilité
export const getConversationMessages = messages.getConversationMessages; 