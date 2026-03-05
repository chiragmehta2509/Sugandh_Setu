import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import StarRating from '../StarRating';

describe('StarRating', () => {
  it('renders 5 stars', () => {
    render(<StarRating value={0} onChange={() => {}} />);
    const stars = screen.getAllByRole('radio');
    expect(stars).toHaveLength(5);
  });

  it('displays correct number of filled stars based on value', () => {
    const { rerender } = render(<StarRating value={3} onChange={() => {}} />);
    
    const stars = screen.getAllByRole('radio');
    expect(stars[0]).toHaveClass('star-filled');
    expect(stars[1]).toHaveClass('star-filled');
    expect(stars[2]).toHaveClass('star-filled');
    expect(stars[3]).toHaveClass('star-empty');
    expect(stars[4]).toHaveClass('star-empty');

    rerender(<StarRating value={5} onChange={() => {}} />);
    stars.forEach(star => {
      expect(star).toHaveClass('star-filled');
    });
  });

  it('calls onChange when a star is clicked', () => {
    const handleChange = vi.fn();
    render(<StarRating value={0} onChange={handleChange} />);
    
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[3]); // Click 4th star (index 3, value 4)
    
    expect(handleChange).toHaveBeenCalledWith(4);
  });

  it('does not call onChange when readonly', () => {
    const handleChange = vi.fn();
    render(<StarRating value={3} onChange={handleChange} readonly />);
    
    const stars = screen.getAllByRole('radio');
    fireEvent.click(stars[4]);
    
    expect(handleChange).not.toHaveBeenCalled();
  });

  it('shows hover effect on non-readonly stars', () => {
    render(<StarRating value={2} onChange={() => {}} />);
    
    const stars = screen.getAllByRole('radio');
    fireEvent.mouseEnter(stars[3]); // Hover over 4th star
    
    // After hover, stars up to index 3 should be filled
    expect(stars[0]).toHaveClass('star-filled');
    expect(stars[1]).toHaveClass('star-filled');
    expect(stars[2]).toHaveClass('star-filled');
    expect(stars[3]).toHaveClass('star-filled');
    expect(stars[4]).toHaveClass('star-empty');
  });

  it('resets to original value when mouse leaves', () => {
    render(<StarRating value={2} onChange={() => {}} />);
    
    const container = screen.getByRole('radiogroup');
    const stars = screen.getAllByRole('radio');
    
    // Hover over 4th star
    fireEvent.mouseEnter(stars[3]);
    
    // Leave the rating area
    fireEvent.mouseLeave(container);
    
    // Should show original value (2 stars)
    expect(stars[0]).toHaveClass('star-filled');
    expect(stars[1]).toHaveClass('star-filled');
    expect(stars[2]).toHaveClass('star-empty');
  });

  it('applies correct size class', () => {
    const { rerender } = render(<StarRating value={3} onChange={() => {}} size="small" />);
    let stars = screen.getAllByRole('radio');
    expect(stars[0]).toHaveClass('star-small');

    rerender(<StarRating value={3} onChange={() => {}} size="medium" />);
    stars = screen.getAllByRole('radio');
    expect(stars[0]).toHaveClass('star-medium');

    rerender(<StarRating value={3} onChange={() => {}} size="large" />);
    stars = screen.getAllByRole('radio');
    expect(stars[0]).toHaveClass('star-large');
  });

  it('has correct aria labels', () => {
    render(<StarRating value={3} onChange={() => {}} />);
    
    expect(screen.getByLabelText('1 star')).toBeInTheDocument();
    expect(screen.getByLabelText('2 stars')).toBeInTheDocument();
    expect(screen.getByLabelText('3 stars')).toBeInTheDocument();
    expect(screen.getByLabelText('4 stars')).toBeInTheDocument();
    expect(screen.getByLabelText('5 stars')).toBeInTheDocument();
  });

  it('marks selected star as checked', () => {
    render(<StarRating value={3} onChange={() => {}} />);
    
    const stars = screen.getAllByRole('radio');
    expect(stars[2]).toHaveAttribute('aria-checked', 'true');
    expect(stars[0]).toHaveAttribute('aria-checked', 'false');
    expect(stars[4]).toHaveAttribute('aria-checked', 'false');
  });

  it('disables stars when readonly', () => {
    render(<StarRating value={3} onChange={() => {}} readonly />);
    
    const stars = screen.getAllByRole('radio');
    stars.forEach(star => {
      expect(star).toBeDisabled();
    });
  });
});
