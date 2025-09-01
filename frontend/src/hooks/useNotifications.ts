import { useState, useEffect, useCallback } from 'react';
import { notifications } from '../api/notifications';
import api from '../api';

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

export const useNotifications = () => {
  const [notificationsList, setNotificationsList] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Récupérer toutes les notifications
  const fetchNotifications = useCallback(async () => {
    if (!api) return;
    
    // Vérifier si l'utilisateur est authentifié
    const token = localStorage.getItem('authToken');
    if (!token) {
      console.log('No auth token found, skipping notifications fetch');
      setNotificationsList([]);
      setUnreadCount(0);
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      const data = await notifications.getMyNotifications(api)();
      
      // Gérer la pagination - data peut être un objet avec 'results' ou directement un tableau
      const notificationsArray = data.results || data;
      setNotificationsList(notificationsArray);
      
      // Calculer le nombre de notifications non lues
      const unread = notificationsArray.filter((notif: Notification) => !notif.is_read).length;
      setUnreadCount(unread);
    } catch (err: any) {
      setError(err.message || 'Erreur lors de la récupération des notifications');
      console.error('Error fetching notifications:', err);
    } finally {
      setLoading(false);
    }
  }, [api]);

  // Récupérer le nombre de notifications non lues
  const fetchUnreadCount = useCallback(async () => {
    if (!api) return;
    
    // Vérifier si l'utilisateur est authentifié
    const token = localStorage.getItem('authToken');
    if (!token) {
      console.log('No auth token found, skipping unread count fetch');
      setUnreadCount(0);
      return;
    }
    
    try {
      const data = await notifications.getUnreadCount(api)();
      setUnreadCount(data.count || 0);
    } catch (err: any) {
      console.error('Error fetching unread count:', err);
    }
  }, [api]);

  // Marquer une notification comme lue
  const markAsRead = useCallback(async (notificationId: string) => {
    if (!api) return false;
    
    try {
      await notifications.markAsRead(api)(notificationId);
      
      // Mettre à jour l'état local
      setNotificationsList(prev => 
        prev.map(notif => 
          notif.id === notificationId 
            ? { ...notif, is_read: true }
            : notif
        )
      );
      
      // Mettre à jour le compteur
      setUnreadCount(prev => Math.max(0, prev - 1));
      
      return true;
    } catch (err: any) {
      setError(err.message || 'Erreur lors du marquage de la notification');
      console.error('Error marking notification as read:', err);
      return false;
    }
  }, [api]);

  // Marquer toutes les notifications comme lues
  const markAllAsRead = useCallback(async () => {
    if (!api) return false;
    
    try {
      await notifications.markAllAsRead(api)();
      
      // Mettre à jour l'état local
      setNotificationsList(prev => 
        prev.map(notif => ({ ...notif, is_read: true }))
      );
      
      // Réinitialiser le compteur
      setUnreadCount(0);
      
      return true;
    } catch (err: any) {
      setError(err.message || 'Erreur lors du marquage de toutes les notifications');
      console.error('Error marking all notifications as read:', err);
      return false;
    }
  }, [api]);

  // Supprimer une notification
  const deleteNotification = useCallback(async (notificationId: string) => {
    if (!api) return false;
    
    try {
      await notifications.deleteNotification(api)(notificationId);
      
      // Mettre à jour l'état local
      setNotificationsList(prev => {
        const notification = prev.find(n => n.id === notificationId);
        const newList = prev.filter(n => n.id !== notificationId);
        
        // Mettre à jour le compteur si la notification n'était pas lue
        if (notification && !notification.is_read) {
          setUnreadCount(prev => Math.max(0, prev - 1));
        }
        
        return newList;
      });
      
      return true;
    } catch (err: any) {
      setError(err.message || 'Erreur lors de la suppression de la notification');
      console.error('Error deleting notification:', err);
      return false;
    }
  }, [api]);

  // Ajouter une nouvelle notification (pour les notifications en temps réel)
  const addNotification = useCallback((notification: Notification) => {
    setNotificationsList(prev => [notification, ...prev]);
    
    // Incrémenter le compteur si la notification n'est pas lue
    if (!notification.is_read) {
      setUnreadCount(prev => prev + 1);
    }
  }, []);

  // Effet pour charger les notifications au montage
  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  return {
    notifications: notificationsList,
    unreadCount,
    loading,
    error,
    fetchNotifications,
    fetchUnreadCount,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    addNotification,
    clearError: () => setError(null)
  };
}; 