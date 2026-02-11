import React from 'react';
import { Mic, MicOff } from 'lucide-react';
import { useLanguage } from '../contexts/LanguageContext';

export const VoiceInputButton = ({ isListening, onStart, onStop, size = 'large' }) => {
  const { t } = useLanguage();

  const sizeClasses = {
    large: 'w-20 h-20 md:w-24 md:h-24',
    medium: 'w-16 h-16',
    small: 'w-12 h-12'
  };

  return (
    <button
      data-testid="voice-input-button"
      onClick={isListening ? onStop : onStart}
      className={`
        ${sizeClasses[size]}
        rounded-full
        flex items-center justify-center
        transition-all duration-300
        relative
        ${isListening 
          ? 'bg-secondary shadow-2xl shadow-rose-500/40' 
          : 'bg-secondary hover:bg-secondary/90 shadow-xl shadow-rose-900/20'
        }
      `}
      aria-label={isListening ? t('listening') : t('speakYourDetails')}
    >
      {/* Pulse ring effect when listening */}
      {isListening && (
        <>
          <span className="absolute inset-0 rounded-full bg-secondary animate-ping opacity-75"></span>
          <span className="absolute inset-0 rounded-full bg-secondary pulse-ring"></span>
        </>
      )}
      
      {/* Icon */}
      <div className="relative z-10">
        {isListening ? (
          <MicOff className="text-white" size={size === 'large' ? 40 : size === 'medium' ? 32 : 24} />
        ) : (
          <Mic className="text-white" size={size === 'large' ? 40 : size === 'medium' ? 32 : 24} />
        )}
      </div>
    </button>
  );
};

export const WaveformAnimation = () => {
  return (
    <div className="flex items-center justify-center gap-1 h-12">
      {[...Array(5)].map((_, i) => (
        <div
          key={i}
          className="w-1 bg-secondary rounded-full wave"
          style={{
            height: '100%',
            animationDelay: `${i * 0.1}s`
          }}
        ></div>
      ))}
    </div>
  );
};