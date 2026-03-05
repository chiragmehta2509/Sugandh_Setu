import api from './api';

/**
 * Points API Service
 * Handles all points-related API calls
 */

/**
 * Get user's current points balance
 * @returns {Promise<Object>} Balance data
 */
export const getBalance = async () => {
  try {
    const response = await api.get('/points/balance');
    return response.data;
  } catch (error) {
    console.error('Error fetching points balance:', error);
    throw error;
  }
};

/**
 * Get user's points transaction history
 * @param {number} page - Page number for pagination
 * @param {string} startDate - Start date filter (YYYY-MM-DD)
 * @param {string} endDate - End date filter (YYYY-MM-DD)
 * @returns {Promise<Object>} Transaction history with pagination
 */
export const getHistory = async (page = 1, startDate = null, endDate = null) => {
  try {
    const params = { page };
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;
    
    const response = await api.get('/points/history', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching points history:', error);
    throw error;
  }
};

/**
 * Get user's milestone progress
 * @returns {Promise<Object>} Milestone progress data
 */
export const getMilestoneProgress = async () => {
  try {
    const response = await api.get('/points/milestone-progress');
    return response.data;
  } catch (error) {
    console.error('Error fetching milestone progress:', error);
    throw error;
  }
};

/**
 * Download certificate for achieved milestone
 * @param {string} certificateId - Certificate ID
 * @returns {Promise<Blob>} Certificate PDF blob
 */
export const downloadCertificate = async (certificateId) => {
  try {
    const response = await api.post(
      `/certificates/download/${certificateId}`,
      {},
      { responseType: 'blob' }
    );
    return response.data;
  } catch (error) {
    console.error('Error downloading certificate:', error);
    throw error;
  }
};

export default {
  getBalance,
  getHistory,
  getMilestoneProgress,
  downloadCertificate
};
