import apiClient from './api';

export const validationService = {
  async validateImage(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/validate/image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  async validateGPS(latitude, longitude, accuracyMeters, timestamp) {
    const response = await apiClient.post('/validate/gps', {
      latitude,
      longitude,
      accuracy_meters: accuracyMeters,
      timestamp,
    });
    return response.data;
  },
};
