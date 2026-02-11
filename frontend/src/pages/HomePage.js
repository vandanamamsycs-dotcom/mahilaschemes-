import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mic, FileText, Library, ArrowRight } from 'lucide-react';
import { VoiceInputButton, WaveformAnimation } from '../components/VoiceInput';
import { LanguageSelector } from '../components/LanguageSelector';
import { useLanguage } from '../contexts/LanguageContext';
import axios from 'axios';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const HomePage = () => {
  const { t, language } = useLanguage();
  const navigate = useNavigate();
  const [isListening, setIsListening] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [recognition, setRecognition] = useState(null);

  const startVoiceInput = () => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recognitionInstance = new SpeechRecognition();
      
      recognitionInstance.lang = language === 'hi' ? 'hi-IN' : language === 'mr' ? 'mr-IN' : 'en-IN';
      recognitionInstance.continuous = false;
      recognitionInstance.interimResults = false;

      recognitionInstance.onstart = () => {
        setIsListening(true);
        toast.info(t('listening'));
      };

      recognitionInstance.onresult = async (event) => {
        const text = event.results[0][0].transcript;
        setTranscript(text);
        setIsListening(false);
        await processVoiceInput(text);
      };

      recognitionInstance.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
        toast.error('Voice input failed. Please try again.');
      };

      recognitionInstance.onend = () => {
        setIsListening(false);
      };

      recognitionInstance.start();
      setRecognition(recognitionInstance);
    } else {
      toast.error('Voice input not supported in this browser');
    }
  };

  const stopVoiceInput = () => {
    if (recognition) {
      recognition.stop();
      setIsListening(false);
    }
  };

  const processVoiceInput = async (text) => {
    setIsProcessing(true);
    try {
      toast.info(t('processing'));
      
      const response = await axios.post(`${API}/process_voice`, {
        voice_text: text,
        language: language
      });

      if (response.data.status === 'success') {
        toast.success('Recommendations found!');
        // Navigate to recommendations page with data
        navigate('/recommendations', { state: { data: response.data } });
      }
    } catch (error) {
      console.error('Error processing voice:', error);
      toast.error('Failed to process your request. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#fcfaf8]">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary to-secondary rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">N</span>
              </div>
              <h1 className="text-2xl font-bold text-primary" style={{ fontFamily: 'Manrope, sans-serif' }}>
                {t('appName')}
              </h1>
            </div>
            <LanguageSelector />
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-12 md:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            {/* Left Content */}
            <div data-testid="hero-content">
              <h2 className="text-4xl md:text-5xl font-bold text-primary mb-6 leading-tight" style={{ fontFamily: 'Manrope, sans-serif' }}>
                {t('tagline')}
              </h2>
              <p className="text-lg text-slate-700 leading-relaxed mb-8">
                Discover government schemes tailored for you. Simply speak or fill a form to find benefits you're eligible for.
              </p>

              {/* Voice Input Section */}
              <div className="bg-white rounded-2xl p-8 shadow-lg border border-slate-200 mb-6">
                <div className="flex flex-col items-center">
                  {isListening && (
                    <div className="mb-6">
                      <WaveformAnimation />
                      <p className="text-center text-secondary font-semibold mt-2">{t('listening')}</p>
                    </div>
                  )}
                  
                  {isProcessing && (
                    <div className="mb-6 text-center">
                      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-secondary mx-auto mb-2"></div>
                      <p className="text-secondary font-semibold">{t('processing')}</p>
                    </div>
                  )}

                  {!isProcessing && (
                    <>
                      <VoiceInputButton
                        isListening={isListening}
                        onStart={startVoiceInput}
                        onStop={stopVoiceInput}
                        size="large"
                      />
                      <p className="text-center mt-4 text-slate-700 font-semibold text-lg">
                        {isListening ? t('listening') : t('speakYourDetails')}
                      </p>
                      <p className="text-center text-sm text-slate-500 mt-2">
                        Example: "I am 30 years old, working in Maharashtra..."
                      </p>
                    </>
                  )}

                  {transcript && (
                    <div className="mt-4 p-4 bg-slate-50 rounded-lg w-full">
                      <p className="text-sm text-slate-600">You said:</p>
                      <p className="text-slate-900 font-medium">{transcript}</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Alternative Options */}
              <div className="flex flex-col sm:flex-row gap-4">
                <button
                  data-testid="fill-form-button"
                  onClick={() => navigate('/form')}
                  className="flex-1 bg-white border-2 border-primary text-primary px-6 py-4 rounded-xl hover:bg-primary/5 transition-colors flex items-center justify-center gap-2 font-semibold shadow-sm"
                >
                  <FileText size={20} />
                  {t('fillForm')}
                </button>
                <button
                  data-testid="view-schemes-button"
                  onClick={() => navigate('/schemes')}
                  className="flex-1 bg-white border-2 border-primary text-primary px-6 py-4 rounded-xl hover:bg-primary/5 transition-colors flex items-center justify-center gap-2 font-semibold shadow-sm"
                >
                  <Library size={20} />
                  {t('viewSchemes')}
                </button>
              </div>
            </div>

            {/* Right Image */}
            <div className="hidden md:block">
              <img
                src="https://images.unsplash.com/photo-1725477830947-fc3691eaaf72?crop=entropy&cs=srgb&fm=jpg&q=85&w=800"
                alt="Woman using mobile phone"
                className="rounded-2xl shadow-2xl w-full h-[500px] object-cover"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-12 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h3 className="text-3xl font-bold text-center text-primary mb-12" style={{ fontFamily: 'Manrope, sans-serif' }}>
            How It Works
          </h3>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                <Mic className="text-primary" size={32} />
              </div>
              <h4 className="text-xl font-semibold text-slate-900 mb-2">1. Speak or Fill Form</h4>
              <p className="text-slate-600">Tell us about yourself using voice or fill a simple form</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-secondary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                <ArrowRight className="text-secondary" size={32} />
              </div>
              <h4 className="text-xl font-semibold text-slate-900 mb-2">2. AI Analyzes</h4>
              <p className="text-slate-600">Our AI matches your profile with thousands of schemes</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-accent/10 rounded-full flex items-center justify-center mx-auto mb-4">
                <FileText className="text-accent" size={32} />
              </div>
              <h4 className="text-xl font-semibold text-slate-900 mb-2">3. Get Recommendations</h4>
              <p className="text-slate-600">Receive personalized scheme recommendations instantly</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};