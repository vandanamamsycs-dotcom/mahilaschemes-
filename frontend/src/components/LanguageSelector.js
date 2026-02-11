import React from 'react';
import { Globe } from 'lucide-react';
import { useLanguage } from '../contexts/LanguageContext';

export const LanguageSelector = () => {
  const { language, setLanguage, t } = useLanguage();

  const languages = [
    { code: 'en', name: 'English', native: 'English' },
    { code: 'hi', name: 'Hindi', native: 'हिंदी' },
    { code: 'mr', name: 'Marathi', native: 'मराठी' },
    { code: 'ta', name: 'Tamil', native: 'தமிழ்' },
    { code: 'te', name: 'Telugu', native: 'తెలుగు' },
    { code: 'bn', name: 'Bengali', native: 'বাংলা' },
    { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી' },
  ];

  return (
    <div className="relative" data-testid="language-selector">
      <button
        className="flex items-center gap-2 px-4 py-2 bg-white border-2 border-primary text-primary rounded-xl hover:bg-primary/5 transition-colors"
        onClick={() => document.getElementById('language-menu').classList.toggle('hidden')}
      >
        <Globe size={20} />
        <span className="font-medium">
          {languages.find(l => l.code === language)?.native || 'English'}
        </span>
      </button>

      <div
        id="language-menu"
        className="hidden absolute top-full right-0 mt-2 bg-white rounded-xl shadow-xl border border-slate-200 py-2 min-w-[200px] z-50"
      >
        {languages.map(lang => (
          <button
            key={lang.code}
            data-testid={`language-option-${lang.code}`}
            onClick={() => {
              setLanguage(lang.code);
              document.getElementById('language-menu').classList.add('hidden');
            }}
            className={`
              w-full px-4 py-3 text-left hover:bg-slate-50 transition-colors
              ${language === lang.code ? 'bg-primary/10 font-semibold' : ''}
            `}
          >
            <div className="flex flex-col">
              <span className="text-sm text-slate-900">{lang.native}</span>
              <span className="text-xs text-slate-500">{lang.name}</span>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};