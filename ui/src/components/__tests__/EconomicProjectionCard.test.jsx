import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import EconomicProjectionCard from '../EconomicProjectionCard';

describe('EconomicProjectionCard', () => {
  const mockProjection = {
    estimatedValueInr: 1250,
    marketDemand: 'high',
    processingCostInr: 300,
    netValueInr: 950,
  };

  it('renders all economic metrics', () => {
    render(<EconomicProjectionCard projection={mockProjection} />);
    
    expect(screen.getByText('Economic Projection')).toBeInTheDocument();
    expect(screen.getByText('Estimated Value')).toBeInTheDocument();
    expect(screen.getByText('Processing Cost')).toBeInTheDocument();
    expect(screen.getByText('Net Value')).toBeInTheDocument();
    expect(screen.getByText('Market Demand')).toBeInTheDocument();
  });

  it('formats currency values correctly', () => {
    render(<EconomicProjectionCard projection={mockProjection} />);
    
    // Check for INR currency formatting
    expect(screen.getByText(/₹1,250/)).toBeInTheDocument();
    expect(screen.getByText(/₹300/)).toBeInTheDocument();
    expect(screen.getByText(/₹950/)).toBeInTheDocument();
  });

  it('displays market demand badge', () => {
    render(<EconomicProjectionCard projection={mockProjection} />);
    
    const demandBadge = screen.getByText('HIGH');
    expect(demandBadge).toBeInTheDocument();
    expect(demandBadge).toHaveClass('demand-high');
  });

  it('handles different demand levels', () => {
    const { rerender } = render(
      <EconomicProjectionCard projection={{ ...mockProjection, marketDemand: 'low' }} />
    );
    expect(screen.getByText('LOW')).toHaveClass('demand-low');
    
    rerender(<EconomicProjectionCard projection={{ ...mockProjection, marketDemand: 'medium' }} />);
    expect(screen.getByText('MEDIUM')).toHaveClass('demand-medium');
  });
});
