import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import FragranceScoreGauge from '../FragranceScoreGauge';

describe('FragranceScoreGauge', () => {
  it('renders the score correctly', () => {
    render(<FragranceScoreGauge score={8.2} />);
    expect(screen.getByText('8.2')).toBeInTheDocument();
    expect(screen.getByText('/10')).toBeInTheDocument();
  });

  it('renders with custom size', () => {
    const { container } = render(<FragranceScoreGauge score={7.5} size={150} />);
    const gauge = container.querySelector('.fragrance-gauge');
    expect(gauge).toHaveStyle({ width: '150px', height: '150px' });
  });

  it('displays different scores correctly', () => {
    const { rerender } = render(<FragranceScoreGauge score={5.0} />);
    expect(screen.getByText('5.0')).toBeInTheDocument();
    
    rerender(<FragranceScoreGauge score={9.8} />);
    expect(screen.getByText('9.8')).toBeInTheDocument();
  });
});
