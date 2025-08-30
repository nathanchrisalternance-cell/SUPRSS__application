import React, { useEffect, useState, useRef, useMemo, useCallback } from 'react';
import { getConversationMessages } from '../api/messagingService'; // Import the new service
import { 
  Search, 
  Send,
  Paperclip,
  Mic,
  MessageCircle,
  Moon,
  Sun
} from 'lucide-react';

type Chat = {
  id: string;
  name: string;
  lastMessage: string;
  time: string;
  isActive: boolean;
  initials: string;
  conversationId: string;
};

type MessageType = {
  id: string;
  sender: string;
  message: string;
  time: string;
  isOwn: boolean;
  conversationId: string;
  read?: boolean; // Add read status
};

const Chat = () => {
  const [selectedChat, setSelectedChat] = useState<number | null>(null);
  const [message, setMessage] = useState('');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(false);
  const ws = useRef<WebSocket | null>(null);
  const [allMessages, setAllMessages] = useState<MessageType[]>([]); // To store messages for all conversations
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const mockUserId = "u1"; // Placeholder for the current user's ID
  const [typingUsers, setTypingUsers] = useState<{[key: string]: string}>({}); // {userId: username}
  const [isLastMessageReadByAll, setIsLastMessageReadByAll] = useState(false);

  const chats: Chat[] = useMemo(() => [
    {
      id: "1",
      name: 'Waldemar Mannering',
      lastMessage: 'Refer friends. Get rewards.',
      time: '5 Minutes',
      isActive: true,
      initials: 'WM',
      conversationId: 'conv-1'
    },
    {
      id: "2",
      name: 'Felecia Rower',
      lastMessage: 'I will purchase it for sure. 👍',
      time: '30 Minutes',
      isActive: false,
      initials: 'FR',
      conversationId: 'conv-2'
    },
    {
      id: "3",
      name: 'Calvin Moore',
      lastMessage: 'If it takes long you can mail inbox user',
      time: '1 Day',
      isActive: true,
      initials: 'CM',
      conversationId: 'conv-3'
    }
  ], []);

  // Filter messages based on selected chat
  const currentChatMessages = useMemo(() => {
    if (selectedChat === null) return [];
    const conversationId = chats[selectedChat].conversationId;
    return allMessages.filter(msg => msg.conversationId === conversationId);
  }, [selectedChat, allMessages, chats]);

  useEffect(() => {
    if (selectedChat === null) return; // Add an early exit if no chat is selected

    const conversationId = chats[selectedChat].conversationId;
    // Fetch historical messages for the selected conversation
    const fetchMessages = async () => {
      try {
        const response = await getConversationMessages(conversationId);
        const fetchedMessages: MessageType[] = response.map((msg: any) => ({
          id: msg.id,
          sender: msg.sender.username,
          message: msg.content,
          time: new Date(msg.created_at).toLocaleTimeString(),
          isOwn: msg.sender.id === mockUserId,
          conversationId: msg.conversation,
          read: msg.is_read, // Assuming the API returns an is_read field
        }));
        setAllMessages(prev => {
          const otherMessages = prev.filter(msg => msg.conversationId !== conversationId);
          return [...otherMessages, ...fetchedMessages];
        });
      } catch (error) {
        console.error("Failed to fetch historical messages:", error);
      }
    };

    fetchMessages();

    ws.current = new WebSocket(
      `ws://localhost:8000/ws/chat/${conversationId}/`
    );

    ws.current.onopen = () => {
      console.log("WebSocket Connected");
    };

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log("Received message:", data);
      if (data.type === 'chat_message') {
        setAllMessages(prev => [...prev, {
          id: data.message.id,
          sender: data.message.sender,
          message: data.message.content,
          time: new Date(data.message.timestamp).toLocaleTimeString(),
          isOwn: data.message.sender_id === mockUserId, // Use mockUserId
          conversationId: data.message.conversation_id,
          read: data.message.read, // Add read status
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
    };

    ws.current.onclose = () => {
      console.log("WebSocket Disconnected");
    };

    ws.current.onerror = (error) => {
      console.error("WebSocket Error:", error);
    };

    return () => {
      ws.current?.close();
    };
  }, [selectedChat, chats, mockUserId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    // Check if the last message is read by all (simplified for now)
    if (currentChatMessages.length > 0) {
      const lastMessage = currentChatMessages[currentChatMessages.length - 1];
      setIsLastMessageReadByAll(lastMessage.isOwn && lastMessage.read === true);
    }
  }, [currentChatMessages]);

  const sendMessage = () => {
    if (message.trim() && ws.current?.readyState === WebSocket.OPEN && selectedChat !== null) {
      ws.current.send(JSON.stringify({
        type: "chat_message",
        message: message,
        conversation_id: chats[selectedChat].conversationId,
      }));
      setMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && selectedChat !== null) {
      sendMessage();
    }
  };

  const toggleDarkMode = useCallback(() => {
    setIsDarkMode(prevMode => !prevMode);
  }, []);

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
        
        {/* Header avec bouton mode sombre */}
        <div className={`p-4 border-b flex justify-between items-center ${
          isDarkMode ? 'border-gray-700' : 'border-gray-200'
        }`}>
          <h2 className={`text-lg font-semibold ${
            isDarkMode ? 'text-gray-100' : 'text-gray-800'
          }`}>Messages</h2>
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
              placeholder="Search..."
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
            <h3 className="text-sm font-semibold text-blue-600 mb-3">Chats</h3>
            <div className="space-y-1">
              {chats.map((chat, index) => (
                <div
                  key={chat.id}
                  onClick={() => {
                    setSelectedChat(index);
                    setIsMobileMenuOpen(false);
                  }}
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
                      {chat.isActive && (
                        <div className="flex items-center mt-1">
                          <div className={`w-2 h-2 rounded-full ${
                            selectedChat === index ? 'bg-green-300' : 'bg-green-500'
                          }`}></div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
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
                  {chats[selectedChat]?.initials}
                </div>
                <div className="ml-3">
                  <h2 className={`font-semibold ${
                    isDarkMode ? 'text-gray-100' : 'text-gray-800'
                  }`}>{chats[selectedChat]?.name}</h2>
                  {Object.keys(typingUsers).length > 0 && (
                    <p className={`text-xs ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                      {Object.values(typingUsers).join(', ')} is typing...
                    </p>
                  )}
               
                </div>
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
                    {!msg.isOwn && chats[selectedChat] && (
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium flex-shrink-0 ${
                        isDarkMode 
                          ? 'bg-gray-700 text-gray-300' 
                          : 'bg-gray-200 text-gray-600'
                      }`}>
                        {chats[selectedChat].initials}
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
                    {msg.isOwn && chats[selectedChat] && (
                      <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-xs font-medium text-blue-600 flex-shrink-0">
                        {chats[selectedChat].initials}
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
                    placeholder="Type your message here..."
                    className={`w-full px-4 py-2 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                      isDarkMode
                        ? 'bg-gray-700 border-gray-600 text-gray-100 placeholder-gray-400'
                        : 'bg-gray-50 border-gray-300 text-gray-900 placeholder-gray-500'
                    }`}
                  />
                </div>
              
                <button
                  onClick={sendMessage}
                  className="px-4 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center space-x-2"
                >
                  <span className="text-sm font-medium">Send</span>
                  <Send size={16} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default Chat;