import { useEffect, useRef, useCallback, useState } from 'react';

interface WebSocketMessage {
  type: string;
  [key: string]: any;
}

interface UseWebSocketOptions {
  url: string;
  onMessage?: (message: WebSocketMessage) => void;
  onOpen?: () => void;
  onClose?: () => void;
  onError?: (error: Event) => void;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
}

export const useWebSocket = ({
  url,
  onMessage,
  onOpen,
  onClose,
  onError,
  reconnectInterval = 3000,
  maxReconnectAttempts = 3
}: UseWebSocketOptions) => {
  const ws = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const [isConnected, setIsConnected] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('disconnected');
  const previousUrlRef = useRef<string>('');

  const connect = useCallback(() => {
    // Nettoyer toute reconnexion en cours
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    // Fermer la connexion existante si elle existe
    if (ws.current) {
      ws.current.close();
      ws.current = null;
    }

    // Ne pas essayer de se connecter si l'URL est vide
    if (!url || url.trim() === '') {
      setConnectionStatus('disconnected');
      setIsConnected(false);
      return;
    }

    // Éviter les reconnexions inutiles si l'URL n'a pas changé
    if (previousUrlRef.current === url && ws.current?.readyState === WebSocket.OPEN) {
      return;
    }

    // Récupérer le token d'authentification
    const token = localStorage.getItem('authToken');
    if (!token) {
      console.log('No auth token found, skipping WebSocket connection');
      setConnectionStatus('error');
      return;
    }

    try {
      setConnectionStatus('connecting');
      previousUrlRef.current = url;
      
      // Ajouter le token à l'URL WebSocket
      const wsUrlWithToken = `${url}?token=${encodeURIComponent(token)}`;
      console.log('Connecting to WebSocket:', wsUrlWithToken);
      
      ws.current = new WebSocket(wsUrlWithToken);

      ws.current.onopen = () => {
        console.log('WebSocket connected successfully');
        setIsConnected(true);
        setConnectionStatus('connected');
        reconnectAttemptsRef.current = 0;
        onOpen?.();
      };

      ws.current.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          onMessage?.(message);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      ws.current.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason);
        setIsConnected(false);
        setConnectionStatus('disconnected');
        onClose?.();

        // Ne pas se reconnecter automatiquement si c'est une fermeture normale
        if (event.code === 1000 || event.code === 1001) {
          console.log('Normal WebSocket closure, not reconnecting');
          return;
        }

        // Tentative de reconnexion automatique seulement si l'URL n'a pas changé
        if (previousUrlRef.current === url && reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current++;
          console.log(`Attempting to reconnect... (${reconnectAttemptsRef.current}/${maxReconnectAttempts})`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, reconnectInterval * reconnectAttemptsRef.current); // Backoff exponentiel
        } else {
          setConnectionStatus('error');
          console.error('Max reconnection attempts reached or URL changed');
        }
      };

      ws.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setConnectionStatus('error');
        onError?.(error);
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      setConnectionStatus('error');
    }
  }, [url, onMessage, onOpen, onClose, onError, reconnectInterval, maxReconnectAttempts]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (ws.current) {
      ws.current.close(1000, 'Manual disconnect');
      ws.current = null;
    }

    setIsConnected(false);
    setConnectionStatus('disconnected');
    reconnectAttemptsRef.current = 0;
    previousUrlRef.current = '';
  }, []);

  const sendMessage = useCallback((message: WebSocketMessage) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(message));
      return true;
    }
    console.warn('WebSocket not connected, message not sent');
    return false;
  }, []);

  const sendTyping = useCallback((isTyping: boolean) => {
    return sendMessage({
      type: 'typing',
      is_typing: isTyping
    });
  }, [sendMessage]);

  const sendReadReceipt = useCallback((messageId: string) => {
    return sendMessage({
      type: 'read_receipt',
      message_id: messageId
    });
  }, [sendMessage]);

  useEffect(() => {
    // Se connecter seulement si l'URL a changé ou si on n'est pas connecté
    if (url && url.trim() !== '') {
      if (previousUrlRef.current !== url || !isConnected) {
        connect();
      }
    } else {
      disconnect();
    }

    return () => {
      // Nettoyer seulement si le composant se démonte
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [url, connect, disconnect, isConnected]);

  return {
    isConnected,
    connectionStatus,
    sendMessage,
    sendTyping,
    sendReadReceipt,
    connect,
    disconnect
  };
}; 