import { useState, useEffect } from 'react';

/**
 * High Contrast Mode Hook
 * Manages high contrast mode preference and applies appropriate styles
 */
const useHighContrast = () => {
  const [isHighContrast, setIsHighContrast] = useState(() => {
    // Check localStorage for saved preference
    const saved = localStorage.getItem('highContrastMode');
    if (saved !== null) {
      return saved === 'true';
    }
    
    // Check system preference
    return window.matchMedia('(prefers-contrast: high)').matches;
  });

  useEffect(() => {
    // Apply high contrast class to body
    if (isHighContrast) {
      document.body.classList.add('high-contrast');
    } else {
      document.body.classList.remove('high-contrast');
    }

    // Save preference
    localStorage.setItem('highContrastMode', isHighContrast.toString());
  }, [isHighContrast]);

  useEffect(() => {
    // Listen for system preference changes
    const mediaQuery = window.matchMedia('(prefers-contrast: high)');
    
    const handleChange = (e) => {
      // Only update if user hasn't set a manual preference
      const saved = localStorage.getItem('highContrastMode');
      if (saved === null) {
        setIsHighContrast(e.matches);
      }
    };

    mediaQuery.addEventListener('change', handleChange);
    
    return () => {
      mediaQuery.removeEventListener('change', handleChange);
    };
  }, []);

  const toggleHighContrast = () => {
    setIsHighContrast(prev => !prev);
  };

  return { isHighContrast, toggleHighContrast };
};

export default useHighContrast;
