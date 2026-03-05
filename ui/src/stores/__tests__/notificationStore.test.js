import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import { useNotificationStore } from '../notificationStore';

describe('notificationStore', () => {
  beforeEach(() => {
    // Reset store before each test
    useNotificationStore.setState({ notifications: [] });
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('addNotification', () => {
    it('should add a notification to the store', () => {
      const { addNotification, notifications } = useNotificationStore.getState();
      
      addNotification({
        type: 'success',
        message: 'Test message',
      });

      const state = useNotificationStore.getState();
      expect(state.notifications).toHaveLength(1);
      expect(state.notifications[0].type).toBe('success');
      expect(state.notifications[0].message).toBe('Test message');
    });

    it('should generate unique IDs for notifications', () => {
      const { addNotification } = useNotificationStore.getState();
      
      const id1 = addNotification({ type: 'info', message: 'Message 1' });
      const id2 = addNotification({ type: 'info', message: 'Message 2' });

      expect(id1).not.toBe(id2);
    });

    it('should set default duration to 5000ms', () => {
      const { addNotification } = useNotificationStore.getState();
      
      addNotification({ type: 'info', message: 'Test' });

      const state = useNotificationStore.getState();
      expect(state.notifications[0].duration).toBe(5000);
    });

    it('should allow custom duration', () => {
      const { addNotification } = useNotificationStore.getState();
      
      addNotification({ type: 'info', message: 'Test', duration: 3000 });

      const state = useNotificationStore.getState();
      expect(state.notifications[0].duration).toBe(3000);
    });

    it('should auto-remove notification after duration', () => {
      const { addNotification } = useNotificationStore.getState();
      
      addNotification({ type: 'info', message: 'Test', duration: 1000 });

      expect(useNotificationStore.getState().notifications).toHaveLength(1);

      vi.advanceTimersByTime(1000);

      expect(useNotificationStore.getState().notifications).toHaveLength(0);
    });

    it('should not auto-remove persistent notifications (duration 0)', () => {
      const { addNotification } = useNotificationStore.getState();
      
      addNotification({ type: 'warning', message: 'Persistent', duration: 0 });

      expect(useNotificationStore.getState().notifications).toHaveLength(1);

      vi.advanceTimersByTime(10000);

      expect(useNotificationStore.getState().notifications).toHaveLength(1);
    });
  });

  describe('removeNotification', () => {
    it('should remove notification by ID', () => {
      const { addNotification, removeNotification } = useNotificationStore.getState();
      
      const id = addNotification({ type: 'info', message: 'Test', duration: 0 });
      expect(useNotificationStore.getState().notifications).toHaveLength(1);

      removeNotification(id);
      expect(useNotificationStore.getState().notifications).toHaveLength(0);
    });

    it('should not affect other notifications', () => {
      const { addNotification, removeNotification } = useNotificationStore.getState();
      
      const id1 = addNotification({ type: 'info', message: 'Test 1', duration: 0 });
      const id2 = addNotification({ type: 'info', message: 'Test 2', duration: 0 });

      removeNotification(id1);

      const state = useNotificationStore.getState();
      expect(state.notifications).toHaveLength(1);
      expect(state.notifications[0].id).toBe(id2);
    });
  });

  describe('clearAll', () => {
    it('should remove all notifications', () => {
      const { addNotification, clearAll } = useNotificationStore.getState();
      
      addNotification({ type: 'info', message: 'Test 1', duration: 0 });
      addNotification({ type: 'info', message: 'Test 2', duration: 0 });
      addNotification({ type: 'info', message: 'Test 3', duration: 0 });

      expect(useNotificationStore.getState().notifications).toHaveLength(3);

      clearAll();

      expect(useNotificationStore.getState().notifications).toHaveLength(0);
    });
  });

  describe('convenience methods', () => {
    it('should add success notification', () => {
      const { success } = useNotificationStore.getState();
      
      success('Success message');

      const state = useNotificationStore.getState();
      expect(state.notifications[0].type).toBe('success');
      expect(state.notifications[0].message).toBe('Success message');
    });

    it('should add error notification', () => {
      const { error } = useNotificationStore.getState();
      
      error('Error message');

      const state = useNotificationStore.getState();
      expect(state.notifications[0].type).toBe('error');
      expect(state.notifications[0].message).toBe('Error message');
    });

    it('should add warning notification', () => {
      const { warning } = useNotificationStore.getState();
      
      warning('Warning message');

      const state = useNotificationStore.getState();
      expect(state.notifications[0].type).toBe('warning');
      expect(state.notifications[0].message).toBe('Warning message');
    });

    it('should add info notification', () => {
      const { info } = useNotificationStore.getState();
      
      info('Info message');

      const state = useNotificationStore.getState();
      expect(state.notifications[0].type).toBe('info');
      expect(state.notifications[0].message).toBe('Info message');
    });

    it('should support title and custom duration', () => {
      const { success } = useNotificationStore.getState();
      
      success('Message', 'Title', 3000);

      const state = useNotificationStore.getState();
      expect(state.notifications[0].title).toBe('Title');
      expect(state.notifications[0].duration).toBe(3000);
    });
  });
});
