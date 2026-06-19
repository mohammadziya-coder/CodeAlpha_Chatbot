import React, { useState, useEffect } from 'react';
import { Plus, Trash2, Edit2, X, RefreshCw, Layers } from 'lucide-react';

export default function IntentManager({ 
  intents, 
  onRefresh, 
  triggerTrain, 
  isTraining, 
  showToast,
  quickAddPattern,
  clearQuickAddPattern
}) {
  const [editingIntent, setEditingIntent] = useState(null);
  const [formData, setFormData] = useState({
    tag: '',
    patterns: '',
    responses: '',
    context_set: '',
    context_filter: ''
  });
  const [isFormOpen, setIsFormOpen] = useState(false);
  const API_BASE = 'http://localhost:5005';

  // Listen to quick add patterns from logs
  useEffect(() => {
    if (quickAddPattern) {
      setIsFormOpen(true);
      setEditingIntent(null);
      setFormData({
        tag: '',
        patterns: quickAddPattern,
        responses: '',
        context_set: '',
        context_filter: ''
      });
      clearQuickAddPattern();
    }
  }, [quickAddPattern]);

  const resetForm = () => {
    setFormData({
      tag: '',
      patterns: '',
      responses: '',
      context_set: '',
      context_filter: ''
    });
    setEditingIntent(null);
  };

  const handleOpenCreate = () => {
    resetForm();
    setIsFormOpen(true);
  };

  const handleOpenEdit = (intent) => {
    setEditingIntent(intent);
    setFormData({
      tag: intent.tag,
      patterns: intent.patterns.join('\n'),
      responses: intent.responses.join('\n'),
      context_set: intent.context_set || '',
      context_filter: intent.context_filter || ''
    });
    setIsFormOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!formData.tag.trim() || !formData.patterns.trim() || !formData.responses.trim()) {
      showToast("Please fill in tag, patterns, and responses.", "error");
      return;
    }

    const payload = {
      tag: formData.tag.trim().toLowerCase(),
      patterns: formData.patterns.split('\n').map(p => p.trim()).filter(Boolean),
      responses: formData.responses.split('\n').map(r => r.trim()).filter(Boolean),
      context_set: formData.context_set.trim(),
      context_filter: formData.context_filter.trim()
    };

    try {
      let response;
      if (editingIntent) {
        // Edit PUT
        response = await fetch(`${API_BASE}/api/admin/intents/${editingIntent._id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
      } else {
        // Create POST
        response = await fetch(`${API_BASE}/api/admin/intents`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
      }

      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Failed to save intent");

      showToast(editingIntent ? "Intent updated successfully!" : "Intent created successfully!", "success");
      setIsFormOpen(false);
      resetForm();
      onRefresh(); // Refresh intents list
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this intent? This cannot be undone.")) return;

    try {
      const response = await fetch(`${API_BASE}/api/admin/intents/${id}`, {
        method: 'DELETE'
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Failed to delete intent");

      showToast("Intent deleted successfully!", "success");
      onRefresh();
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  return (
    <div className="viewport-content-wrapper">
      {/* Title Header */}
      <div className="viewport-header">
        <div>
          <h2>Intents & FAQs Database</h2>
          <p>Configure user pattern triggers, system responses, and contextual constraints.</p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button 
            onClick={triggerTrain} 
            disabled={isTraining}
            className="btn-secondary"
          >
            <RefreshCw size={15} className={isTraining ? 'animate-spin' : ''} />
            {isTraining ? 'Training AI Model...' : 'Train AI Model'}
          </button>
          <button onClick={handleOpenCreate} className="btn-primary">
            <Plus size={15} />
            Add Intent
          </button>
        </div>
      </div>

      {/* Editor Modal / Panel Form */}
      {isFormOpen && (
        <div className="intent-editor-form glass-panel animate-fade-in">
          <div className="intent-editor-title">
            <h3>{editingIntent ? 'Edit Intent' : 'Create New Intent'}</h3>
            <button 
              onClick={() => { setIsFormOpen(false); resetForm(); }} 
              style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: 'var(--text-secondary)' }}
            >
              <X size={18} />
            </button>
          </div>
          <form onSubmit={handleSave}>
            <div className="editor-form-grid">
              <div className="form-group-column">
                <div className="form-field">
                  <label>Intent Tag / Category</label>
                  <input 
                    type="text" 
                    value={formData.tag}
                    onChange={(e) => setFormData(prev => ({ ...prev, tag: e.target.value }))}
                    placeholder="e.g. check_refunds"
                    disabled={!!editingIntent}
                    required
                  />
                </div>

                <div className="form-field">
                  <label>Context Sets (Sets context state upon matching)</label>
                  <input 
                    type="text" 
                    value={formData.context_set}
                    onChange={(e) => setFormData(prev => ({ ...prev, context_set: e.target.value }))}
                    placeholder="e.g. refund_flow (optional)"
                  />
                </div>

                <div className="form-field">
                  <label>Context Filter (Only matches if context equals this)</label>
                  <input 
                    type="text" 
                    value={formData.context_filter}
                    onChange={(e) => setFormData(prev => ({ ...prev, context_filter: e.target.value }))}
                    placeholder="e.g. refund_flow (optional)"
                  />
                </div>
              </div>

              <div className="form-group-column">
                <div className="form-field">
                  <label>User Training Patterns (one per line)</label>
                  <textarea 
                    rows={4}
                    value={formData.patterns}
                    onChange={(e) => setFormData(prev => ({ ...prev, patterns: e.target.value }))}
                    placeholder="Can I return my order?&#10;How to initiate a refund?&#10;I want a return."
                    required
                  />
                </div>

                <div className="form-field">
                  <label>Bot Responses (one per line, random selection)</label>
                  <textarea 
                    rows={4}
                    value={formData.responses}
                    onChange={(e) => setFormData(prev => ({ ...prev, responses: e.target.value }))}
                    placeholder="We offer a 30-day return policy.&#10;You can return items by emailing returns@example.com."
                    required
                  />
                </div>
              </div>
            </div>

            <div className="form-actions">
              <button type="button" onClick={() => { setIsFormOpen(false); resetForm(); }} className="btn-secondary">Cancel</button>
              <button type="submit" className="btn-primary">Save Intent</button>
            </div>
          </form>
        </div>
      )}

      {/* Intents Data Grid */}
      <div className="intent-cards-list">
        {intents.map((intent) => (
          <div key={intent._id} className="intent-card glass-panel">
            <div className="intent-card-details">
              <div className="intent-card-badges">
                <span className="tag-badge">
                  #{intent.tag}
                </span>
                
                {intent.context_set && (
                  <span className="flow-badge set">
                    <Layers size={10} /> Sets: {intent.context_set}
                  </span>
                )}
                {intent.context_filter && (
                  <span className="flow-badge filter">
                    <Layers size={10} /> Filter: {intent.context_filter}
                  </span>
                )}
              </div>

              <div className="intent-card-patterns-grid">
                <div className="intent-card-column">
                  <h4>Patterns ({intent.patterns.length})</h4>
                  <ul>
                    {intent.patterns.slice(0, 4).map((p, i) => (
                      <li key={i}>{p}</li>
                    ))}
                    {intent.patterns.length > 4 && (
                      <li className="more-indicator">+{intent.patterns.length - 4} more patterns...</li>
                    )}
                  </ul>
                </div>

                <div className="intent-card-column">
                  <h4>Responses ({intent.responses.length})</h4>
                  <ul>
                    {intent.responses.slice(0, 3).map((r, i) => (
                      <li key={i} className="response-li">"{r}"</li>
                    ))}
                    {intent.responses.length > 3 && (
                      <li className="more-indicator">+{intent.responses.length - 3} more responses...</li>
                    )}
                  </ul>
                </div>
              </div>
            </div>

            {/* Actions Panel */}
            <div className="intent-card-actions">
              <button 
                onClick={() => handleOpenEdit(intent)} 
                title="Edit Intent"
                className="icon-btn-edit"
              >
                <Edit2 size={14} />
              </button>
              <button 
                onClick={() => handleDelete(intent._id)} 
                title="Delete Intent"
                className="icon-btn-delete"
              >
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        ))}
        
        {intents.length === 0 && (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '3rem', border: '1px dashed rgba(255,255,255,0.08)', borderRadius: '12px' }}>
            No intents configured. Click 'Add Intent' to create your first query trigger mapping.
          </div>
        )}
      </div>
    </div>
  );
}
