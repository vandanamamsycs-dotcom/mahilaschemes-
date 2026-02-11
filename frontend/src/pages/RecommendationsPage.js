import React, { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, Volume2 } from 'lucide-react';
import { SchemeCard } from '../components/SchemeCard';
import { LanguageSelector } from '../components/LanguageSelector';
import { useLanguage } from '../contexts/LanguageContext';
import { toast } from 'sonner';

export const RecommendationsPage = () => {
  const { t } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const [data, setData] = useState(null);

  useEffect(() => {
    if (location.state?.data) {
      setData(location.state.data);
    } else {
      navigate('/');
    }
  }, [location, navigate]);

  const handleApply = (scheme) => {
    toast.success(`Opening application for ${scheme.scheme_name}`);
    // In production, this would redirect to the actual application portal
  };

  const handleListen = (scheme) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(
        `${scheme.scheme_name}. ${scheme.reason}. Benefits include: ${scheme.benefits?.join(', ')}.`
      );
      utterance.lang = 'en-IN';
      speechSynthesis.speak(utterance);
      toast.info('Playing audio explanation');
    } else {
      toast.error('Text-to-speech not supported');
    }
  };

  if (!data) return null;

  return (
    <div className="min-h-screen bg-[#fcfaf8]">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/')}
                className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
                data-testid="back-button"
              >
                <ArrowLeft size={24} className="text-primary" />
              </button>
              <h1 className="text-2xl font-bold text-primary" style={{ fontFamily: 'Manrope, sans-serif' }}>
                {t('appName')}
              </h1>
            </div>
            <LanguageSelector />
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* User Profile Summary */}
        {data.user_profile && (
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200 mb-8" data-testid="user-profile-summary">
            <h2 className="text-xl font-semibold text-slate-900 mb-4">Your Profile</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <p className="text-slate-500">Name</p>
                <p className="font-semibold text-slate-900">{data.user_profile.name}</p>
              </div>
              <div>
                <p className="text-slate-500">Age</p>
                <p className="font-semibold text-slate-900">{data.user_profile.age} years</p>
              </div>
              <div>
                <p className="text-slate-500">Employment</p>
                <p className="font-semibold text-slate-900">{data.user_profile.employment_status}</p>
              </div>
              <div>
                <p className="text-slate-500">Income</p>
                <p className="font-semibold text-slate-900">{data.user_profile.income_bracket}</p>
              </div>
            </div>
          </div>
        )}

        {/* Explanation */}
        {data.explanation && (
          <div className="bg-gradient-to-br from-primary/5 to-secondary/5 rounded-xl p-8 mb-8" data-testid="explanation-section">
            <div className="flex items-start gap-4">
              <div className="flex-1">
                <h2 className="text-2xl font-bold text-primary mb-4" style={{ fontFamily: 'Manrope, sans-serif' }}>
                  Personalized Recommendations
                </h2>
                <p className="text-lg text-slate-700 leading-relaxed">
                  {data.explanation}
                </p>
              </div>
              <button
                onClick={() => {
                  if ('speechSynthesis' in window) {
                    const utterance = new SpeechSynthesisUtterance(data.explanation);
                    utterance.lang = 'en-IN';
                    speechSynthesis.speak(utterance);
                  }
                }}
                className="p-3 bg-secondary text-white rounded-full hover:bg-secondary/90 transition-colors shadow-lg"
                title="Listen to explanation"
                data-testid="listen-explanation-button"
              >
                <Volume2 size={24} />
              </button>
            </div>
          </div>
        )}

        {/* Recommendations */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-primary mb-6" style={{ fontFamily: 'Manrope, sans-serif' }}>
            {t('recommendations')} ({data.recommendations?.length || 0})
          </h2>
          
          {data.recommendations && data.recommendations.length > 0 ? (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6" data-testid="recommendations-grid">
              {data.recommendations.map((rec, idx) => (
                <SchemeCard
                  key={idx}
                  scheme={rec}
                  onApply={handleApply}
                  onListen={handleListen}
                />
              ))}
            </div>
          ) : (
            <div className="bg-white rounded-xl p-12 text-center shadow-sm border border-slate-200">
              <p className="text-slate-600 text-lg">No recommendations found based on your profile. Try updating your information.</p>
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="flex justify-center gap-4">
          <button
            onClick={() => navigate('/chat')}
            className="bg-primary text-white px-8 py-4 rounded-xl hover:bg-primary/90 transition-colors font-semibold shadow-lg"
            data-testid="ask-questions-button"
          >
            Ask Questions
          </button>
          <button
            onClick={() => navigate('/')}
            className="bg-white border-2 border-primary text-primary px-8 py-4 rounded-xl hover:bg-primary/5 transition-colors font-semibold"
            data-testid="start-over-button"
          >
            Start Over
          </button>
        </div>
      </div>
    </div>
  );
};