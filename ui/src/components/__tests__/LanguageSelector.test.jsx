import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import LanguageSelector from '../LanguageSelector';
import { LanguageProvider } from '../../contexts/LanguageContext';

describe('LanguageSelector', () => {
  const renderWithProvider = (component) => {
    return render(
      <LanguageProvider>
        {component}
      </LanguageProvider>
    );
  };

  it('renders language selector with all supported languages', () => {
    renderWithProvider(<LanguageSelector />);
    
    const select = screen.getByLabelText(/language/i);
    expect(select).toBeInTheDocument();
    
    // Check for some languages
    expect(screen.getByText('English')).toBeInTheDocument();
    expect(screen.getByText('Hindi')).toBeInTheDocument();
    expect(screen.getByText('Tamil')).toBeInTheDocument();
  });

  it('changes language when option is selected', () => {
    renderWithProvider(<LanguageSelector />);
    
    const select = screen.getByLabelText(/language/i);
    fireEvent.change(select, { target: { value: 'hi' } });
    
    expect(select.value).toBe('hi');
  });

  it('defaults to English', () => {
    renderWithProvider(<LanguageSelector />);
    
    const select = screen.getByLabelText(/language/i);
    expect(select.value).toBe('en');
  });
});
