import api from './api';

/**
 * Submissions API Service
 * Handles all waste submission-related API calls
 */

/**
 * Create a new waste submission
 * @param {Object} submissionData - Submission data including image, weight, GPS
 * @returns {Promise<Object>} Submission result with classification, points, and recommendations
 */
export const createSubmission = async (submissionData) => {
  try {
    const formData = new FormData();
    
    // Add image file
    if (submissionData.image) {
      formData.append('image', submissionData.image);
    }
    
    // Add other fields
    formData.append('weight', submissionData.weight);
    
    if (submissionData.latitude) {
      formData.append('latitude', submissionData.latitude);
    }
    
    if (submissionData.longitude) {
      formData.append('longitude', submissionData.longitude);
    }
    
    if (submissionData.notes) {
      formData.append('notes', submissionData.notes);
    }
    
    const response = await api.post('/submissions', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    
    return response.data;
  } catch (error) {
    console.error('Error creating submission:', error);
    throw error;
  }
};

/**
 * Get submission details
 * @param {string} submissionId - Submission ID
 * @returns {Promise<Object>} Submission details with classification
 */
export const getSubmission = async (submissionId) => {
  try {
    const response = await api.get(`/submissions/${submissionId}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching submission:', error);
    throw error;
  }
};

export default {
  createSubmission,
  getSubmission
};
