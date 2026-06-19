import React, { useState, useEffect, useRef } from 'react';
import { MessageSquare, Send, X, Bot, RefreshCw, HelpCircle } from 'lucide-react';

const API_BASE = 'http://localhost:5005';

export default function ChatWindow({ isOpen, onClose }) {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      sender: 'bot',
      text: "Hello! I'm your AI Assistant. Ask me anything or choose a quick option below!",
      timestamp: new Date()
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const messagesEndRef = useRef(null);

  // Initialize or fetch existing session ID from local storage
  useEffect(() => {
    let savedSession = localStorage.getItem('chatbot_session_id');
    if (!savedSession) {
      savedSession = Math.random().toString(36).substring(2, 15);
      localStorage.setItem('chatbot_session_id', savedSession);
    }
    setSessionId(savedSession);
  }, []);

  // Auto scroll to bottom when messages load
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const handleSendMessage = async (textToSend) => {
    const text = textToSend || inputText.trim();
    if (!text) return;

    if (!textToSend) {
      setInputText('');
    }

    // Add user message locally
    const userMsg = {
      id: Date.now().toString(),
      sender: 'user',
      text: text,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMsg]);
    setIsTyping(true);

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          session_id: sessionId
        })
      });
      const data = await response.json();
      
      setIsTyping(false);
      
      if (data.response) {
        setMessages(prev => [...prev, {
          id: Date.now().toString() + '-reply',
          sender: 'bot',
          text: data.response,
          timestamp: new Date()
        }]);
      } else {
        throw new Error("Invalid response format");
      }
    } catch (err) {
      setIsTyping(false);
      setMessages(prev => [...prev, {
        id: Date.now().toString() + '-err',
        sender: 'bot',
        text: "Sorry, I'm having trouble connecting to my brain server. Please check if the Flask backend is running.",
        timestamp: new Date()
      }]);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const clearSession = () => {
    const newSession = Math.random().toString(36).substring(2, 15);
    localStorage.setItem('chatbot_session_id', newSession);
    setSessionId(newSession);
    setMessages([
      {
        id: Date.now().toString(),
        sender: 'bot',
        text: "Conversation history cleared! Let's start fresh. How can I help you?",
        timestamp: new Date()
      }
    ]);
  };

  const quickReplies = [
    { text: "Who are you?", icon: <HelpCircle size={12} /> },
    { text: "I want to place an order", icon: <HelpCircle size={12} /> },
    { text: "What are your business hours?", icon: <HelpCircle size={12} /> },
    { text: "What payment methods do you accept?", icon: <HelpCircle size={12} /> }
  ];

  if (!isOpen) {
    return (
      <button 
        onClick={onClose}
        className="floating-chat-bubble-trigger btn-primary"
        title="Open Support Chatbot"
      >
        <MessageSquare size={22} />
      </button>
    );
  }

  return (
    <div className="chat-widget-window glass-panel animate-fade-in">
      {/* Header */}
      <div className="chat-widget-header">
        <div className="chat-header-profile">
          <div className="chat-profile-avatar-box">
            <div className="avatar-ring">
              <Bot size={18} color="white" />
            </div>
            <span className="online-dot"></span>
          </div>
          <div className="chat-profile-text">
            <h4 className="text-glow">AlphaBot AI</h4>
            <span>Online</span>
          </div>
        </div>
        <div className="chat-header-actions">
          <button 
            onClick={clearSession}
            title="Clear Chat History"
            className="chat-header-btn"
          >
            <RefreshCw size={14} />
          </button>
          <button 
            onClick={onClose}
            title="Close Chat"
            className="chat-header-btn"
          >
            <X size={15} />
          </button>
        </div>
      </div>

      {/* Messages Scroller */}
      <div className="chat-messages-container">
        {messages.map((msg) => (
          <div 
            key={msg.id}
            className={`chat-bubble-row ${msg.sender === 'bot' ? 'bot' : 'user'}`}
          >
            {msg.sender === 'bot' && (
              <div className="chat-bubble-icon">
                <Bot size={13} />
              </div>
            )}
            
            <div className="chat-bubble-text">
              {msg.text}
              <div className="bubble-timestamp">
                {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </div>
            </div>
          </div>
        ))}
        
        {isTyping && (
          <div className="chat-bubble-row bot">
            <div className="chat-bubble-icon">
              <Bot size={13} />
            </div>
            <div className="chat-bubble-text">
              <div className="typing-indicator">
                <span className="typing-dot"></span>
                <span className="typing-dot"></span>
                <span className="typing-dot"></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick replies */}
      {messages.length < 5 && (
        <div className="chat-widget-quick-replies">
          {quickReplies.map((reply, i) => (
            <button
              key={i}
              onClick={() => handleSendMessage(reply.text)}
              className="quick-reply-pill-btn"
            >
              {reply.icon}
              {reply.text}
            </button>
          ))}
        </div>
      )}

      {/* Input Form */}
      <div className="chat-widget-input-bar">
        <input
          type="text"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Type your message..."
        />
        <button
          onClick={() => handleSendMessage()}
          disabled={!inputText.trim()}
          className="chat-send-btn-circle"
        >
          <Send size={14} color="white" />
        </button>
      </div>
    </div>
  );
}
