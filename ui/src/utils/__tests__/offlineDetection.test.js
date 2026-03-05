import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import {
  initOfflineDetection,
  checkOnlineStatus,
  subscribeToOnlineStatus,
  pingServer,
} from '../offlineDetection';

describe('offlineDetection', () => {
  let originalNavigator;

  beforeEach(() => {
    // Mock navigator.onLine
    originalNavigator = global.navigator;
    Object.defineProperty(global, 'navigator', {
      value: { onLine: true },
      writable: true,
      configurable: true,
    });
  });

  afterEach(() => {
    global.navigator = originalNavigator;
    vi.restoreAllMocks();
  });

  describe('initOfflineDetection', () => {
    it('should set up event listeners', () => {
      const addEventListenerSpy = vi.spyOn(window, 'addEventListener');
      
      const cleanup = initOfflineDetection();

      expect(addEventListenerSpy).toHaveBeenCalledWith('online', expect.any(Function));
      expect(addEventListenerSpy).toHaveBeenCalledWith('offline', expect.any(Function));

      cleanup();
    });

    it('should return cleanup function', () => {
      const removeEventListenerSpy = vi.spyOn(window, 'removeEventListener');
      
      const cleanup = initOfflineDetection();
      cleanup();

      expect(removeEventListenerSpy).toHaveBeenCalledWith('online', expect.any(Function));
      expect(removeEventListenerSpy).toHaveBeenCalledWith('offline', expect.any(Function));
    });
  });

  describe('checkOnlineStatus', () => {
    it('should return true when online', () => {
      Object.defineProperty(global.navigator, 'onLine', {
        value: true,
        writable: true,
      });

      expect(checkOnlineStatus()).toBe(true);
    });

    it('should return false when offline', () => {
      Object.defineProperty(global.navigator, 'onLine', {
        value: false,
        writable: true,
      });

      // Need to reinitialize to pick up the new value
      const cleanup = initOfflineDetection();
      
      // Simulate offline event
      window.dispatchEvent(new Event('offline'));

      expect(checkOnlineStatus()).toBe(false);

      cleanup();
    });
  });

  describe('subscribeToOnlineStatus', () => {
    it('should call callback when status changes to offline', () => {
      const callback = vi.fn();
      const cleanup = initOfflineDetection();
      
      subscribeToOnlineStatus(callback);

      window.dispatchEvent(new Event('offline'));

      expect(callback).toHaveBeenCalledWith(false);

      cleanup();
    });

    it('should call callback when status changes to online', () => {
      const callback = vi.fn();
      const cleanup = initOfflineDetection();
      
      subscribeToOnlineStatus(callback);

      window.dispatchEvent(new Event('online'));

      expect(callback).toHaveBeenCalledWith(true);

      cleanup();
    });

    it('should return unsubscribe function', () => {
      const callback = vi.fn();
      const cleanup = initOfflineDetection();
      
      const unsubscribe = subscribeToOnlineStatus(callback);
      unsubscribe();

      window.dispatchEvent(new Event('offline'));

      expect(callback).not.toHaveBeenCalled();

      cleanup();
    });

    it('should support multiple subscribers', () => {
      const callback1 = vi.fn();
      const callback2 = vi.fn();
      const cleanup = initOfflineDetection();
      
      subscribeToOnlineStatus(callback1);
      subscribeToOnlineStatus(callback2);

      window.dispatchEvent(new Event('offline'));

      expect(callback1).toHaveBeenCalledWith(false);
      expect(callback2).toHaveBeenCalledWith(false);

      cleanup();
    });
  });

  describe('pingServer', () => {
    it('should return true when server is reachable', async () => {
      global.fetch = vi.fn(() =>
        Promise.resolve({
          ok: true,
        })
      );

      const result = await pingServer();

      expect(result).toBe(true);
      expect(global.fetch).toHaveBeenCalledWith(
        '/health',
        expect.objectContaining({
          method: 'HEAD',
          cache: 'no-cache',
        })
      );
    });

    it('should return false when server is unreachable', async () => {
      global.fetch = vi.fn(() =>
        Promise.resolve({
          ok: false,
        })
      );

      const result = await pingServer();

      expect(result).toBe(false);
    });

    it('should return false on network error', async () => {
      global.fetch = vi.fn(() => Promise.reject(new Error('Network error')));

      const result = await pingServer();

      expect(result).toBe(false);
    });

    it('should timeout after specified duration', async () => {
      vi.useFakeTimers();

      global.fetch = vi.fn(
        () =>
          new Promise((resolve) => {
            setTimeout(() => resolve({ ok: true }), 10000);
          })
      );

      const promise = pingServer('/health', 1000);

      vi.advanceTimersByTime(1000);

      const result = await promise;

      expect(result).toBe(false);

      vi.useRealTimers();
    });

    it('should use custom URL', async () => {
      global.fetch = vi.fn(() =>
        Promise.resolve({
          ok: true,
        })
      );

      await pingServer('/custom/endpoint');

      expect(global.fetch).toHaveBeenCalledWith(
        '/custom/endpoint',
        expect.any(Object)
      );
    });
  });
});
