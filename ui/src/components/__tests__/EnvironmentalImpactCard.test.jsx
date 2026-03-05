import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import EnvironmentalImpactCard from '../EnvironmentalImpactCard';

describe('EnvironmentalImpactCard', () => {
  const mockImpact = {
    co2ReductionKg: 2.5,
    wasteDivertedKg: 5.0,
    resourceConservationScore: 7.8,
  };

  it('renders all environmental metrics', () => {
    render(<EnvironmentalImpactCard impact={mockImpact} />);
    
    expect(screen.getByText('Environmental Impact')).toBeInTheDocument();
    expect(screen.getByText('CO₂ Reduction')).toBeInTheDocument();
    expect(screen.getByText('Waste Diverted')).toBeInTheDocument();
    expect(screen.getByText('Conservation Score')).toBeInTheDocument();
  });

  it('displays metric values correctly', () => {
    render(<EnvironmentalImpactCard impact={mockImpact} />);
    
    expect(screen.getByText('2.50 kg')).toBeInTheDocument();
    expect(screen.getByText('5.00 kg')).toBeInTheDocument();
    expect(screen.getByText('7.8/10')).toBeInTheDocument();
  });

  it('applies correct score color class', () => {
    const { rerender } = render(
      <EnvironmentalImpactCard impact={{ ...mockImpact, resourceConservationScore: 9.0 }} />
    );
    expect(screen.getByText('9.0/10')).toHaveClass('score-excellent');
    
    rerender(<EnvironmentalImpactCard impact={{ ...mockImpact, resourceConservationScore: 6.5 }} />);
    expect(screen.getByText('6.5/10')).toHaveClass('score-good');
    
    rerender(<EnvironmentalImpactCard impact={{ ...mockImpact, resourceConservationScore: 4.5 }} />);
    expect(screen.getByText('4.5/10')).toHaveClass('score-fair');
  });

  it('renders impact summary message', () => {
    render(<EnvironmentalImpactCard impact={mockImpact} />);
    
    expect(screen.getByText(/helps divert waste from landfills/i)).toBeInTheDocument();
  });
});
