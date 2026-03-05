import { useState } from 'react';
import { useAuthStore } from '../stores/authStore';
import { authService } from '../services/authService';

export const useAuth = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const { setAuth, clearAuth } = useAuthStore();

  const login = async (username, password, rememberMe = false) => {
    setLoading(true);
    setError(null);
    try {
      const data = await authService.login(username, password, rememberMe);
      if (data.success) {
        setAuth(
          { user_id: data.user_id, username },
          data.session_token,
          data.roles,
          rememberMe
        );
        return { success: true };
      } else {
        setError(data.message || 'Login failed');
        return { success: false, error: data.message };
      }
    } catch (err) {
      console.error('Login error details:', err);
      let errorMessage = 'An error occurred during authentication';
      
      // Parse error response
      if (err.response?.data) {
        const errorData = err.response.data;
        console.error('Error response data:', errorData);
        errorMessage = errorData.message || errorData.error_code || 'Login failed';
        
        // Handle specific error codes
        if (errorData.error_code === 'AUTH-001' || errorData.error_code === 'INVALID_CREDENTIALS') {
          errorMessage = 'Invalid username or password';
        } else if (errorData.error_code === 'AUTH-002' || errorData.error_code === 'ACCOUNT_LOCKED') {
          errorMessage = `Account locked until ${errorData.locked_until || 'further notice'}`;
        }
      } else if (err.code === 'ERR_NETWORK' || err.message.includes('Network')) {
        errorMessage = 'Network error. Please check your connection and try again.';
        console.error('Network error - is the backend running on port 5000?');
      } else if (err.message) {
        errorMessage = err.message;
      }
      
      setError(errorMessage);
      return { success: false, error: errorMessage };
    } finally {
      setLoading(false);
    }
  };

  const logout = async () => {
    setLoading(true);
    try {
      await authService.logout();
    } catch (err) {
      console.error('Logout error:', err);
    } finally {
      clearAuth();
      setLoading(false);
    }
  };

  const validateSession = async () => {
    try {
      const data = await authService.validateSession();
      return data.valid;
    } catch (err) {
      clearAuth();
      return false;
    }
  };

  return {
    login,
    logout,
    validateSession,
    loading,
    error,
  };
};
