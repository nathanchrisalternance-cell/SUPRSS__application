import { AxiosInstance } from "axios";

// Types pour les notifications
export interface Notification {
  id: string;
  title: string;
  message: string;
  notification_type: string;
  notification_type_display?: string;
  is_read: boolean;
  is_sent?: boolean;
  created_at: string;
  updated_at?: string;
  time_ago?: string;
  data?: any;
}

export interface NotificationCreate {
  title: string;
  message: string;
  notification_type: string;
  data?: any;
}

// API pour les notifications
export const notifications = {
  // Récupérer toutes les notifications de l'utilisateur
  getMyNotifications: (api: AxiosInstance) => async () => {
    try {
      const response = await api.get('/notifications/my_notifications/');
      return response.data;
    } catch (error) {
      console.error("Error fetching notifications:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Marquer une notification comme lue
  markAsRead: (api: AxiosInstance) => async (notificationId: string) => {
    try {
      const response = await api.post(`/notifications/${notificationId}/mark_read/`);
      return response.data;
    } catch (error) {
      console.error("Error marking notification as read:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Marquer toutes les notifications comme lues
  markAllAsRead: (api: AxiosInstance) => async () => {
    try {
      const response = await api.post('/notifications/mark_all_read/');
      return response.data;
    } catch (error) {
      console.error("Error marking all notifications as read:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Supprimer une notification
  deleteNotification: (api: AxiosInstance) => async (notificationId: string) => {
    try {
      const response = await api.delete(`/notifications/${notificationId}/`);
      return response.data;
    } catch (error) {
      console.error("Error deleting notification:", error.response?.data || error);
      throw error.response?.data || error;
    }
  },

  // Récupérer le nombre de notifications non lues
  getUnreadCount: (api: AxiosInstance) => async () => {
    try {
      const response = await api.get('/notifications/unread_count/');
      return response.data;
    } catch (error) {
      console.error("Error fetching unread count:", error.response?.data || error);
      throw error.response?.data || error;
    }
  }
}; 