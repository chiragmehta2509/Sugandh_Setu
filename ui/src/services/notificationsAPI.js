import api from './api';

/**
 * Notifications API Service
 * Handles all notification-related API calls
 */

/**
 * Get user's notifications
 * @param {number} page - Page number for pagination
 * @param {boolean} unreadOnly - Filter for unread notifications only
 * @returns {Promise<Object>} Notifications with pagination and unread count
 */
export const getNotifications = async (page = 1, unreadOnly = false) => {
  try {
    const params = { page };
    if (unreadOnly) params.unread_only = true;
    
    const response = await api.get('/notifications', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching notifications:', error);
    throw error;
  }
};

/**
 * Mark notification as read
 * @param {string} notificationId - Notification ID
 * @returns {Promise<Object>} Success response
 */
export const markAsRead = async (notificationId) => {
  try {
    const response = await api.put(`/notifications/${notificationId}/read`);
    return response.data;
  } catch (error) {
    console.error('Error marking notification as read:', error);
    throw error;
  }
};

export default {
  getNotifications,
  markAsRead
};
