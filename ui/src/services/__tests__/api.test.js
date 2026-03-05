import { describe, it, expect, beforeEach, vi } from 'vitest';
import { getErrorMessage } from '../api';

describe('API Error Handling', () => {
  describe('getErrorMessage', () => {
    it('should return timeout message for ECONNABORTED', () => {
      const error = {
        code: 'ECONNABORTED',
        message: 'timeout',
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Request timed out. Please check your connection and try again.');
    });

    it('should return timeout message for ETIMEDOUT', () => {
      const error = {
        code: 'ETIMEDOUT',
        message: 'timeout',
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Request timed out. Please check your connection and try again.');
    });

    it('should return network error message for Network Error', () => {
      const error = {
        message: 'Network Error',
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Unable to connect to the server. Please check your internet connection.');
    });

    it('should return generic message for unknown errors without response', () => {
      const error = {
        message: 'Unknown error',
      };

      const message = getErrorMessage(error);

      expect(message).toBe('An unexpected error occurred. Please try again.');
    });

    it('should return custom message for 400 Bad Request', () => {
      const error = {
        response: {
          status: 400,
          data: { message: 'Invalid input' },
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Invalid input');
    });

    it('should return default message for 400 without custom message', () => {
      const error = {
        response: {
          status: 400,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Invalid request. Please check your input.');
    });

    it('should return session expired message for 401', () => {
      const error = {
        response: {
          status: 401,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Your session has expired. Please log in again.');
    });

    it('should return permission denied message for 403', () => {
      const error = {
        response: {
          status: 403,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('You do not have permission to perform this action.');
    });

    it('should return not found message for 404', () => {
      const error = {
        response: {
          status: 404,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('The requested resource was not found.');
    });

    it('should return timeout message for 408', () => {
      const error = {
        response: {
          status: 408,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Request timed out. Please try again.');
    });

    it('should return custom message for 423 Locked', () => {
      const error = {
        response: {
          status: 423,
          data: { message: 'Account locked until 10:00 AM' },
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Account locked until 10:00 AM');
    });

    it('should return default message for 423 without custom message', () => {
      const error = {
        response: {
          status: 423,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Your account is temporarily locked.');
    });

    it('should return rate limit message for 429', () => {
      const error = {
        response: {
          status: 429,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Too many requests. Please wait a moment and try again.');
    });

    it('should return server error message for 500', () => {
      const error = {
        response: {
          status: 500,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Server error. Please try again later.');
    });

    it('should return service unavailable message for 503', () => {
      const error = {
        response: {
          status: 503,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('Service temporarily unavailable. Please try again later.');
    });

    it('should return generic message with status code for unknown status', () => {
      const error = {
        response: {
          status: 418,
          data: {},
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('An error occurred (418). Please try again.');
    });

    it('should prefer custom message from response data', () => {
      const error = {
        response: {
          status: 418,
          data: { message: 'I am a teapot' },
        },
      };

      const message = getErrorMessage(error);

      expect(message).toBe('I am a teapot');
    });
  });
});
