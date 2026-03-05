import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useNotificationStore } from '../stores/notificationStore';
import api from '../services/api';
import './NotificationsPage.css';

const NotificationsPage = () => {
  const navigate = useNavigate();
  const { notifications, unreadCount, loading, fetchNotifications, markAsRead } = useNotificationStore();
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [page, setPage] = useState(1);

  useEffect(() => {
    fetchNotifications(api, page, unreadOnly);
  }, [page, unreadOnly]);

  const handleNotificationClick = async (notification) => {
    if (!notification.is_read) {
      await markAsRead(api, notification.id);
    }
    
    // Navigate based on notification type
    if (notification.type === 'milestone_achieved' && notification.metadata?.submission_id) {
      navigate(`/submissions/${notification.metadata.submission_id}`);
    }
  };

  const getNotificationIcon = (type) => {
    switch (type) {
      case 'milestone_achieved':
        return '🏆';
      case 'points_awarded':
        return '⭐';
      case 'submission_processed':
        return '✅';
      default:
        return '📢';
    }
  };

  return (
    <div className="notifications-page">
      <div className="notifications-header">
        <h1>Notifications</h1>
        {unreadCount > 0 && (
          <span className="unread-badge">{unreadCount} unread</span>
        )}
      </div>

      <div className="notifications-filters">
        <label>
          <input
            type="checkbox"
            checked={unreadOnly}
            onChange={(e) => {
              setUnreadOnly(e.target.checked);
              setPage(1);
            }}
          />
          Show unread only
        </label>
      </div>

      {loading && notifications.length === 0 ? (
        <div className="loading">Loading notifications...</div>
      ) : notifications.length > 0 ? (
        <div className="notifications-list">
          {notifications.map((notification) => (
            <div
              key={notification.id}
              className={`notification-item ${!notification.is_read ? 'unread' : ''}`}
              onClick={() => handleNotificationClick(notification)}
            >
              <div className="notification-icon">
                {getNotificationIcon(notification.type)}
              </div>
              <div className="notification-content">
                <div className="notification-message">{notification.message}</div>
                <div className="notification-time">
                  {new Date(notification.created_at).toLocaleString()}
                </div>
              </div>
              {!notification.is_read && <div className="unread-indicator"></div>}
            </div>
          ))}
        </div>
      ) : (
        <div className="no-notifications">No notifications</div>
      )}

      {notifications.length >= 20 && (
        <div className="pagination">
          <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>
            Previous
          </button>
          <span>Page {page}</span>
          <button onClick={() => setPage(p => p + 1)}>
            Next
          </button>
        </div>
      )}
    </div>
  );
};

export default NotificationsPage;
