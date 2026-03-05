import api from './api';

/**
 * Collection Centers API Service
 * Handles all collection center-related API calls
 */

/**
 * Get all collection centers
 * @param {number} latitude - User's latitude for proximity sorting
 * @param {number} longitude - User's longitude for proximity sorting
 * @returns {Promise<Object>} Collection centers list
 */
export const getCenters = async (latitude = null, longitude = null) => {
  try {
    const params = {};
    if (latitude !== null && longitude !== null) {
      params.latitude = latitude;
      params.longitude = longitude;
    }
    
    const response = await api.get('/collection-centers', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching collection centers:', error);
    throw error;
  }
};

/**
 * Create a new collection center (admin only)
 * @param {Object} centerData - Center data
 * @returns {Promise<Object>} Created center
 */
export const createCenter = async (centerData) => {
  try {
    const response = await api.post('/admin/collection-centers', centerData);
    return response.data;
  } catch (error) {
    console.error('Error creating collection center:', error);
    throw error;
  }
};

/**
 * Update a collection center (admin only)
 * @param {string} centerId - Center ID
 * @param {Object} centerData - Updated center data
 * @returns {Promise<Object>} Updated center
 */
export const updateCenter = async (centerId, centerData) => {
  try {
    const response = await api.put(`/admin/collection-centers/${centerId}`, centerData);
    return response.data;
  } catch (error) {
    console.error('Error updating collection center:', error);
    throw error;
  }
};

/**
 * Delete a collection center (admin only)
 * @param {string} centerId - Center ID
 * @returns {Promise<Object>} Success response
 */
export const deleteCenter = async (centerId) => {
  try {
    const response = await api.delete(`/admin/collection-centers/${centerId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting collection center:', error);
    throw error;
  }
};

/**
 * Bulk import collection centers from CSV (admin only)
 * @param {File} csvFile - CSV file
 * @returns {Promise<Object>} Import results
 */
export const bulkImport = async (csvFile) => {
  try {
    const formData = new FormData();
    formData.append('file', csvFile);
    
    const response = await api.post('/admin/collection-centers/bulk-import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  } catch (error) {
    console.error('Error bulk importing collection centers:', error);
    throw error;
  }
};

export default {
  getCenters,
  createCenter,
  updateCenter,
  deleteCenter,
  bulkImport
};
