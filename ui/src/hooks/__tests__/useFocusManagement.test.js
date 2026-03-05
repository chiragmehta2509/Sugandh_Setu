import { renderHook, act } from '@testing-library/react';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useFocusTrap, useFocusRestore, useAriaLiveAnnouncement } from '../useFocusManagement';

describe('useFocusManagement', () => {
  beforeEach(() => {
    document.body.innerHTML = '';
  });

  describe('useFocusTrap', () => {
    it('returns a ref object', () => {
      const { result } = renderHook(() => useFocusTrap(false));
      expect(result.current).toHaveProperty('current');
    });

    it('focuses first element when activated', () => {
      const container = document.createElement('div');
      const button1 = document.createElement('button');
      const button2 = document.createElement('button');
      
      container.appendChild(button1);
      container.appendChild(button2);
      document.body.appendChild(container);

      const { result, rerender } = renderHook(
        ({ isActive }) => useFocusTrap(isActive),
        { initialProps: { isActive: false } }
      );

      result.current.current = container;

      // Activate trap
      rerender({ isActive: true });

      expect(document.activeElement).toBe(button1);
    });
  });

  describe('useFocusRestore', () => {
    it('returns a function', () => {
      const { result } = renderHook(() => useFocusRestore());
      expect(typeof result.current).toBe('function');
    });

    it('restores focus on unmount', () => {
      const button = document.createElement('button');
      document.body.appendChild(button);
      button.focus();

      const { result, unmount } = renderHook(() => useFocusRestore());
      
      act(() => {
        result.current(); // Save focus
      });

      // Change focus
      const otherButton = document.createElement('button');
      document.body.appendChild(otherButton);
      otherButton.focus();

      expect(document.activeElement).toBe(otherButton);

      // Unmount should restore focus
      unmount();

      expect(document.activeElement).toBe(button);
    });
  });

  describe('useAriaLiveAnnouncement', () => {
    it('returns an announce function', () => {
      const { result } = renderHook(() => useAriaLiveAnnouncement());
      expect(typeof result.current).toBe('function');
    });

    it('creates a live region', () => {
      renderHook(() => useAriaLiveAnnouncement());
      
      const liveRegion = document.querySelector('[role="status"]');
      expect(liveRegion).toBeInTheDocument();
      expect(liveRegion).toHaveAttribute('aria-live', 'polite');
      expect(liveRegion).toHaveAttribute('aria-atomic', 'true');
    });

    it('announces messages', () => {
      const { result } = renderHook(() => useAriaLiveAnnouncement());
      
      act(() => {
        result.current('Test announcement');
      });

      const liveRegion = document.querySelector('[role="status"]');
      expect(liveRegion.textContent).toBe('Test announcement');
    });

    it('supports assertive priority', () => {
      const { result } = renderHook(() => useAriaLiveAnnouncement());
      
      act(() => {
        result.current('Urgent message', 'assertive');
      });

      const liveRegion = document.querySelector('[role="status"]');
      expect(liveRegion).toHaveAttribute('aria-live', 'assertive');
    });

    it('clears announcement after timeout', async () => {
      vi.useFakeTimers();
      
      const { result } = renderHook(() => useAriaLiveAnnouncement());
      
      act(() => {
        result.current('Test message');
      });

      const liveRegion = document.querySelector('[role="status"]');
      expect(liveRegion.textContent).toBe('Test message');

      act(() => {
        vi.advanceTimersByTime(1000);
      });

      expect(liveRegion.textContent).toBe('');
      
      vi.useRealTimers();
    });
  });
});
