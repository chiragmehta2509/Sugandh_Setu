import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import SkipNavigation from '../SkipNavigation';

describe('SkipNavigation', () => {
  it('renders skip navigation links', () => {
    render(<SkipNavigation />);
    
    const skipToMain = screen.getByText('Skip to main content');
    const skipToNav = screen.getByText('Skip to navigation');
    
    expect(skipToMain).toBeInTheDocument();
    expect(skipToNav).toBeInTheDocument();
  });

  it('has correct href attributes', () => {
    render(<SkipNavigation />);
    
    const skipToMain = screen.getByText('Skip to main content');
    const skipToNav = screen.getByText('Skip to navigation');
    
    expect(skipToMain).toHaveAttribute('href', '#main-content');
    expect(skipToNav).toHaveAttribute('href', '#navigation');
  });

  it('has skip-link class for styling', () => {
    render(<SkipNavigation />);
    
    const links = screen.getAllByRole('link');
    
    links.forEach(link => {
      expect(link).toHaveClass('skip-link');
    });
  });
});
