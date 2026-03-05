import { createContext, useContext, useState, useEffect } from 'react';
import { SUPPORTED_LANGUAGES } from '../utils/constants';

const LanguageContext = createContext();

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(() => {
    // Get from localStorage or default to English
    return localStorage.getItem('preferredLanguage') || 'en';
  });

  useEffect(() => {
    // Save to localStorage when language changes
    localStorage.setItem('preferredLanguage', language);
  }, [language]);

  const changeLanguage = (langCode) => {
    if (SUPPORTED_LANGUAGES.find(lang => lang.code === langCode)) {
      setLanguage(langCode);
    }
  };

  const value = {
    language,
    changeLanguage,
    supportedLanguages: SUPPORTED_LANGUAGES,
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
};
