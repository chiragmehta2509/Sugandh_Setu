/**
 * Offline Detection Utility
 * Monitors network connectivity and provides offline/online status
 */

let isOnline = navigator.onLine;
let listeners = [];

/**
 * Initialize offline detection
 * Sets up event listeners for online/offline events
 */
export function initOfflineDetection() {
  const handleOnline = () => {
    isOnline = true;
    notifyListeners(true);
  };

  const handleOffline = () => {
    isOnline = false;
    notifyListeners(false);
  };

  window.addEventListener('online', handleOnline);
  window.addEventListener('offline', handleOffline);

  // Return cleanup function
  return () => {
    window.removeEventListener('online', handleOnline);
    window.removeEventListener('offline', handleOffline);
  };
}

/**
 * Check if currently online
 * @returns {boolean} True if online, false if offline
 */
export function checkOnlineStatus() {
  return isOnline;
}

/**
 * Subscribe to online/offline status changes
 * @param {Function} callback - Callback function that receives online status (boolean)
 * @returns {Function} Unsubscribe function
 */
export function subscribeToOnlineStatus(callback) {
  listeners.push(callback);
  
  // Return unsubscribe function
  return () => {
    listeners = listeners.filter((listener) => listener !== callback);
  };
}

/**
 * Notify all listeners of status change
 * @param {boolean} online - Current online status
 */
function notifyListeners(online) {
  listeners.forEach((listener) => {
    try {
      listener(online);
    } catch (error) {
      console.error('Error in offline detection listener:', error);
    }
  });
}

/**
 * Ping server to verify actual connectivity
 * Sometimes navigator.onLine can be true but server is unreachable
 * @param {string} url - URL to ping (defaults to /health)
 * @param {number} timeout - Timeout in ms (defaults to 5000)
 * @returns {Promise<boolean>} True if server is reachable
 */
export async function pingServer(url = '/health', timeout = 5000) {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);
    
    const response = await fetch(url, {
      method: 'HEAD',
      signal: controller.signal,
      cache: 'no-cache',
    });
    
    clearTimeout(timeoutId);
    return response.ok;
  } catch (error) {
    return false;
  }
}
