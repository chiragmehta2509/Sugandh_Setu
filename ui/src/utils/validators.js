export const validators = {
  validateEmail: (email) => {
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return emailRegex.test(email);
  },

  validateUsername: (username) => {
    return username.length > 0 && username.length <= 100;
  },

  validatePassword: (password) => {
    return password.length >= 8;
  },

  validateImageFile: (file) => {
    const allowedFormats = ['image/jpeg', 'image/png', 'image/webp'];
    const minSize = 10 * 1024; // 10KB
    const maxSize = 10 * 1024 * 1024; // 10MB

    if (!allowedFormats.includes(file.type)) {
      return { valid: false, error: 'Invalid file format. Only JPEG, PNG, and WebP are allowed.' };
    }

    if (file.size < minSize) {
      return { valid: false, error: 'File size is too small. Minimum 10KB required.' };
    }

    if (file.size > maxSize) {
      return { valid: false, error: 'File size is too large. Maximum 10MB allowed.' };
    }

    return { valid: true };
  },

  validateGPSCoordinates: (latitude, longitude) => {
    const lat = parseFloat(latitude);
    const lon = parseFloat(longitude);

    if (isNaN(lat) || lat < -90 || lat > 90) {
      return { valid: false, error: 'Invalid latitude. Must be between -90 and 90.' };
    }

    if (isNaN(lon) || lon < -180 || lon > 180) {
      return { valid: false, error: 'Invalid longitude. Must be between -180 and 180.' };
    }

    // Check if coordinates are within India boundaries
    const indiaLat = lat >= 8.0 && lat <= 37.0;
    const indiaLon = lon >= 68.0 && lon <= 97.0;

    if (!indiaLat || !indiaLon) {
      return { valid: false, error: 'Coordinates must be within Indian boundaries.' };
    }

    return { valid: true };
  },

  validateRating: (rating) => {
    const r = parseInt(rating);
    return !isNaN(r) && r >= 1 && r <= 5;
  },

  validateFeedbackText: (text) => {
    return text.length >= 10 && text.length <= 1000;
  },
};
