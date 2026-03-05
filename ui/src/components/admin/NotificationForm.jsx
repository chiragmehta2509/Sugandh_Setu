import React, { useState, useEffect } from 'react';
import { validateNotification } from '../../utils/adminValidators';
import './NotificationForm.css';

const NotificationForm = ({ notification, onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    message: '',
    type: 'info',
    priority: 'medium',
    status: 'draft',
    target_audience: 'all_users',
    scheduled_date: '',
    tags: []
  });
  const [errors, setErrors] = useState({});
  const [tagInput, setTagInput] = useState('');

  useEffect(() => {
    if (notification) {
      setFormData({
        ...notification,
        tags: notification.tags || [],
        scheduled_date: notification.scheduled_date ? notification.scheduled_date.split('T')[0] : ''
      });
    }
  }, [notification]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const addTag = () => {
    if (tagInput.trim() && !formData.tags.includes(tagInput.trim())) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const removeTag = (index) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter((_, i) => i !== index)
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const validationErrors = validateNotification(formData);
    
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    // Convert scheduled_date to ISO string if provided
    const submitData = {
      ...formData,
      scheduled_date: formData.scheduled_date ? new Date(formData.scheduled_date + 'T00:00:00').toISOString() : null
    };

    onSubmit(submitData);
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

  return (
    <div className="notification-form-container">
      <form className="notification-form" onSubmit={handleSubmit}>
        <h2>{notification ? 'Edit Notification' : 'Create Notification'}</h2>
        
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="title">Notification Title *</label>
            <input
              type="text"
              id="title"
              name="title"
              value={formData.title}
              onChange={handleChange}
              className={errors.title ? 'error' : ''}
              placeholder="Enter notification title"
            />
            {errors.title && <span className="error-message">{errors.title}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="type">Notification Type *</label>
            <select
              id="type"
              name="type"
              value={formData.type}
              onChange={handleChange}
              className={errors.type ? 'error' : ''}
            >
              <option value="info">{getTypeIcon('info')} Information</option>
              <option value="success">{getTypeIcon('success')} Success</option>
              <option value="warning">{getTypeIcon('warning')} Warning</option>
              <option value="error">{getTypeIcon('error')} Error</option>
              <option value="announcement">{getTypeIcon('announcement')} Announcement</option>
              <option value="system">{getTypeIcon('system')} System</option>
              <option value="event">{getTypeIcon('event')} Event</option>
              <option value="milestone">{getTypeIcon('milestone')} Milestone</option>
            </select>
            {errors.type && <span className="error-message">{errors.type}</span>}
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="message">Message *</label>
          <textarea
            id="message"
            name="message"
            value={formData.message}
            onChange={handleChange}
            rows="4"
            className={errors.message ? 'error' : ''}
            placeholder="Enter the notification message"
          />
          {errors.message && <span className="error-message">{errors.message}</span>}
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="priority">Priority</label>
            <select
              id="priority"
              name="priority"
              value={formData.priority}
              onChange={handleChange}
            >
              <option value="low">🟢 Low</option>
              <option value="medium">🟡 Medium</option>
              <option value="high">🔴 High</option>
              <option value="urgent">🚨 Urgent</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="target_audience">Target Audience</label>
            <select
              id="target_audience"
              name="target_audience"
              value={formData.target_audience}
              onChange={handleChange}
            >
              <option value="all_users">{getAudienceIcon('all_users')} All Users</option>
              <option value="farmers">{getAudienceIcon('farmers')} Farmers</option>
              <option value="admins">{getAudienceIcon('admins')} Administrators</option>
              <option value="stakeholders">{getAudienceIcon('stakeholders')} Stakeholders</option>
              <option value="active_users">{getAudienceIcon('active_users')} Active Users</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="status">Status</label>
            <select
              id="status"
              name="status"
              value={formData.status}
              onChange={handleChange}
            >
              <option value="draft">📝 Draft</option>
              <option value="scheduled">⏰ Scheduled</option>
              <option value="sent">✅ Sent</option>
              <option value="archived">📦 Archived</option>
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="scheduled_date">Scheduled Date (Optional)</label>
          <input
            type="date"
            id="scheduled_date"
            name="scheduled_date"
            value={formData.scheduled_date}
            onChange={handleChange}
            min={new Date().toISOString().split('T')[0]}
          />
          <small className="form-help">Leave empty to send immediately when published</small>
        </div>

        {/* Tags Section */}
        <div className="form-section">
          <h3>Tags</h3>
          <div className="list-input">
            <input
              type="text"
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              placeholder="Add a tag"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
            />
            <button type="button" onClick={addTag} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="tags-container">
            {formData.tags.map((tag, index) => (
              <div key={index} className="tag-item">
                <span>{tag}</span>
                <button type="button" onClick={() => removeTag(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Preview Section */}
        <div className="form-section">
          <h3>Preview</h3>
          <div className="notification-preview">
            <div className="preview-header">
              <span className="preview-type">{getTypeIcon(formData.type)}</span>
              <span className="preview-title">{formData.title || 'Notification Title'}</span>
              <span 
                className="preview-priority"
                style={{ backgroundColor: getPriorityColor(formData.priority) }}
              >
                {formData.priority}
              </span>
            </div>
            <div className="preview-message">
              {formData.message || 'Notification message will appear here...'}
            </div>
            <div className="preview-meta">
              <span>To: {formData.target_audience.replace('_', ' ')}</span>
              {formData.scheduled_date && (
                <span>Scheduled: {new Date(formData.scheduled_date).toLocaleDateString()}</span>
              )}
            </div>
          </div>
        </div>

        <div className="form-actions">
          <button type="button" onClick={onCancel} className="btn-cancel">
            Cancel
          </button>
          <button type="submit" className="btn-submit">
            {notification ? 'Update Notification' : 'Create Notification'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default NotificationForm;