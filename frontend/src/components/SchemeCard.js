import React from 'react';
import { CheckCircle, FileText, ArrowRight, Volume2 } from 'lucide-react';
import { useLanguage } from '../contexts/LanguageContext';

export const SchemeCard = ({ scheme, onApply, onListen }) => {
  const { t } = useLanguage();

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-amber-600 bg-amber-100';
    return 'text-slate-600 bg-slate-100';
  };

  return (
    <div
      data-testid={`scheme-card-${scheme.scheme_id}`}
      className="bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition-shadow overflow-hidden"
    >
      {/* Header with Score Badge */}
      <div className="p-6 pb-4">
        <div className="flex items-start justify-between mb-3">
          <h3 className="text-xl font-bold text-primary flex-1">
            {scheme.scheme_name}
          </h3>
          <div className={`px-3 py-1 rounded-full text-sm font-semibold ${getScoreColor(scheme.eligibility_score)}`}>
            {scheme.eligibility_score}%
          </div>
        </div>

        <p className="text-slate-700 text-base leading-relaxed mb-4">
          {scheme.reason}
        </p>

        {/* Benefits */}
        <div className="mb-4">
          <h4 className="text-sm font-semibold text-slate-900 mb-2 flex items-center gap-2">
            <CheckCircle size={16} className="text-green-600" />
            {t('benefits')}
          </h4>
          <ul className="space-y-1">
            {scheme.benefits?.slice(0, 3).map((benefit, idx) => (
              <li key={idx} className="text-sm text-slate-700 flex items-start gap-2">
                <span className="text-green-600 mt-0.5">•</span>
                <span>{benefit}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Documents */}
        <div className="mb-4">
          <h4 className="text-sm font-semibold text-slate-900 mb-2 flex items-center gap-2">
            <FileText size={16} className="text-primary" />
            {t('documents')}
          </h4>
          <div className="flex flex-wrap gap-2">
            {scheme.documents_required?.slice(0, 3).map((doc, idx) => (
              <span key={idx} className="text-xs bg-slate-100 text-slate-700 px-2 py-1 rounded">
                {doc}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="px-6 py-4 bg-slate-50 border-t border-slate-100 flex gap-3">
        <button
          data-testid={`apply-button-${scheme.scheme_id}`}
          onClick={() => onApply(scheme)}
          className="flex-1 bg-secondary hover:bg-secondary/90 text-white px-4 py-3 rounded-xl font-semibold flex items-center justify-center gap-2 transition-colors shadow-sm"
        >
          {t('applyNow')}
          <ArrowRight size={18} />
        </button>
        <button
          data-testid={`listen-button-${scheme.scheme_id}`}
          onClick={() => onListen(scheme)}
          className="bg-white border-2 border-primary text-primary px-4 py-3 rounded-xl hover:bg-primary/5 transition-colors flex items-center gap-2"
          title={t('listenExplanation')}
        >
          <Volume2 size={18} />
        </button>
      </div>
    </div>
  );
};