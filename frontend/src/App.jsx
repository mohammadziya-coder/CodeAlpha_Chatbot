import React, { useState, useEffect } from 'react';
import { Bot, BarChart3, Database, History, Terminal, ArrowRight, Zap, Shield, CheckCircle2, AlertTriangle, Info } from 'lucide-react';

import ChatWindow from './components/ChatWindow';
import AdminDashboard from './components/AdminDashboard';
import IntentManager from './components/IntentManager';
import LogViewer from './components/LogViewer';

const API_BASE = 'http://localhost:5005';

export default function App() {
  const [activeTab, setActiveTab] = useState('demo'); // 'demo' (landing page) or 'admin'
  const [adminSubTab, setAdminSubTab] = useState('analytics'); // 'analytics', 'intents', 'logs'
  
  // Data States
  const [intents, setIntents] = useState([]);
  const [logs, setLogs] = useState([]);
  const [analytics, setAnalytics] = useState({});
  
  // Loading & Action States
  const [isTraining, setIsTraining] = useState(false);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [toast, setToast] = useState(null);

  // Pre-fill state for quick intent adding from logs
  const [quickAddPattern, setQuickAddPattern] = useState(null);

  // Fetch initial dashboard and intents records
  const fetchAllData = async () => {
    try {
      const intentsRes = await fetch(`${API_BASE}/api/admin/intents`);
      if (intentsRes.ok) setIntents(await intentsRes.json());
      
      const logsRes = await fetch(`${API_BASE}/api/admin/logs`);
      if (logsRes.ok) setLogs(await logsRes.json());

      const analyticsRes = await fetch(`${API_BASE}/api/admin/analytics`);
      if (analyticsRes.ok) setAnalytics(await analyticsRes.json());
    } catch (e) {
      showToast("Cannot connect to Flask server. Please make sure the backend is active on port 5005.", "error");
    }
  };

  useEffect(() => {
    fetchAllData();
    // Poll data every 30 seconds for live admin view updates
    const interval = setInterval(fetchAllData, 30000);
    return () => clearInterval(interval);
  }, []);

  const showToast = (message, type = 'info') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 4000);
  };

  const handleTrainModel = async () => {
    setIsTraining(true);
    showToast("Commencing NLP neural network training on database...", "info");
    
    try {
      const response = await fetch(`${API_BASE}/api/admin/train`, { method: 'POST' });
      const data = await response.json();
      
      setIsTraining(false);
      if (response.ok) {
        showToast("AI Model successfully retrained & deployed!", "success");
        fetchAllData();
      } else {
        throw new Error(data.error || "Training failed");
      }
    } catch (err) {
      setIsTraining(false);
      showToast(err.message, "error");
    }
  };

  // Switch tabs to intent manager and inject the query pattern
  const handleQuickAddIntent = (query) => {
    setActiveTab('admin');
    setAdminSubTab('intents');
    setQuickAddPattern(query);
    showToast(`Injected query: "${query}" to patterns. Complete form to save.`, "info");
  };

  return (
    <div className="app-container">
      {/* Navbar */}
      <nav className="nav-bar">
        <div className="logo" onClick={() => setActiveTab('demo')}>
          <Bot size={28} style={{ color: 'var(--primary)' }} />
          <span>AlphaCore AI</span>
        </div>
        <div className="nav-links">
          <button 
            onClick={() => setActiveTab('demo')} 
            className={`nav-link ${activeTab === 'demo' ? 'active' : ''}`}
          >
            <Zap size={15} />
            Landing Demo
          </button>
          <button 
            onClick={() => { setActiveTab('admin'); fetchAllData(); }} 
            className={`nav-link ${activeTab === 'admin' ? 'active' : ''}`}
          >
            <Terminal size={15} />
            Control Center
          </button>
        </div>
      </nav>

      {/* Main Panel Content */}
      <main className="main-content">
        {activeTab === 'demo' ? (
          /* Client Landing Page Demo */
          <div className="landing-grid animate-fade-in">
            <div className="hero-content">
              <span className="badge-tag">
                🚀 Next-Generation Virtual Agents
              </span>
              <h1 className="hero-title text-glow">
                Intelligent Customer Conversations, <br/>
                <span>Hosted in the Cloud.</span>
              </h1>
              <p className="hero-desc">
                Empower your website with a Retrieval-Based NLP Chatbot. Built with Flask, NLTK, and MongoDB Atlas to provide instant responses, session state tracking, context awareness, and a comprehensive analytics control panel.
              </p>
              
              <div className="btn-group">
                <button 
                  onClick={() => setIsChatOpen(true)}
                  className="btn-primary"
                >
                  Launch Live Chat
                  <ArrowRight size={16} />
                </button>
                <button 
                  onClick={() => setActiveTab('admin')}
                  className="btn-secondary"
                >
                  Access Admin Panel
                </button>
              </div>

              {/* Highlights cards */}
              <div className="feature-highlights">
                <div className="highlight-card glass-panel">
                  <div className="highlight-icon">
                    <Zap size={16} />
                  </div>
                  <h4>Instant Response</h4>
                  <p>Low-latency NLTK inference with sub-50ms execution times.</p>
                </div>

                <div className="highlight-card glass-panel">
                  <div className="highlight-icon cyan">
                    <Shield size={16} />
                  </div>
                  <h4>Context Manager</h4>
                  <p>Intelligent state tracking to guide complex ordering flows.</p>
                </div>

                <div className="highlight-card glass-panel">
                  <div className="highlight-icon green">
                    <BarChart3 size={16} />
                  </div>
                  <h4>Rich Analytics</h4>
                  <p>Trace prediction confidence and retrain model in one click.</p>
                </div>
              </div>
            </div>

            {/* Visual Preview Side Column */}
            <div className="hero-visual-col">
              <div className="preview-mockup-frame glass-panel">
                <div className="preview-mockup-header">
                  <div className="preview-mockup-avatar">
                    <div className="avatar-circle">
                      <Bot size={16} color="white" />
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.75rem', fontWeight: 'bold' }}>AlphaCore Web UI</h4>
                      <span style={{ fontSize: '0.55rem', color: 'var(--success)', fontWeight: 'bold' }}>Active Node</span>
                    </div>
                  </div>
                  <span className="online-dot" style={{ position: 'static', width: '8px', height: '8px' }}></span>
                </div>
                
                <div className="preview-mockup-messages">
                  <div className="bubble-left">
                    How do I reset my account password?
                  </div>
                  <div className="bubble-right">
                    To reset your password, visit the login page and click 'Forgot Password' to receive a recovery email.
                  </div>
                  <div style={{ color: 'var(--text-muted)', fontSize: '0.65rem', textAlign: 'center', fontStyle: 'italic', marginTop: '0.5rem' }}>
                    Click 'Launch Live Chat' in the bottom right corner to test the fully functional chatbot.
                  </div>
                </div>
                
                <div className="preview-mockup-input">
                  Ask a question...
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Secure Administrative dashboard */
          <div className="admin-grid-layout animate-fade-in">
            {/* Sidebar navigation */}
            <div className="admin-sidebar">
              <button 
                onClick={() => setAdminSubTab('analytics')}
                className={`sidebar-tab-btn ${adminSubTab === 'analytics' ? 'active' : ''}`}
              >
                <BarChart3 size={18} />
                Analytics & Logs
              </button>

              <button 
                onClick={() => setAdminSubTab('intents')}
                className={`sidebar-tab-btn ${adminSubTab === 'intents' ? 'active' : ''}`}
              >
                <Database size={18} />
                Intents & FAQ Setup
              </button>

              <button 
                onClick={() => setAdminSubTab('logs')}
                className={`sidebar-tab-btn ${adminSubTab === 'logs' ? 'active' : ''}`}
              >
                <History size={18} />
                Live Conversation Log
              </button>
            </div>

            {/* Inner Dashboard Viewports */}
            <div className="admin-viewport glass-panel">
              {adminSubTab === 'analytics' && (
                <AdminDashboard 
                  analytics={analytics} 
                  isTraining={isTraining} 
                  triggerTrain={handleTrainModel} 
                  onQuickAddIntent={handleQuickAddIntent} 
                />
              )}
              {adminSubTab === 'intents' && (
                <IntentManager 
                  intents={intents} 
                  onRefresh={fetchAllData}
                  triggerTrain={handleTrainModel}
                  isTraining={isTraining}
                  showToast={showToast}
                  quickAddPattern={quickAddPattern}
                  clearQuickAddPattern={() => setQuickAddPattern(null)}
                />
              )}
              {adminSubTab === 'logs' && (
                <LogViewer 
                  logs={logs} 
                  onRefresh={fetchAllData} 
                />
              )}
            </div>
          </div>
        )}
      </main>

      {/* Floating Chat widget */}
      <ChatWindow isOpen={isChatOpen} onClose={() => setIsChatOpen(!isChatOpen)} />

      {/* Notification Toast Component */}
      {toast && (
        <div className={`toast-notification ${
          toast.type === 'success' ? 'toast-success' : toast.type === 'error' ? 'toast-error' : 'toast-info'
        }`}>
          {toast.type === 'success' && <CheckCircle2 size={18} style={{ color: 'var(--success)' }} />}
          {toast.type === 'error' && <AlertTriangle size={18} style={{ color: 'var(--error)' }} />}
          {toast.type === 'info' && <Info size={18} style={{ color: 'var(--primary)' }} />}
          <span style={{ fontSize: '0.85rem', fontWeight: '600', color: 'white' }}>{toast.message}</span>
        </div>
      )}
    </div>
  );
}
