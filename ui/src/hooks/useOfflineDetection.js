import { useState, useEffect } from 'react';
import {
  initOfflineDetection,
  checkOnlineStatus,
  subscribeToOnlineStatus,
} from '../utils/offlineDetection';
import { useNotificationStore } from '../stores/notificationStore';

/**
 * Custom hook for offline detection
 * Monitors network connectivity and shows notifications
 * @param {Object} options - Configuration options
 * @param {boolean} options.showNotifications - Whether to show toast notifications (default: true)
 * @returns {Object} { isOnline, wasOffline }
 */
export function useOfflineDetection(options = {}) {
  const { showNotifications = true } = options;
  const [isOnline, setIsOnline] = useState(checkOnlineStatus());
  const [wasOffline, setWasOffline] = useState(false);
  const { warning, success } = useNotificationStore();

  useEffect(() => {
    // Initialize offline detection
    const cleanupDetection = initOfflineDetection();

    // Subscribe to status changes
    const unsubscribe = subscribeToOnlineStatus((online) => {
      setIsOnline(online);

      if (showNotifications) {
        if (!online) {
          setWasOffline(true);
          warning(
            'You are currently offline. Some features may not be available.',
            'No Internet Connection',
            0 // Persistent notification
          );
        } else if (wasOffline) {
          success(
            'Your internet connection has been restored.',
            'Back Online',
            5000
          );
        }
      }
    });

    // Cleanup
    return () => {
      cleanupDetection();
      unsubscribe();
    };
  }, [showNotifications, wasOffline, warning, success]);

  return { isOnline, wasOffline };
}
