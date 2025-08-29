import React, { useState } from 'react';
import { 
  Search, 
  Send,
  Heart,
  MessageSquare,
  Users,
  Moon,
  Sun,
  Pin,
  MoreVertical,
  Smile
} from 'lucide-react';

const ForumDiscussion = () => {
  const [message, setMessage] = useState('');
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 1,
      author: 'Sarah Chen',
      avatar: 'SC',
      message: 'Salut tout le monde 👋 ! Bienvenue sur Spurss.',
      time: '14:30',
      likes: 5,
      replies: 3,
      isLiked: false,
      isPinned: false
    },
    {
      id: 2,
      author: 'Marc Dubois',
      avatar: 'MD',
      message: 'Merci Sarah ! Heureux de voir la plateforme en place 🚀',
      time: '14:32',
      likes: 8,
      replies: 1,
      isLiked: true,
      isPinned: false
    }
  ]);

  const onlineUsers = [
    { name: 'Sarah Chen', avatar: 'SC', status: 'En ligne' },
    { name: 'Marc Dubois', avatar: 'MD', status: 'En ligne' },
    { name: 'Alex Johnson', avatar: 'AJ', status: 'Absent' }
  ];

  const sendMessage = () => {
    if (message.trim()) {
      const newMessage = {
        id: Date.now(),
        author: 'Vous',
        avatar: 'V',
        message: message.trim(),
        time: new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }),
        likes: 0,
        replies: 0,
        isLiked: false,
        isPinned: false
      };
      setMessages(prev => [...prev, newMessage]);
      setMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const toggleLike = (messageId) => {
    setMessages(prev =>
      prev.map(msg =>
        msg.id === messageId
          ? {
              ...msg,
              isLiked: !msg.isLiked,
              likes: msg.isLiked ? msg.likes - 1 : msg.likes + 1
            }
          : msg
      )
    );
  };

  const toggleDarkMode = () => setIsDarkMode(!isDarkMode);

  return (
    <div className={`flex h-screen rounded-xl overflow-hidden ${isDarkMode ? 'bg-gray-900' : 'bg-gray-50'}`}>
      {/* Main Discussion Area */}
      <div className="flex flex-1 flex-col">
        {/* Header */}
        <div className={`border-b px-4 py-3 flex items-center justify-between ${
          isDarkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'
        }`}>
          <div>
            <h2 className={`font-bold text-lg ${isDarkMode ? 'text-gray-100' : 'text-gray-800'}`}>Spurss Forum</h2>
            <p className={`text-xs ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}>
              {onlineUsers.filter(u => u.status === 'En ligne').length} membres en ligne
            </p>
          </div>
          <button
            onClick={toggleDarkMode}
            className={`p-2 rounded-xl transition-colors ${
              isDarkMode ? 'hover:bg-gray-700 text-gray-300' : 'hover:bg-gray-100 text-gray-600'
            }`}
          >
            {isDarkMode ? <Sun size={18} /> : <Moon size={18} />}
          </button>
        </div>

        {/* Messages */}
        <div className={`flex-1 overflow-y-auto p-4 space-y-4 ${isDarkMode ? 'bg-gray-800' : 'bg-gray-50'}`}>
          {messages.map((msg) => (
            <div key={msg.id} className={`group ${isDarkMode ? 'hover:bg-gray-750' : 'hover:bg-gray-100'} -mx-4 px-4 py-2 rounded-xl transition-colors`}>
              <div className="flex space-x-3">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium flex-shrink-0 ${
                  msg.author === 'Vous'
                    ? 'bg-blue-100 text-blue-600'
                    : isDarkMode
                      ? 'bg-gray-700 text-gray-300'
                      : 'bg-gray-200 text-gray-600'
                }`}>
                  {msg.avatar}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className={`font-medium text-sm ${isDarkMode ? 'text-gray-100' : 'text-gray-800'}`}>{msg.author}</span>
                    <span className={`text-xs ${isDarkMode ? 'text-gray-500' : 'text-gray-400'}`}>{msg.time}</span>
                    {msg.isPinned && <Pin size={12} className="text-blue-500" />}
                  </div>
                  <p className={`text-sm leading-relaxed ${isDarkMode ? 'text-gray-200' : 'text-gray-700'}`}>{msg.message}</p>
                  
                  {/* Actions */}
                  <div className="flex items-center space-x-4 mt-2">
                    <button
                      onClick={() => toggleLike(msg.id)}
                      className={`flex items-center space-x-1 text-xs transition-colors ${
                        msg.isLiked
                          ? 'text-red-500'
                          : isDarkMode
                            ? 'text-gray-500 hover:text-red-400'
                            : 'text-gray-400 hover:text-red-500'
                      }`}
                    >
                      <Heart size={14} className={msg.isLiked ? 'fill-current' : ''} />
                      <span>{msg.likes}</span>
                    </button>
                    
                    <button className={`flex items-center space-x-1 text-xs transition-colors ${
                      isDarkMode ? 'text-gray-500 hover:text-blue-400' : 'text-gray-400 hover:text-blue-500'
                    }`}>
                      <MessageSquare size={14} />
                      <span>{msg.replies}</span>
                    </button>
                    
                    <button className={`opacity-0 group-hover:opacity-100 p-1 rounded transition-all ${
                      isDarkMode ? 'text-gray-500 hover:text-gray-300 hover:bg-gray-700' : 'text-gray-400 hover:text-gray-600 hover:bg-gray-200'
                    }`}>
                      <MoreVertical size={12} />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Message Input */}
        <div className={`border-t p-4 ${isDarkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'}`}>
          <div className="flex items-end space-x-3 mb-24">
            <div className="flex-1">
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Écrire un message..."
                rows="1"
                className={`w-full px-4 py-3 border rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                  isDarkMode
                    ? 'bg-gray-700 border-gray-600 text-gray-100 placeholder-gray-400'
                    : 'bg-gray-50 border-gray-300 text-gray-900 placeholder-gray-500'
                }`}
                style={{ minHeight: '44px', maxHeight: '120px' }}
              />
            </div>
            
            <div className="flex items-center space-x-2">
              <button className={`p-3 rounded-xl transition-colors ${
                isDarkMode
                  ? 'text-gray-400 hover:text-gray-300 hover:bg-gray-700'
                  : 'text-gray-500 hover:text-gray-600 hover:bg-gray-100'
              }`}>
                <Smile size={18} />
              </button>
              
              <button
                onClick={sendMessage}
                disabled={!message.trim()}
                className={`px-4 py-3 rounded-xl transition-colors flex items-center space-x-2 ${
                  message.trim()
                    ? 'bg-blue-600 text-white hover:bg-blue-700'
                    : isDarkMode
                      ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                      : 'bg-gray-200 text-gray-400 cursor-not-allowed'
                }`}
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Right Sidebar - Users Online */}
      <div className={`hidden xl:block w-64 ${isDarkMode ? 'bg-gray-800 border-gray-700' : 'bg-white border-gray-200'} border-l`}>
        <div className={`p-4 border-b ${isDarkMode ? 'border-gray-700' : 'border-gray-200'}`}>
          <h3 className={`font-semibold ${isDarkMode ? 'text-gray-100' : 'text-gray-800'}`}>Membres en ligne</h3>
          <p className={`text-xs ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}>{onlineUsers.length} membres</p>
        </div>
        
        <div className="p-4 space-y-3">
          {onlineUsers.map((user, index) => (
            <div key={index} className="flex items-center space-x-3">
              <div className="relative">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-medium ${
                  isDarkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-200 text-gray-600'
                }`}>
                  {user.avatar}
                </div>
                <div className={`absolute -bottom-1 -right-1 w-3 h-3 rounded-full border-2 ${
                  isDarkMode ? 'border-gray-800' : 'border-white'
                } ${
                  user.status === 'En ligne'
                    ? 'bg-green-500'
                    : user.status === 'Absent'
                      ? 'bg-yellow-500'
                      : 'bg-red-500'
                }`}></div>
              </div>
              <div className="flex-1 min-w-0">
                <p className={`text-sm font-medium truncate ${isDarkMode ? 'text-gray-200' : 'text-gray-700'}`}>{user.name}</p>
                <p className={`text-xs truncate ${isDarkMode ? 'text-gray-500' : 'text-gray-400'}`}>{user.status}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ForumDiscussion;
