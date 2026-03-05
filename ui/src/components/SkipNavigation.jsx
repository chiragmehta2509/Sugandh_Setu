import React from 'react';
import '../styles/skip-navigation.css';

/**
 * Skip Navigation Component
 * Provides keyboard users with quick access to main content
 * WCAG 2.4.1 - Bypass Blocks (Level A)
 */
const SkipNavigation = () => {
  return (
    <div className="skip-navigation">
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>
      <a href="#navigation" className="skip-link">
        Skip to navigation
      </a>
    </div>
  );
};

export default SkipNavigation;
