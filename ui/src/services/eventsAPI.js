import api from './api';

/**
 * Events API Service
 * Handles all event-related API calls
 */

/**
 * Get all events
 * @param {number} month - Month filter (1-12)
 * @param {number} year - Year filter
 * @param {string} type - Event type filter
 * @returns {Promise<Object>} Events list
 */
export const getEvents = async (month = null, year = null, type = null) => {
  try {
    const params = {};
    if (month) params.month = month;
    if (year) params.year = year;
    if (type) params.type = type;
    
    const response = await api.get('/events', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching events:', error);
    throw error;
  }
};

/**
 * Get detailed information for a specific event
 * @param {string} eventId - Event ID
 * @returns {Promise<Object>} Event details
 */
export const getEventDetails = async (eventId) => {
  try {
    const response = await api.get(`/events/${eventId}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching event details:', error);
    throw error;
  }
};

/**
 * Register user for an event
 * @param {string} eventId - Event ID
 * @param {Object} registrationData - Registration data (notes, emergency_contact)
 * @returns {Promise<Object>} Registration response
 */
export const registerForEvent = async (eventId, registrationData = {}) => {
  try {
    const response = await api.post(`/events/${eventId}/register`, registrationData);
    return response.data;
  } catch (error) {
    console.error('Error registering for event:', error);
    throw error;
  }
};

/**
 * Get available event types for filtering
 * @returns {Promise<Object>} Event types list
 */
export const getEventTypes = async () => {
  try {
    const response = await api.get('/events/types');
    return response.data;
  } catch (error) {
    console.error('Error fetching event types:', error);
    throw error;
  }
};

/**
 * Create a new event (admin only)
 * @param {Object} eventData - Event data
 * @returns {Promise<Object>} Created event
 */
export const createEvent = async (eventData) => {
  try {
    const response = await api.post('/admin/events', eventData);
    return response.data;
  } catch (error) {
    console.error('Error creating event:', error);
    throw error;
  }
};

/**
 * Update an event (admin only)
 * @param {string} eventId - Event ID
 * @param {Object} eventData - Updated event data
 * @returns {Promise<Object>} Updated event
 */
export const updateEvent = async (eventId, eventData) => {
  try {
    const response = await api.put(`/admin/events/${eventId}`, eventData);
    return response.data;
  } catch (error) {
    console.error('Error updating event:', error);
    throw error;
  }
};

/**
 * Delete an event (admin only)
 * @param {string} eventId - Event ID
 * @returns {Promise<Object>} Success response
 */
export const deleteEvent = async (eventId) => {
  try {
    const response = await api.delete(`/admin/events/${eventId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting event:', error);
    throw error;
  }
};

export default {
  getEvents,
  getEventDetails,
  registerForEvent,
  getEventTypes,
  createEvent,
  updateEvent,
  deleteEvent
};
