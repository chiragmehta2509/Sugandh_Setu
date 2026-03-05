import apiClient from './api';

export const feedbackService = {
  /**
   * Submit feedback for an analysis
   * @param {string} analysisId - The analysis ID
   * @param {number} rating - Rating from 1-5
   * @param {string} text - Feedback text (10-1000 characters)
   * @returns {Promise} Response with feedback submission result
   */
  async submitFeedback(analysisId, rating, text) {
    const response = await apiClient.post('/feedback', {
      analysis_id: analysisId,
      rating,
      text,
    });
    return response.data;
  },

  /**
   * Get user's feedback for a specific analysis
   * @param {string} analysisId - The analysis ID
   * @returns {Promise} Response with feedback data
   */
  async getFeedback(analysisId) {
    const response = await apiClient.get(`/feedback/${analysisId}`);
    return response.data;
  },

  /**
   * Update existing feedback
   * @param {string} feedbackId - The feedback ID
   * @param {number} rating - Updated rating from 1-5
   * @param {string} text - Updated feedback text (10-1000 characters)
   * @returns {Promise} Response with update result
   */
  async updateFeedback(feedbackId, rating, text) {
    const response = await apiClient.put(`/feedback/${feedbackId}`, {
      rating,
      text,
    });
    return response.data;
  },
};
