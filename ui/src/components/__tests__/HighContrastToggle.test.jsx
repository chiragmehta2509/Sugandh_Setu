import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, beforeEach } from 'vitest';
import HighContrastToggle from '../HighContrastToggle';

describe('HighContrastToggle', () => {
  beforeEach(() => {
    localStorage.clear();
    document.body.classList.remove('high-contrast');
  });

  it('renders toggle button', () => {
    render(<HighContrastToggle />);
    
    const button = screen.getByRole('button');
    expect(button).toBeInTheDocument();
  });

  it('has proper ARIA attributes', () => {
    render(<HighContrastToggle />);
    
    const button = screen.getByRole('button');
    expect(button).toHaveAttribute('aria-label');
    expect(button).toHaveAttribute('aria-pressed');
  });

  it('toggles high contrast mode on click', () => {
    render(<HighContrastToggle />);
    
    const button = screen.getByRole('button');
    
    // Initially not in high contrast mode
    expect(document.body.classList.contains('high-contrast')).toBe(false);
    
    // Click to enable
    fireEvent.click(button);
    expect(document.body.classList.contains('high-contrast')).toBe(true);
    
    // Click to disable
    fireEvent.click(button);
    expect(document.body.classList.contains('high-contrast')).toBe(false);
  });

  it('updates aria-pressed attribute', () => {
    render(<HighContrastToggle />);
    
    const button = screen.getByRole('button');
    
    expect(button).toHaveAttribute('aria-pressed', 'false');
    
    fireEvent.click(button);
    expect(button).toHaveAttribute('aria-pressed', 'true');
  });

  it('saves preference to localStorage', () => {
    render(<HighContrastToggle />);
    
    const button = screen.getByRole('button');
    
    fireEvent.click(button);
    expect(localStorage.getItem('highContrastMode')).toBe('true');
    
    fireEvent.click(button);
    expect(localStorage.getItem('highContrastMode')).toBe('false');
  });

  it('loads saved preference from localStorage', () => {
    localStorage.setItem('highContrastMode', 'true');
    
    render(<HighContrastToggle />);
    
    expect(document.body.classList.contains('high-contrast')).toBe(true);
    
    const button = screen.getByRole('button');
    expect(button).toHaveAttribute('aria-pressed', 'true');
  });
});
