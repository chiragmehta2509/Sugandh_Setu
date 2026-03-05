import { useState, useCallback } from 'react';
import { useNotificationStore } from '../stores/notificationStore';
import { getErrorMessage } from '../services/api';

/**
 * Custom hook for managing async operations with loading states
 * @param {Function} asyncFn - Async function to execute
 * @param {Object} options - Configuration options
 * @param {boolean} options.showSuccessNotification - Show success toast (default: false)
 * @param {boolean} options.showErrorNotification - Show error toast (default: true)
 * @param {string} options.successMessage - Custom success message
 * @param {Function} options.onSuccess - Callback on success
 * @param {Function} options.onError - Callback on error
 * @returns {Object} { execute, loading, error, data, reset }
 */
export function useAsyncOperation(asyncFn, options = {}) {
  const {
    showSuccessNotification = false,
    showErrorNotification = true,
    successMessage = 'Operation completed successfully',
    onSuccess,
    onError,
  } = options;

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);
  const { success, error: showError } = useNotificationStore();

  const execute = useCallback(
    async (...args) => {
      setLoading(true);
      setError(null);

      try {
        const result = await asyncFn(...args);
        setData(result);

        if (showSuccessNotification) {
          success(successMessage);
        }

        if (onSuccess) {
          onSuccess(result);
        }

        return result;
      } catch (err) {
        setError(err);

        if (showErrorNotification) {
          const errorMessage = getErrorMessage(err);
          showError(errorMessage);
        }

        if (onError) {
          onError(err);
        }

        throw err;
      } finally {
        setLoading(false);
      }
    },
    [asyncFn, showSuccessNotification, showErrorNotification, successMessage, onSuccess, onError, success, showError]
  );

  const reset = useCallback(() => {
    setLoading(false);
    setError(null);
    setData(null);
  }, []);

  return {
    execute,
    loading,
    error,
    data,
    reset,
  };
}
