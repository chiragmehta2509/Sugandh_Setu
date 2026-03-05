import api from './api';

/**
 * Gallery API Service
 * Handles all gallery-related API calls
 */

/**
 * Get gallery images
 * @param {number} page - Page number for pagination
 * @returns {Promise<Object>} Gallery images with pagination
 */
export const getImages = async (page = 1) => {
  try {
    const params = { page };
    const response = await api.get('/gallery/images', { params });
    return response.data.images;
  } catch (error) {
    console.error('Error fetching gallery images:', error);
    throw error;
  }
};

/**
 * Get image thumbnail
 * @param {string} imageId - Image ID
 * @returns {Promise<Blob>} Image thumbnail blob
 */
export const getThumbnail = async (imageId) => {
  try {
    const response = await api.get(`/gallery/thumbnails/${imageId}`, {
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    console.error('Error fetching thumbnail:', error);
    throw error;
  }
};

/**
 * Get full-size image
 * @param {string} imageId - Image ID
 * @returns {Promise<Blob>} Full-size image blob
 */
export const getImage = async (imageId) => {
  try {
    const response = await api.get(`/gallery/images/${imageId}`, {
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    console.error('Error fetching image:', error);
    throw error;
  }
};

/**
 * Upload a new gallery image (admin only)
 * @param {File} imageFile - Image file
 * @param {string} title - Image title
 * @param {string} description - Image description
 * @param {string} category - Image category
 * @returns {Promise<Object>} Uploaded image data
 */
export const uploadImage = async (imageFile, title = '', description = '', category = 'other') => {
  try {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('title', title);
    formData.append('description', description);
    formData.append('category', category);
    
    const response = await api.post('/gallery/images', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    });
    return response.data;
  } catch (error) {
    console.error('Error uploading image:', error);
    throw error;
  }
};

/**
 * Delete a gallery image (admin only)
 * @param {string} imageId - Image ID
 * @returns {Promise<Object>} Success response
 */
export const deleteImage = async (imageId) => {
  try {
    const response = await api.delete(`/gallery/images/${imageId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting image:', error);
    throw error;
  }
};

export default {
  getImages,
  getThumbnail,
  getImage,
  uploadImage,
  deleteImage
};
