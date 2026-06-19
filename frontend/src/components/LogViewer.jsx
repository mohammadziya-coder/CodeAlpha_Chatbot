import React, { useState } from 'react';
import { Search, Calendar } from 'lucide-react';

export default function LogViewer({ logs, onRefresh }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [tagFilter, setTagFilter] = useState('all');

  const filteredLogs = logs.filter(log => {
    const query = log.user_message.toLowerCase();
    const reply = log.bot_response.toLowerCase();
    const tag = log.matched_tag.toLowerCase();
    const sId = log.session_id.toLowerCase();
    const matchSearch = query.includes(searchTerm.toLowerCase()) || 
                        reply.includes(searchTerm.toLowerCase()) ||
                        tag.includes(searchTerm.toLowerCase()) ||
                        sId.includes(searchTerm.toLowerCase());

    if (tagFilter === 'all') return matchSearch;
    if (tagFilter === 'fallback') return matchSearch && log.matched_tag === 'fallback';
    if (tagFilter === 'confident') return matchSearch && log.confidence >= 0.8;
    if (tagFilter === 'uncertain') return matchSearch && log.confidence < 0.6 && log.matched_tag !== 'fallback';
    return matchSearch;
  });

  const getConfidenceClass = (conf, tag) => {
    if (tag === 'fallback') return 'low';
    if (conf >= 0.8) return 'high';
    if (conf >= 0.5) return 'medium';
    return 'low';
  };

  return (
    <div className="viewport-content-wrapper">
      {/* Title */}
      <div className="viewport-header">
        <div>
          <h2>Conversation Logs</h2>
          <p>Inspect individual chatbot interactions and check prediction accuracies.</p>
        </div>
        <button onClick={onRefresh} className="btn-secondary">
          Refresh Logs
        </button>
      </div>

      {/* Filters & Search Bar */}
      <div className="search-filter-grid">
        <div className="search-field-box">
          <input 
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search queries, responses, tags, or session keys..."
          />
          <Search className="search-icon" size={16} />
        </div>

        <select
          value={tagFilter}
          onChange={(e) => setTagFilter(e.target.value)}
          className="filter-select"
        >
          <option value="all">All Interactions</option>
          <option value="fallback">Fallback Matches (Errors/Unanswered)</option>
          <option value="confident">High Confidence Matches (&ge; 80%)</option>
          <option value="uncertain">Low Confidence Matches (&lt; 60%)</option>
        </select>
      </div>

      {/* Logs Table */}
      <div className="logs-table-wrapper">
        <div className="logs-table-scroller">
          <table className="logs-table">
            <thead>
              <tr>
                <th style={{ width: '180px' }}>Timestamp</th>
                <th style={{ width: '120px' }}>Session ID</th>
                <th>User Query</th>
                <th>Bot Response</th>
                <th style={{ width: '130px' }}>Matched Intent</th>
                <th style={{ width: '110px', textAlign: 'right' }}>Confidence</th>
              </tr>
            </thead>
            <tbody>
              {filteredLogs.map((log) => (
                <tr key={log._id}>
                  <td className="logs-table-time">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                      <Calendar size={12} style={{ color: 'var(--text-muted)' }} />
                      {new Date(log.timestamp).toLocaleString()}
                    </div>
                  </td>
                  <td className="logs-table-session" title={log.session_id}>
                    {log.session_id.substring(0, 8)}...
                  </td>
                  <td className="logs-table-query">
                    {log.user_message}
                  </td>
                  <td className="logs-table-reply">
                    {log.bot_response}
                  </td>
                  <td>
                    <span className={`log-tag-badge ${log.matched_tag === 'fallback' ? 'fallback' : 'normal'}`}>
                      {log.matched_tag}
                    </span>
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    <span className={`confidence-gauge-badge ${getConfidenceClass(log.confidence, log.matched_tag)}`}>
                      {log.matched_tag === 'fallback' ? '0%' : `${Math.round(log.confidence * 100)}%`}
                    </span>
                  </td>
                </tr>
              ))}
              
              {filteredLogs.length === 0 && (
                <tr>
                  <td colSpan="6" style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>
                    No matching conversation logs found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
