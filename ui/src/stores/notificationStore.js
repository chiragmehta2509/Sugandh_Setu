import { create } from 'zustand';

/**
 * Notification Store
 * Manages global notifications/toasts for success, error, warning, and info messages
 */
export const useNotificationStore = create((set, get) => ({
  notifications: [],
  
  /**
   * Add a notification to the queue
   * @param {Object} notification - Notification object
   * @param {string} notification.type - Type: 'success', 'error', 'warning', 'info'
   * @param {string} notification.message - Message to display
   * @param {number} [notification.duration=5000] - Duration in ms (0 for persistent)
   * @param {string} [notification.title] - Optional title
   */
  addNotification: (notification) => {
    const id = Date.now() + Math.random();
    const newNotification = {
      id,
      type: notification.type || 'info',
      message: notification.message,
      title: notification.title,
      duration: notification.duration !== undefined ? notification.duration : 5000,
      timestamp: Date.now(),
    };
    
    set((state) => ({
      notifications: [...state.notifications, newNotification],
    }));
    
    // Auto-remove after duration (if not persistent)
    if (newNotification.duration > 0) {
      setTimeout(() => {
        get().removeNotification(id);
      }, newNotification.duration);
    }
    
    return id;
  },
  
  /**
   * Remove a notification by ID
   */
  removeNotification: (id) => {
    set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id),
    }));
  },
  
  /**
   * Clear all notifications
   */
  clearAll: () => {
    set({ notifications: [] });
  },
  
  // Convenience methods
  success: (message, title, duration) => {
    return get().addNotification({ type: 'success', message, title, duration });
  },
  
  error: (message, title, duration) => {
    return get().addNotification({ type: 'error', message, title, duration });
  },
  
  warning: (message, title, duration) => {
    return get().addNotification({ type: 'warning', message, title, duration });
  },
  
  info: (message, title, duration) => {
    return get().addNotification({ type: 'info', message, title, duration });
  },
}));
