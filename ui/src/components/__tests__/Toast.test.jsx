import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Toast from '../Toast';
import { useNotificationStore } from '../../stores/notificationStore';

describe('Toast Component', () => {
  beforeEach(() => {
    useNotificationStore.setState({ notifications: [] });
  });

  it('should render nothing when no notifications', () => {
    const { container } = render(<Toast />);
    expect(container.querySelector('.toast')).toBeNull();
  });

  it('should render notification when added', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({
      type: 'success',
      message: 'Test notification',
      duration: 0,
    });

    expect(screen.getByText('Test notification')).toBeInTheDocument();
  });

  it('should render multiple notifications', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'success', message: 'Notification 1', duration: 0 });
    addNotification({ type: 'error', message: 'Notification 2', duration: 0 });

    expect(screen.getByText('Notification 1')).toBeInTheDocument();
    expect(screen.getByText('Notification 2')).toBeInTheDocument();
  });

  it('should render title when provided', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({
      type: 'info',
      message: 'Message',
      title: 'Title',
      duration: 0,
    });

    expect(screen.getByText('Title')).toBeInTheDocument();
    expect(screen.getByText('Message')).toBeInTheDocument();
  });

  it('should apply correct CSS class for success type', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'success', message: 'Success', duration: 0 });

    const toast = screen.getByRole('alert');
    expect(toast).toHaveClass('toast-success');
  });

  it('should apply correct CSS class for error type', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'error', message: 'Error', duration: 0 });

    const toast = screen.getByRole('alert');
    expect(toast).toHaveClass('toast-error');
  });

  it('should apply correct CSS class for warning type', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'warning', message: 'Warning', duration: 0 });

    const toast = screen.getByRole('alert');
    expect(toast).toHaveClass('toast-warning');
  });

  it('should apply correct CSS class for info type', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'info', message: 'Info', duration: 0 });

    const toast = screen.getByRole('alert');
    expect(toast).toHaveClass('toast-info');
  });

  it('should remove notification when close button clicked', async () => {
    const user = userEvent.setup();
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'info', message: 'Test', duration: 0 });

    const closeButton = screen.getByLabelText('Close notification');
    await user.click(closeButton);

    await waitFor(() => {
      expect(screen.queryByText('Test')).not.toBeInTheDocument();
    });
  });

  it('should have proper ARIA attributes', () => {
    const { addNotification } = useNotificationStore.getState();
    
    render(<Toast />);
    
    addNotification({ type: 'info', message: 'Test', duration: 0 });

    const toast = screen.getByRole('alert');
    expect(toast).toHaveAttribute('aria-live', 'assertive');
    expect(toast).toHaveAttribute('aria-atomic', 'true');
  });

  it('should render appropriate icon for each type', () => {
    const { addNotification } = useNotificationStore.getState();
    
    const { rerender } = render(<Toast />);

    // Test each type has an icon
    const types = ['success', 'error', 'warning', 'info'];
    
    types.forEach((type) => {
      useNotificationStore.setState({ notifications: [] });
      addNotification({ type, message: `${type} message`, duration: 0 });
      rerender(<Toast />);
      
      const toast = screen.getByRole('alert');
      const icon = toast.querySelector('.toast-icon');
      expect(icon).toBeInTheDocument();
    });
  });
});
