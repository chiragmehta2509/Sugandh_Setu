import React, { useState, useEffect } from 'react';
import NotificationForm from '../../components/admin/NotificationForm';
import ConfirmDialog from '../../components/admin/ConfirmDialog';
import api from '../../services/api';
import './NotificationManagementPage.css';

const NotificationManagementPage = () => {
  const [notifications, setNotifications] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingNotification, setEditingNotification] = useState(null);
  const [deleteDialog, setDeleteDialog] = useState({ isOpen: false, notification: null });
  const [sendDialog, setSendDialog] = useState({ isOpen: false, notification: null });
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    type: 'all',
    status: 'all',
    priority: 'all'
  });

  useEffect(() => {
    fetchNotifications();
    fetchAnalytics();
  }, []);

  const fetchNotifications = async () => {
    try {
      setLoading(true);
      const response = await api.get('/admin/notifications');
      setNotifications(response.data.notifications || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalytics = async () => {
    try {
      const response = await api.get('/admin/notifications/analytics');
      setAnalytics(response.data);
    } catch (err) {
      console.error('Error fetching analytics:', err);
    }
  };

  const handleCreate = async (data) => {
    try {
      await api.post('/admin/notifications', data);
      await fetchNotifications();
      await fetchAnalytics();
      setShowForm(false);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUpdate = async (data) => {
    try {
      await api.put(`/admin/notifications/${editingNotification.id}`, data);
      await fetchNotifications();
      await fetchAnalytics();
      setShowForm(false);
      setEditingNotification(null);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async () => {
    try {
      await api.delete(`/admin/notifications/${deleteDialog.notification.id}`);
      await fetchNotifications();
      await fetchAnalytics();
      setDeleteDialog({ isOpen: false, notification: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSend = async () => {
    try {
      await api.post(`/admin/notifications/${sendDialog.notification.id}/send`);
      await fetchNotifications();
      await fetchAnalytics();
      setSendDialog({ isOpen: false, notification: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleEdit = (notification) => {
    setEditingNotification(notification);
    setShowForm(true);
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'info': return 'ℹ️';
      case 'success': return '✅';
      case 'warning': return '⚠️';
      case 'error': return '❌';
      case 'announcement': return '📢';
      case 'system': return '⚙️';
      case 'event': return '📅';
      case 'milestone': return '🏆';
      default: return '📝';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'urgent': return '#d32f2f';
      case 'high': return '#f44336';
      case 'medium': return '#ff9800';
      case 'low': return '#4caf50';
      default: return '#2196f3';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'sent': return '#4caf50';
      case 'scheduled': return '#2196f3';
      case 'draft': return '#ff9800';
      case 'archived': return '#9e9e9e';
      default: return '#2196f3';
    }
  };

  const getAudienceIcon = (audience) => {
    switch (audience) {
      case 'all_users': return '👥';
      case 'farmers': return '👨‍🌾';
      case 'admins': return '👨‍💼';
      case 'stakeholders': return '🤝';
      case 'active_users': return '⭐';
      default: return '👤';
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const filteredNotifications = notifications.filter(notification => {
    if (filters.type !== 'all' && notification.type !== filters.type) return false;
    if (filters.status !== 'all' && notification.status !== filters.status) return false;
    if (filters.priority !== 'all' && notification.priority !== filters.priority) return false;
    return true;
  });

  if (showForm) {
    return (
      <NotificationForm
        notification={editingNotification}
        onSubmit={editingNotification ? handleUpdate : handleCreate}
        onCancel={() => {
          setShowForm(false);
          setEditingNotification(null);
        }}
      />
    );
  }

  return (
    <div className="notification-management-page">
      <div className="management-header">
        <h1>🔔 Notification Management</h1>
        <button onClick={() => setShowForm(true)} className="btn-add">
          Create Notification
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      {/* Analytics Dashboard */}
      {analytics && (
        <div className="analytics-section">
          <h2>Analytics Overview</h2>
          <div className="analytics-grid">
            <div className="analytics-card">
              <div className="analytics-number">{analytics.total_notifications}</div>
              <div className="analytics-label">Total Notifications</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.sent_notifications}</div>
              <div className="analytics-label">Sent</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.scheduled_notifications}</div>
              <div className="analytics-label">Scheduled</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.draft_notifications}</div>
              <div className="analytics-label">Drafts</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.total_recipients.toLocaleString()}</div>
              <div className="analytics-label">Total Recipients</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.open_rate}%</div>
              <div className="analytics-label">Open Rate</div>
            </div>
            <div className="analytics-card">
              <div className="analytics-number">{analytics.click_rate}%</div>
              <div className="analytics-label">Click Rate</div>
            </div>
          </div>
        </div>
      )}

      <div className="notification-filters">
        <div className="filter-group">
          <label>Type:</label>
          <select 
            value={filters.type} 
            onChange={(e) => setFilters({...filters, type: e.target.value})}
          >
            <option value="all">All Types</option>
            <option value="info">ℹ️ Information</option>
            <option value="success">✅ Success</option>
            <option value="warning">⚠️ Warning</option>
            <option value="error">❌ Error</option>
            <option value="announcement">📢 Announcement</option>
            <option value="system">⚙️ System</option>
            <option value="event">📅 Event</option>
            <option value="milestone">🏆 Milestone</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Status:</label>
          <select 
            value={filters.status} 
            onChange={(e) => setFilters({...filters, status: e.target.value})}
          >
            <option value="all">All Status</option>
            <option value="draft">Draft</option>
            <option value="scheduled">Scheduled</option>
            <option value="sent">Sent</option>
            <option value="archived">Archived</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Priority:</label>
          <select 
            value={filters.priority} 
            onChange={(e) => setFilters({...filters, priority: e.target.value})}
          >
            <option value="all">All Priorities</option>
            <option value="urgent">Urgent</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
      </div>

      <div className="notification-stats">
        <div className="stat-card">
          <div className="stat-number">{notifications.length}</div>
          <div className="stat-label">Total Notifications</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{notifications.filter(n => n.status === 'sent').length}</div>
          <div className="stat-label">Sent</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{notifications.filter(n => n.status === 'draft').length}</div>
          <div className="stat-label">Drafts</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{notifications.filter(n => n.priority === 'urgent' || n.priority === 'high').length}</div>
          <div className="stat-label">High Priority</div>
        </div>
      </div>

      {loading ? (
        <div className="loading">Loading notifications...</div>
      ) : (
        <div className="notification-table-container">
          <table className="notification-table">
            <thead>
              <tr>
                <th>Notification</th>
                <th>Type</th>
                <th>Status</th>
                <th>Priority</th>
                <th>Audience</th>
                <th>Created</th>
                <th>Recipients</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredNotifications.map(notification => (
                <tr key={notification.id}>
                  <td className="notification-info">
                    <div className="notification-title">{notification.title}</div>
                    <div className="notification-message">{notification.message.substring(0, 80)}...</div>
                    <div className="notification-meta">
                      {notification.tags && notification.tags.length > 0 && (
                        <div className="tags">
                          {notification.tags.slice(0, 2).map((tag, index) => (
                            <span key={index} className="tag">{tag}</span>
                          ))}
                          {notification.tags.length > 2 && <span className="tag">+{notification.tags.length - 2}</span>}
                        </div>
                      )}
                    </div>
                  </td>
                  <td>
                    <div className="type-badge">
                      {getTypeIcon(notification.type)} {notification.type}
                    </div>
                  </td>
                  <td>
                    <span 
                      className="status-badge"
                      style={{ backgroundColor: getStatusColor(notification.status) }}
                    >
                      {notification.status}
                    </span>
                  </td>
                  <td>
                    <span 
                      className="priority-badge"
                      style={{ backgroundColor: getPriorityColor(notification.priority) }}
                    >
                      {notification.priority}
                    </span>
                  </td>
                  <td>
                    <div className="audience-badge">
                      {getAudienceIcon(notification.target_audience)} {notification.target_audience.replace('_', ' ')}
                    </div>
                  </td>
                  <td>{formatDate(notification.created_at)}</td>
                  <td>
                    <div className="recipients-info">
                      <div>{notification.recipients_count || 0}</div>
                      {notification.status === 'sent' && (
                        <div className="engagement-stats">
                          <small>Opens: {notification.read_count || 0}</small>
                          <small>Clicks: {notification.click_count || 0}</small>
                        </div>
                      )}
                    </div>
                  </td>
                  <td className="actions-cell">
                    <div className="action-buttons">
                      <button 
                        onClick={() => handleEdit(notification)} 
                        className="btn-edit"
                        title="Edit Notification"
                      >
                        ✏️
                      </button>
                      {(notification.status === 'draft' || notification.status === 'scheduled') && (
                        <button 
                          onClick={() => setSendDialog({ isOpen: true, notification })} 
                          className="btn-send"
                          title="Send Notification"
                        >
                          📤
                        </button>
                      )}
                      <button 
                        onClick={() => setDeleteDialog({ isOpen: true, notification })} 
                        className="btn-delete"
                        title="Delete Notification"
                      >
                        🗑️
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {filteredNotifications.length === 0 && (
            <div className="no-notifications">
              <div className="no-notifications-icon">🔔</div>
              <h3>No notifications found</h3>
              <p>
                {filters.type !== 'all' || filters.status !== 'all' || filters.priority !== 'all'
                  ? 'Try adjusting your filters or create a new notification.'
                  : 'Create your first notification to get started.'
                }
              </p>
            </div>
          )}
        </div>
      )}

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Delete Notification"
        message={`Are you sure you want to delete "${deleteDialog.notification?.title}"? This action cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialog({ isOpen: false, notification: null })}
        confirmText="Delete"
        danger
      />

      <ConfirmDialog
        isOpen={sendDialog.isOpen}
        title="Send Notification"
        message={`Are you sure you want to send "${sendDialog.notification?.title}" to ${sendDialog.notification?.target_audience?.replace('_', ' ')}?`}
        onConfirm={handleSend}
        onCancel={() => setSendDialog({ isOpen: false, notification: null })}
        confirmText="Send Now"
      />
    </div>
  );
};

export default NotificationManagementPage;