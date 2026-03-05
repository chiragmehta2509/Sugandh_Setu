import api from './api';

/**
 * Statistics API Service
 * Handles all statistics-related API calls
 */

/**
 * Get user statistics
 * @returns {Promise<Object>} User statistics with timeline data
 */
export const getUserStatistics = async () => {
  try {
    const response = await api.get('/statistics/user');
    return response.data;
  } catch (error) {
    console.error('Error fetching user statistics:', error);
    throw error;
  }
};

/**
 * Get platform-wide statistics (admin only)
 * @returns {Promise<Object>} Platform statistics
 */
export const getPlatformStatistics = async () => {
  try {
    const response = await api.get('/admin/statistics');
    return response.data;
  } catch (error) {
    console.error('Error fetching platform statistics:', error);
    throw error;
  }
};

/**
 * Get user engagement metrics (admin only)
 * @param {string} startDate - Start date filter (YYYY-MM-DD)
 * @param {string} endDate - End date filter (YYYY-MM-DD)
 * @returns {Promise<Object>} Engagement metrics
 */
export const getEngagementMetrics = async (startDate = null, endDate = null) => {
  try {
    const params = {};
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;
    
    const response = await api.get('/admin/engagement', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching engagement metrics:', error);
    throw error;
  }
};

export default {
  getUserStatistics,
  getPlatformStatistics,
  getEngagementMetrics
};
