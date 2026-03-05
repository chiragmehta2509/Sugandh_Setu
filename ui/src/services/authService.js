import apiClient from './api';

export const authService = {
  async login(username, password, rememberMe = false) {
    const response = await apiClient.post('/auth/login', {
      username,
      password,
      remember_me: rememberMe,
    });
    return response.data;
  },

  async logout() {
    const response = await apiClient.post('/auth/logout');
    return response.data;
  },

  async validateSession() {
    const response = await apiClient.get('/auth/validate');
    return response.data;
  },

  async refreshSession() {
    const response = await apiClient.post('/auth/refresh');
    return response.data;
  },
};
