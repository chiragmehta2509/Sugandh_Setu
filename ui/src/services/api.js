import axios from 'axios';
import { useAuthStore } from '../stores/authStore';
import { useNotificationStore } from '../stores/notificationStore';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
const API_TIMEOUT = import.meta.env.VITE_API_TIMEOUT || 30000;
const MAX_RETRIES = 3;
const RETRY_DELAY = 1000; // 1 second

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Retry logic with exponential backoff
 * @param {Function} fn - Function to retry
 * @param {number} retries - Number of retries remaining
 * @param {number} delay - Delay before retry in ms
 * @returns {Promise} Result of function call
 */
async function retryWithBackoff(fn, retries = MAX_RETRIES, delay = RETRY_DELAY) {
  try {
    return await fn();
  } catch (error) {
    if (retries === 0 || !shouldRetry(error)) {
      throw error;
    }
    
    await new Promise((resolve) => setTimeout(resolve, delay));
    return retryWithBackoff(fn, retries - 1, delay * 2);
  }
}

/**
 * Determine if request should be retried
 * @param {Error} error - Error object
 * @returns {boolean} True if should retry
 */
function shouldRetry(error) {
  // Don't retry on client errors (4xx) except 408, 429
  if (error.response) {
    const status = error.response.status;
    if (status >= 400 && status < 500) {
      return status === 408 || status === 429;
    }
  }
  
  // Retry on network errors, timeouts, and server errors (5xx)
  return (
    error.code === 'ECONNABORTED' ||
    error.code === 'ETIMEDOUT' ||
    error.message === 'Network Error' ||
    !error.response
  );
}

/**
 * Get user-friendly error message
 * @param {Error} error - Error object
 * @returns {string} User-friendly error message
 */
export function getErrorMessage(error) {
  // Network errors
  if (!error.response) {
    if (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT') {
      return 'Request timed out. Please check your connection and try again.';
    }
    if (error.message === 'Network Error') {
      return 'Unable to connect to the server. Please check your internet connection.';
    }
    return 'An unexpected error occurred. Please try again.';
  }

  const { status, data } = error.response;

  // Handle specific status codes
  switch (status) {
    case 400:
      return data?.message || 'Invalid request. Please check your input.';
    case 401:
      return 'Your session has expired. Please log in again.';
    case 403:
      return 'You do not have permission to perform this action.';
    case 404:
      return 'The requested resource was not found.';
    case 408:
      return 'Request timed out. Please try again.';
    case 423:
      return data?.message || 'Your account is temporarily locked.';
    case 429:
      return 'Too many requests. Please wait a moment and try again.';
    case 500:
      return 'Server error. Please try again later.';
    case 503:
      return 'Service temporarily unavailable. Please try again later.';
    default:
      return data?.message || `An error occurred (${status}). Please try again.`;
  }
}

// Request interceptor to add authentication token
apiClient.interceptors.request.use(
  (config) => {
    const { sessionToken } = useAuthStore.getState();
    if (sessionToken) {
      config.headers.Authorization = `Bearer ${sessionToken}`;
    }
    
    // Add retry count to config
    config.retryCount = config.retryCount || 0;
    
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle errors
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;
    
    // Handle 401 - Session expired
    if (error.response?.status === 401) {
      useAuthStore.getState().clearAuth();
      window.location.href = '/login';
      return Promise.reject(error);
    }
    
    // Retry logic for retryable errors
    if (shouldRetry(error) && config.retryCount < MAX_RETRIES) {
      config.retryCount += 1;
      const delay = RETRY_DELAY * Math.pow(2, config.retryCount - 1);
      
      await new Promise((resolve) => setTimeout(resolve, delay));
      return apiClient(config);
    }
    
    // Show error notification for non-silent requests
    if (!config.silent) {
      const errorMessage = getErrorMessage(error);
      useNotificationStore.getState().error(errorMessage, 'Error');
    }
    
    return Promise.reject(error);
  }
);

/**
 * Make API request with retry logic
 * @param {Function} requestFn - Function that returns axios request
 * @param {Object} options - Options
 * @param {boolean} options.silent - Don't show error notifications
 * @param {boolean} options.retry - Enable retry logic (default: true)
 * @returns {Promise} API response
 */
export async function apiRequest(requestFn, options = {}) {
  const { silent = false, retry = true } = options;
  
  try {
    if (retry) {
      return await retryWithBackoff(() => requestFn({ silent }));
    }
    return await requestFn({ silent });
  } catch (error) {
    if (!silent) {
      const errorMessage = getErrorMessage(error);
      useNotificationStore.getState().error(errorMessage, 'Error');
    }
    throw error;
  }
}

export default apiClient;
