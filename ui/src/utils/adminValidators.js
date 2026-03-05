// Admin-specific validation utilities

export const validateGPSCoordinates = (latitude, longitude) => {
  const errors = {};
  
  const lat = parseFloat(latitude);
  const lon = parseFloat(longitude);
  
  if (isNaN(lat) || lat < 8 || lat > 37) {
    errors.latitude = 'Latitude must be between 8 and 37 (India bounds)';
  }
  
  if (isNaN(lon) || lon < 68 || lon > 97) {
    errors.longitude = 'Longitude must be between 68 and 97 (India bounds)';
  }
  
  return errors;
};

export const validatePhoneNumber = (phone) => {
  const phoneRegex = /^[6-9]\d{9}$/;
  if (!phoneRegex.test(phone)) {
    return 'Phone number must be 10 digits starting with 6-9';
  }
  return null;
};

export const validateImageFile = (file) => {
  const maxSize = 5 * 1024 * 1024; // 5MB
  const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];
  
  if (!file) {
    return 'No file selected';
  }
  
  if (file.size > maxSize) {
    return 'File size must be less than 5MB';
  }
  
  if (!allowedTypes.includes(file.type)) {
    return 'Only JPEG, PNG, and WebP images are allowed';
  }
  
  return null;
};

export const validateCollectionCenter = (data) => {
  const errors = {};
  
  if (!data.name || data.name.trim().length < 3) {
    errors.name = 'Name must be at least 3 characters';
  }
  
  if (!data.address || data.address.trim().length < 10) {
    errors.address = 'Address must be at least 10 characters';
  }
  
  const gpsErrors = validateGPSCoordinates(data.latitude, data.longitude);
  Object.assign(errors, gpsErrors);
  
  if (data.phone) {
    const phoneError = validatePhoneNumber(data.phone);
    if (phoneError) errors.phone = phoneError;
  }
  
  if (data.operating_hours && data.operating_hours.trim().length < 5) {
    errors.operating_hours = 'Operating hours must be specified';
  }
  
  return errors;
};

export const validateEvent = (data) => {
  const errors = {};
  
  if (!data.title || data.title.trim().length < 5) {
    errors.title = 'Title must be at least 5 characters';
  }
  
  if (!data.description || data.description.trim().length < 20) {
    errors.description = 'Description must be at least 20 characters';
  }
  
  if (!data.event_date) {
    errors.event_date = 'Event date is required';
  }
  
  if (data.location && data.location.trim().length < 3) {
    errors.location = 'Location must be at least 3 characters';
  }
  
  return errors;
};

export const validateCSVFile = (file) => {
  if (!file) {
    return 'No file selected';
  }
  
  if (!file.name.endsWith('.csv')) {
    return 'Only CSV files are allowed';
  }
  
  if (file.size > 1024 * 1024) { // 1MB
    return 'CSV file must be less than 1MB';
  }
  
  return null;
};
export const validateNews = (data) => {
  const errors = {};
  
  if (!data.title || data.title.trim().length < 10) {
    errors.title = 'Title must be at least 10 characters';
  }
  
  if (!data.summary || data.summary.trim().length < 20) {
    errors.summary = 'Summary must be at least 20 characters';
  }
  
  if (!data.content || data.content.trim().length < 50) {
    errors.content = 'Content must be at least 50 characters';
  }
  
  if (!data.category || !['agriculture', 'waste_management'].includes(data.category)) {
    errors.category = 'Please select a valid category';
  }
  
  if (data.image_url && data.image_url.trim()) {
    try {
      new URL(data.image_url);
    } catch {
      errors.image_url = 'Please enter a valid URL';
    }
  }
  
  return errors;
};
export const validateNotification = (data) => {
  const errors = {};
  
  if (!data.title || data.title.trim().length < 5) {
    errors.title = 'Title must be at least 5 characters';
  }
  
  if (!data.message || data.message.trim().length < 10) {
    errors.message = 'Message must be at least 10 characters';
  }
  
  if (!data.type || !['info', 'success', 'warning', 'error', 'announcement', 'system', 'event', 'milestone'].includes(data.type)) {
    errors.type = 'Please select a valid notification type';
  }
  
  if (!data.priority || !['low', 'medium', 'high', 'urgent'].includes(data.priority)) {
    errors.priority = 'Please select a valid priority level';
  }
  
  if (!data.target_audience || !['all_users', 'farmers', 'admins', 'stakeholders', 'active_users'].includes(data.target_audience)) {
    errors.target_audience = 'Please select a valid target audience';
  }
  
  if (data.scheduled_date && new Date(data.scheduled_date) < new Date()) {
    errors.scheduled_date = 'Scheduled date cannot be in the past';
  }
  
  return errors;
};