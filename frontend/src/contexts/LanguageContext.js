import React, { createContext, useContext, useState } from 'react';

const LanguageContext = createContext();

const translations = {
  en: {
    appName: 'NariShakti',
    tagline: 'Empowering Women Through Government Schemes',
    speakYourDetails: 'Speak Your Details',
    or: 'OR',
    fillForm: 'Fill Form',
    viewSchemes: 'View All Schemes',
    chooseLanguage: 'Choose Your Language',
    home: 'Home',
    schemes: 'Schemes',
    chat: 'Chat Assistant',
    about: 'About',
    listening: 'Listening...',
    processing: 'Processing your request...',
    recommendations: 'Your Recommendations',
    eligibilityScore: 'Eligibility Score',
    benefits: 'Benefits',
    documents: 'Required Documents',
    applyNow: 'Apply Now',
    listenExplanation: 'Listen to Explanation',
    nextSteps: 'Next Steps',
  },
  hi: {
    appName: 'नारी शक्ति',
    tagline: 'सरकारी योजनाओं के माध्यम से महिलाओं को सशक्त बनाना',
    speakYourDetails: 'अपना विवरण बोलें',
    or: 'या',
    fillForm: 'फॉर्म भरें',
    viewSchemes: 'सभी योजनाएं देखें',
    chooseLanguage: 'अपनी भाषा चुनें',
    home: 'होम',
    schemes: 'योजनाएं',
    chat: 'चैट सहायक',
    about: 'के बारे में',
    listening: 'सुन रहे हैं...',
    processing: 'आपके अनुरोध की प्रोसेसिंग...',
    recommendations: 'आपकी सिफारिशें',
    eligibilityScore: 'पात्रता स्कोर',
    benefits: 'लाभ',
    documents: 'आवश्यक दस्तावेज',
    applyNow: 'अभी आवेदन करें',
    listenExplanation: 'स्पष्टीकरण सुनें',
    nextSteps: 'अगले कदम',
  },
  mr: {
    appName: 'नारी शक्ती',
    tagline: 'सरकारी योजनांद्वारे महिलांना सशक्त करणे',
    speakYourDetails: 'तुमचे तपशील बोला',
    or: 'किंवा',
    fillForm: 'फॉर्म भरा',
    viewSchemes: 'सर्व योजना पहा',
    chooseLanguage: 'तुमची भाषा निवडा',
    home: 'मुख्यपृष्ठ',
    schemes: 'योजना',
    chat: 'चॅट सहाय्यक',
    about: 'बद्दल',
    listening: 'ऐकत आहे...',
    processing: 'तुमची विनंती प्रक्रिया करत आहे...',
    recommendations: 'तुमच्या शिफारशी',
    eligibilityScore: 'पात्रता गुण',
    benefits: 'फायदे',
    documents: 'आवश्यक कागदपत्रे',
    applyNow: 'आता अर्ज करा',
    listenExplanation: 'स्पष्टीकरण ऐका',
    nextSteps: 'पुढील पायऱ्या',
  },
};

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState('en');

  const t = (key) => translations[language]?.[key] || translations.en[key] || key;

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within LanguageProvider');
  }
  return context;
};