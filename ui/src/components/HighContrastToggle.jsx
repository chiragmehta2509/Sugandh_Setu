import React from 'react';
import useHighContrast from '../hooks/useHighContrast';
import '../styles/high-contrast-toggle.css';

/**
 * High Contrast Mode Toggle Component
 * Allows users to toggle high contrast mode for better visibility
 */
const HighContrastToggle = () => {
  const { isHighContrast, toggleHighContrast } = useHighContrast();

  return (
    <button
      className="high-contrast-toggle"
      onClick={toggleHighContrast}
      aria-label={isHighContrast ? 'Disable high contrast mode' : 'Enable high contrast mode'}
      aria-pressed={isHighContrast}
      title={isHighContrast ? 'Disable high contrast mode' : 'Enable high contrast mode'}
    >
      <svg
        width="24"
        height="24"
        viewBox="0 0 24 24"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
      >
        <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
        <path
          d="M12 2 C12 2, 12 22, 12 22 Z"
          stroke="currentColor"
          strokeWidth="2"
          fill={isHighContrast ? 'currentColor' : 'none'}
        />
      </svg>
      <span className="sr-only">
        {isHighContrast ? 'High contrast mode enabled' : 'High contrast mode disabled'}
      </span>
    </button>
  );
};

export default HighContrastToggle;
