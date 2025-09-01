import React, { useEffect, useState, useRef, useMemo, useCallback } from 'react';
import { 
  Search, 
  Send,
  Paperclip,
  Mic,
  MessageCircle,
  Moon,
  Sun,
  Plus,
  MoreVertical
} from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';
import api from '../api';
import { conversations, messages, Conversation, Message } from '../api/messaging';
import { NotificationCenter } from '../components/NotificationCenter';
import { NewConversationModal } from '../components/NewConversationModal';


type Chat = {
  id: string;
  name: string;
  lastMessage: string;
  time: string;
  isActive: boolean;
  initials: string;
  conversationId: string;
  unreadCount: number;
};

type MessageType = {
  id: string;
  sender: string;
  message: string;
  time: string;
  isOwn: boolean;
  conversationId: string;
  read?: boolean;
};

const Chat = () => {
  const [selectedChat, setSelectedChat] = useState<number | null>(null);
  const [message, setMessage] = useState('');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [allMessages, setAllMessages] = useState<MessageType[]>([]);
  const [conversationsList, setConversationsList] = useState<Chat[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isNewConversationModalOpen, setIsNewConversationModalOpen] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [typingUsers, setTypingUsers] = useState<{[key: string]: string}>({});
  const [isLastMessageReadByAll, setIsLastMessageReadByAll] = useState(false);

  // WebSocket pour la conversation sélectionnée
  const conversationId = selectedChat !== null ? conversationsList[selectedChat]?.conversationId : null;
  const wsUrl = conversationId ? `ws://localhost:8000/ws/chat/${conversationId}/` : '';

  const { sendMessage: sendWsMessage, sendTyping, sendReadReceipt } = useWebSocket({
    url: wsUrl,
    onMessage: handleWebSocketMessage,
    onOpen: () => console.log('WebSocket connected to conversation'),
    onClose: () => console.log('WebSocket disconnected from conversation'),
    onError: (error) => console.error('WebSocket error:', error)
  });

  // Charger les conversations
  const loadConversations = useCallback(async () => {
    if (!api) return;
    
    setLoading(true);
    setError(null);
    
    try {
      const data = await conversations.getMyConversations(api)();
      
      const chats: Chat[] = data.map((conv: Conversation) => ({
        id: conv.id,
        name: conv.name || `Conversation avec ${conv.participants.map(p => p.username).join(', ')}`,
        lastMessage: 'Aucun message', // TODO: Récupérer le dernier message via une API séparée
        time: formatTime(conv.last_message_at || conv.updated_at),
        isActive: true, // TODO: Implémenter la logique de statut en ligne
        initials: getInitials(conv.name || conv.participants.map(p => p.username).join(', ')),
        conversationId: conv.id,
        unreadCount: 0 // TODO: Implémenter le compteur de messages non lus
      }));
      
      setConversationsList(chats);
    } catch (err: any) {
      setError(err.message || 'Erreur lors du chargement des conversations');
      console.error('Error loading conversations:', err);
    } finally {
      setLoading(false);
    }
  }, [api]);

  // Charger les messages d'une conversation (avec option de forcer le rechargement)
  const loadMessages = useCallback(async (convId: string, forceReload = false) => {
    if (!api) return;
    
    // Vérifier si les messages sont déjà chargés pour cette conversation (sauf si forceReload)
    if (!forceReload) {
      const existingMessages = allMessages.filter(msg => msg.conversationId === convId);
      if (existingMessages.length > 0) {
        console.log('Messages already loaded for conversation:', convId);
        return;
      }
    }
    
    try {
      console.log('Loading messages for conversation:', convId, forceReload ? '(forced reload)' : '');
      const data = await messages.getConversationMessages(api)(convId);
      console.log('Messages received:', data);
      
      const messageTypes: MessageType[] = data.map((msg: Message) => {
        const currentUserId = getCurrentUserId();
        const isOwn = currentUserId && msg.sender.id === currentUserId;
        
        return {
          id: msg.id,
          sender: msg.sender.username,
          message: msg.content,
          time: formatTime(msg.created_at),
          isOwn: isOwn,
          conversationId: convId, // Utiliser convId au lieu de msg.conversation
          read: msg.is_read
        };
      });
      
      console.log('Processed messages:', messageTypes);
      
      setAllMessages(prev => {
        const otherMessages = prev.filter(msg => msg.conversationId !== convId);
        return [...otherMessages, ...messageTypes];
      });
    } catch (err: any) {
      console.error('Error loading messages:', err);
    }
  }, [api, allMessages]);

  // Gérer les messages WebSocket
  function handleWebSocketMessage(data: any) {
    console.log("Received message:", data);
    
    if (data.type === 'chat_message') {
      setAllMessages(prev => [...prev, {
        id: data.message.id,
        sender: data.message.sender,
        message: data.message.content,
        time: formatTime(data.message.timestamp),
        isOwn: data.message.sender_id === getCurrentUserId(),
        conversationId: data.message.conversation_id,
        read: data.message.read,
      }]);
    } else if (data.type === 'user_typing') {
      if (data.is_typing) {
        setTypingUsers(prev => ({
          ...prev,
          [data.user_id]: data.username
        }));
      } else {
        setTypingUsers(prev => {
          const newTypingUsers = { ...prev };
          delete newTypingUsers[data.user_id];
          return newTypingUsers;
        });
      }
    } else if (data.type === 'read_receipt') {
      setAllMessages(prev =>
        prev.map(msg =>
          msg.id === data.message_id ? { ...msg, read: true } : msg
        )
      );
    }
  }

  // Envoyer un message
  const sendMessage = async () => {
    if (!message.trim() || !conversationId || !api) return;

    try {
      // Envoyer via l'API REST
      const messageData = {
        content: message.trim(),
        conversation: conversationId
      };
      
      await messages.sendMessage(api)(messageData);
      
      // Envoyer via WebSocket pour la synchronisation en temps réel
      sendWsMessage({
        type: "chat_message",
        message: message.trim(),
        conversation_id: conversationId,
      });
      
      setMessage('');
    } catch (err: any) {
      console.error('Error sending message:', err);
      setError('Erreur lors de l\'envoi du message');
    }
  };

  // Gérer la sélection d'une conversation
  const handleConversationSelect = useCallback(async (index: number) => {
    console.log('Selecting conversation at index:', index);
    setSelectedChat(index);
    setIsMobileMenuOpen(false);
    
    const conversation = conversationsList[index];
    console.log('Selected conversation:', conversation);
    
    if (conversation) {
      console.log('Loading messages for conversation ID:', conversation.conversationId);
      // Forcer le rechargement pour s'assurer d'avoir les messages les plus récents
      await loadMessages(conversation.conversationId, true);
      
      // Marquer la conversation comme lue
      try {
        await conversations.markAsRead(api!)(conversation.conversationId);
        console.log('Conversation marked as read');
      } catch (err) {
        console.error('Error marking conversation as read:', err);
      }
    } else {
      console.error('No conversation found at index:', index);
    }
  }, [conversationsList, loadMessages, api]);

  // Gérer la création d'une nouvelle conversation
  const handleNewConversation = useCallback((conversationId: string) => {
    // Recharger les conversations
    loadConversations();
    
    // Sélectionner la nouvelle conversation
    const newIndex = conversationsList.findIndex(c => c.conversationId === conversationId);
    if (newIndex !== -1) {
      setSelectedChat(newIndex);
    }
  }, [loadConversations, conversationsList]);

  // Effet pour charger les conversations au montage
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  // Effet pour charger les messages quand une conversation est sélectionnée
  useEffect(() => {
    // Ne pas charger automatiquement les messages ici
    // Ils seront chargés manuellement dans handleConversationSelect
  }, [conversationId, loadMessages]);

  // Filtrer les messages pour la conversation actuelle
  const currentChatMessages = useMemo(() => {
    if (selectedChat === null) return [];
    const conversationId = conversationsList[selectedChat]?.conversationId;
    return allMessages.filter(msg => msg.conversationId === conversationId);
  }, [selectedChat, allMessages, conversationsList]);

  // Effet pour faire défiler vers le bas des messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    
    if (currentChatMessages.length > 0) {
      const lastMessage = currentChatMessages[currentChatMessages.length - 1];
      setIsLastMessageReadByAll(lastMessage.isOwn && lastMessage.read === true);
    }
  }, [currentChatMessages]);

  // Gérer la frappe
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  // Gérer l'indicateur de frappe
  const handleTyping = useCallback((isTyping: boolean) => {
    if (conversationId) {
      sendTyping(isTyping);
    }
  }, [conversationId, sendTyping]);

  const toggleDarkMode = useCallback(() => {
    setIsDarkMode(prevMode => !prevMode);
  }, []);

  // Fonctions utilitaires
  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));
    
    if (diffInMinutes < 1) return 'À l\'instant';
    if (diffInMinutes < 60) return `Il y a ${diffInMinutes} min`;
    if (diffInMinutes < 1440) return `Il y a ${Math.floor(diffInMinutes / 60)}h`;
    return `Il y a ${Math.floor(diffInMinutes / 1440)}j`;
  };

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(word => word.charAt(0))
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  const getCurrentUserId = () => {
    // Récupérer l'ID de l'utilisateur connecté depuis le token JWT
    const token = localStorage.getItem('authToken');
    if (token) {
      try {
        // Décoder le token JWT (partie payload)
        const payload = JSON.parse(atob(token.split('.')[1]));
        console.log('Current user ID from token:', payload.user_id);
        return payload.user_id;
      } catch (error) {
        console.error('Error decoding JWT token:', error);
      }
    }
    console.warn('No auth token found or invalid token');
    return null;
  };

  // Composant pour l'état initial (aucune discussion sélectionnée)
  const EmptyState = () => (
    <div className={`flex-1 flex flex-col items-center justify-center p-8 ${
      isDarkMode ? 'bg-gray-800' : 'bg-gray-50'
    }`}>
      <div className="text-center max-w-md">
        <div className={`w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 ${
          isDarkMode ? 'bg-blue-900' : 'bg-blue-100'
        }`}>
          <MessageCircle size={40} className="text-blue-600" />
        </div>
        <h3 className={`text-xl font-semibold mb-2 ${
          isDarkMode ? 'text-gray-100' : 'text-gray-800'
        }`}>
          Sélectionnez une discussion
        </h3>
        <p className={`text-sm leading-relaxed ${
          isDarkMode ? 'text-gray-400' : 'text-gray-500'
        }`}>
          Choisissez une conversation dans la liste de gauche pour commencer à échanger des messages
        </p>
        <div className="mt-6 lg:hidden">
          <button
            onClick={() => setIsMobileMenuOpen(true)}
            className="px-4 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors text-sm font-medium"
          >
            Voir les discussions
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className={`flex h-screen rounded-xl overflow-hidden ${
      isDarkMode ? 'bg-gray-900' : 'bg-gray-50'
    }`}>
      {/* Sidebar */}
      <div className={`${isMobileMenuOpen ? 'block' : 'hidden'} lg:block w-full lg:w-80 ${
        isDarkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'
      } border-r flex flex-col`}>
        
        {/* Header avec bouton mode sombre et notifications */}
        <div className={`p-4 border-b flex justify-between items-center ${
          isDarkMode ? 'border-gray-700' : 'border-gray-200'
        }`}>
          <h2 className={`text-lg font-semibold ${
            isDarkMode ? 'text-gray-100' : 'text-gray-800'
          }`}>Messages</h2>
          <div className="flex items-center space-x-2">
            <NotificationCenter />
            <button
              onClick={toggleDarkMode}
              className={`p-2 rounded-xl transition-colors ${
                isDarkMode 
                  ? 'hover:bg-gray-700 text-gray-300' 
                  : 'hover:bg-gray-100 text-gray-600'
              }`}
              title={isDarkMode ? 'Mode clair' : 'Mode sombre'}
            >
              {isDarkMode ? <Sun size={18} /> : <Moon size={18} />}
            </button>
          </div>
        </div>

        {/* Bouton nouvelle conversation */}
        <div className={`p-4 border-b ${
          isDarkMode ? 'border-gray-700' : 'border-gray-200'
        }`}>
          <button
            onClick={() => setIsNewConversationModalOpen(true)}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center justify-center space-x-2"
          >
            <Plus size={16} />
            <span>Nouvelle conversation</span>
          </button>
        </div>





        {/* Search */}
        <div className={`p-4 border-b ${
          isDarkMode ? 'border-gray-700' : 'border-gray-200'
        }`}>
          <div className="relative">
            <Search className={`absolute left-3 top-1/2 transform -translate-y-1/2 ${
              isDarkMode ? 'text-gray-500' : 'text-gray-400'
            }`} size={16} />
            <input
              type="text"
              placeholder="Rechercher..."
              className={`w-full pl-10 pr-4 py-2 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                isDarkMode 
                  ? 'bg-gray-700 border-gray-600 text-gray-100 placeholder-gray-400' 
                  : 'bg-gray-50 border-gray-300 text-gray-900 placeholder-gray-500'
              }`}
            />
          </div>
        </div>

        {/* Chats Section */}
        <div className="flex-1 overflow-y-auto">
          <div className="p-4">
            <h3 className="text-sm font-semibold text-blue-600 mb-3">Conversations</h3>
            
            {loading ? (
              <div className="text-center py-4 text-gray-500">
                Chargement...
              </div>
            ) : error ? (
              <div className="text-center py-4 text-red-500">
                <p className="mb-2">{error}</p>
                <button
                  onClick={loadConversations}
                  className="text-sm text-blue-600 hover:text-blue-800"
                >
                  Réessayer
                </button>
              </div>
            ) : conversationsList.length === 0 ? (
              <div className="text-center py-4 text-gray-500">
                Aucune conversation
              </div>
            ) : (
              <div className="space-y-1">
                {conversationsList.map((chat, index) => (
                  <div
                    key={chat.id}
                    onClick={() => handleConversationSelect(index)}
                    className={`p-3 rounded-xl cursor-pointer transition-all duration-200 ${
                      selectedChat === index
                        ? 'bg-blue-600 text-white'
                        : isDarkMode
                          ? 'hover:bg-gray-700 text-gray-200'
                          : 'hover:bg-gray-50 text-gray-700'
                    }`}
                  >
                    <div className="flex items-center space-x-3">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium ${
                        selectedChat === index
                          ? 'bg-white text-blue-600'
                          : 'bg-blue-100 text-blue-600'
                      }`}>
                        {chat.initials}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex justify-between items-start">
                          <p className="font-medium text-sm truncate">{chat.name}</p>
                          <span className={`text-xs ${
                            selectedChat === index 
                              ? 'text-blue-200' 
                              : isDarkMode 
                                ? 'text-gray-400' 
                                : 'text-gray-500'
                          }`}>{chat.time}</span>
                        </div>
                        <p className={`text-xs mt-1 truncate ${
                          selectedChat === index 
                            ? 'text-blue-200' 
                            : isDarkMode 
                              ? 'text-gray-400' 
                              : 'text-gray-500'
                        }`}>
                          {chat.lastMessage}
                        </p>
                        {chat.unreadCount > 0 && (
                          <div className="flex items-center justify-between mt-1">
                            <div className={`w-2 h-2 rounded-full ${
                              selectedChat === index ? 'bg-green-300' : 'bg-green-500'
                            }`}></div>
                            <span className={`text-xs ${
                              selectedChat === index ? 'text-blue-200' : 'text-gray-500'
                            }`}>
                              {chat.unreadCount} nouveau(x)
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className={`${isMobileMenuOpen ? 'hidden' : 'flex'} lg:flex flex-1 flex-col`}>
        {selectedChat === null ? (
          <EmptyState />
        ) : (
          <>
            {/* Chat Header */}
            <div className={`border-b px-4 py-3 ${
              isDarkMode 
                ? 'bg-gray-800 border-gray-700' 
                : 'bg-white border-gray-200'
            }`}>
              <div className="flex items-center">
                <button
                  className={`lg:hidden p-2 rounded-xl mr-3 ${
                    isDarkMode ? 'hover:bg-gray-700' : 'hover:bg-gray-100'
                  }`}
                  onClick={() => setIsMobileMenuOpen(true)}
                >
                  <div className="w-5 h-5 flex flex-col justify-center space-y-1">
                    <div className={`w-full h-0.5 ${
                      isDarkMode ? 'bg-gray-400' : 'bg-gray-600'
                    }`}></div>
                    <div className={`w-full h-0.5 ${
                      isDarkMode ? 'bg-gray-400' : 'bg-gray-600'
                    }`}></div>
                    <div className={`w-full h-0.5 ${
                      isDarkMode ? 'bg-gray-400' : 'bg-gray-600'
                    }`}></div>
                  </div>
                </button>
                <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center text-sm font-medium text-blue-600">
                  {conversationsList[selectedChat]?.initials}
                </div>
                <div className="ml-3 flex-1">
                  <h2 className={`font-semibold ${
                    isDarkMode ? 'text-gray-100' : 'text-gray-800'
                  }`}>{conversationsList[selectedChat]?.name}</h2>
                  {Object.keys(typingUsers).length > 0 && (
                    <p className={`text-xs ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                      {Object.values(typingUsers).join(', ')} est en train d'écrire...
                    </p>
                  )}
                </div>
                <button className="p-2 hover:bg-gray-100 rounded-xl">
                  <MoreVertical size={16} />
                </button>
              </div>
            </div>

            {/* Messages */}
            <div className={`flex-1 overflow-y-auto p-4 space-y-4 ${
              isDarkMode ? 'bg-gray-800' : 'bg-gray-50'
            }`}>
              {currentChatMessages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.isOwn ? 'justify-end' : 'justify-start'}`}
                >
                  <div className="flex items-end space-x-2 max-w-xs lg:max-w-md">
                    {!msg.isOwn && conversationsList[selectedChat] && (
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0 ${
                        isDarkMode 
                          ? 'bg-gray-700 text-gray-300' 
                          : 'bg-gray-200 text-gray-600'
                      }`}>
                        {conversationsList[selectedChat].initials}
                      </div>
                    )}
                    <div className="flex flex-col">
                      <div
                        className={`px-4 py-2 rounded-2xl ${
                          msg.isOwn
                            ? 'bg-blue-600 text-white'
                            : isDarkMode
                              ? 'bg-gray-700 text-gray-100 border border-gray-600'
                              : 'bg-white border border-gray-200 text-gray-800'
                        }`}
                      >
                        <p className="text-sm">{msg.message}</p>
                      </div>
                      <div className={`text-xs mt-1 flex items-center gap-1 ${
                        isDarkMode ? 'text-gray-400' : 'text-gray-500'
                      } ${msg.isOwn ? 'text-right' : 'text-left'}`}>
                        {msg.time}
                        {msg.isOwn && msg.read && (
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            width="14"
                            height="14"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            className="lucide lucide-check-check text-blue-300"
                          >
                            <path d="M18 6 7 17l-5-5" />
                            <path d="m22 10-7.5 7.5L13 16" />
                          </svg>
                        )}
                      </div>
                    </div>
                    {msg.isOwn && conversationsList[selectedChat] && (
                      <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-xs font-medium text-blue-600 flex-shrink-0">
                        {conversationsList[selectedChat].initials}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            {/* Message Input */}
            <div className={`border-t p-4 mb-24 ${
              isDarkMode 
                ? 'bg-gray-800 border-gray-700' 
                : 'bg-white border-gray-200'
            }`}>
              <div className="flex items-center space-x-3">
                <div className="flex-1 relative">
                  <input
                    type="text"
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    onKeyPress={handleKeyPress}
                    onFocus={() => handleTyping(true)}
                    onBlur={() => handleTyping(false)}
                    placeholder="Tapez votre message ici..."
                    className={`w-full px-4 py-2 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                      isDarkMode
                        ? 'bg-gray-700 border-gray-600 text-gray-100 placeholder-gray-400'
                        : 'bg-gray-50 border-gray-300 text-gray-900 placeholder-gray-500'
                    }`}
                  />
                </div>
              
                <button
                  onClick={sendMessage}
                  disabled={!message.trim()}
                  className="px-4 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center space-x-2"
                >
                  <span className="text-sm font-medium">Envoyer</span>
                  <Send size={16} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Modal nouvelle conversation */}
      <NewConversationModal
        isOpen={isNewConversationModalOpen}
        onClose={() => setIsNewConversationModalOpen(false)}
        onConversationCreated={handleNewConversation}
      />
    </div>
  );
};

export default Chat;