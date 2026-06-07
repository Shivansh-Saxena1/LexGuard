import { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  AlertOctagon,
  Copy,
  CheckCheck,
  ChevronDown,
  ChevronUp,
  ShieldAlert,
} from 'lucide-react';
import { RISK_LEVELS, CLAUSE_CATEGORIES } from '../utils/constants';

export default function MissingClauseAlert({ clause }) {
  const [copied, setCopied] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);

  const isJurisdiction =
    clause.category === 'jurisdiction' ||
    clause.clause_type === 'JURISDICTION';
  const isMethod =
    clause.category === 'method' ||
    clause.clause_type === 'METHOD';
  const isCriticalMissing = isJurisdiction || isMethod;

  const categoryInfo = CLAUSE_CATEGORIES[clause.category] || CLAUSE_CATEGORIES.general;
  const suggestedText =
    clause.suggested_text ||
    clause.suggested_clause ||
    clause.suggested_fix ||
    '';

  const handleCopy = async () => {
    if (!suggestedText) return;
    try {
      await navigator.clipboard.writeText(suggestedText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      const textArea = document.createElement('textarea');
      textArea.value = suggestedText;
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className={`overflow-hidden rounded-xl border-2 ${
        isCriticalMissing
          ? 'border-risk-critical/60 bg-risk-critical/5 shadow-[0_0_20px_rgba(220,38,38,0.15)]'
          : 'border-risk-missing/40 bg-risk-missing/5'
      }`}
    >
      {/* Critical Banner */}
      {isCriticalMissing && (
        <div className="flex items-center gap-2 bg-risk-critical/10 px-4 py-2">
          <AlertOctagon className="h-5 w-5 text-risk-critical animate-pulse" />
          <span className="text-sm font-bold text-risk-critical uppercase tracking-wider">
            {isJurisdiction ? '⚠ JURISDICTION CLAUSE MISSING' : '⚠ METHOD CLAUSE MISSING'}
          </span>
        </div>
      )}

      {/* Header */}
      <div className="p-4">
        <div className="flex items-start gap-3">
          <div
            className="mt-0.5 flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-lg"
            style={{
              backgroundColor: isCriticalMissing
                ? 'rgba(220, 38, 38, 0.15)'
                : 'rgba(124, 58, 237, 0.15)',
            }}
          >
            <ShieldAlert
              className="h-5 w-5"
              style={{
                color: isCriticalMissing ? '#dc2626' : '#7c3aed',
              }}
            />
          </div>

          <div className="flex-1 min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <h3
                className="font-bold"
                style={{
                  color: isCriticalMissing ? '#dc2626' : '#7c3aed',
                }}
              >
                {clause.clause_type || clause.category || categoryInfo.label || 'Missing Clause'}
              </h3>
              <span
                className="rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider"
                style={{
                  backgroundColor: isCriticalMissing
                    ? 'rgba(220, 38, 38, 0.15)'
                    : 'rgba(124, 58, 237, 0.15)',
                  color: isCriticalMissing ? '#dc2626' : '#7c3aed',
                }}
              >
                {isCriticalMissing ? 'CRITICAL' : 'MISSING'}
              </span>
            </div>

            <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
              {clause.reason ||
                clause.description ||
                clause.impact ||
                `This contract does not include a ${clause.category || 'important'} clause. This could leave you unprotected under Indian law.`}
            </p>

            {clause.applicable_laws && clause.applicable_laws.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1.5">
                {clause.applicable_laws.map((law, idx) => (
                  <span
                    key={idx}
                    className="rounded bg-brand-navy/10 px-1.5 py-0.5 text-[10px] font-medium text-brand-navy dark:bg-brand-gold/10 dark:text-brand-gold"
                  >
                    {typeof law === 'string' ? law : law.name || law.title || JSON.stringify(law)}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Suggested Clause Text */}
        {suggestedText && (
          <div className="mt-4">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400">
                Suggested Clause Text
              </h4>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleCopy}
                  className="flex items-center gap-1 rounded-md bg-risk-low/10 px-2 py-1 text-xs font-medium text-risk-low transition-colors hover:bg-risk-low/20"
                  aria-label="Copy suggested clause text"
                >
                  {copied ? (
                    <>
                      <CheckCheck className="h-3 w-3" />
                      Copied!
                    </>
                  ) : (
                    <>
                      <Copy className="h-3 w-3" />
                      Copy
                    </>
                  )}
                </button>
                <button
                  onClick={() => setIsExpanded(!isExpanded)}
                  className="flex items-center gap-1 rounded-md px-2 py-1 text-xs font-medium text-gray-500 transition-colors hover:text-gray-700 dark:hover:text-gray-300"
                  aria-label={isExpanded ? 'Collapse details' : 'Expand details'}
                >
                  {isExpanded ? (
                    <>
                      <ChevronUp className="h-3 w-3" />
                      Less
                    </>
                  ) : (
                    <>
                      <ChevronDown className="h-3 w-3" />
                      More
                    </>
                  )}
                </button>
              </div>
            </div>

            <div
              className={`mt-2 rounded-lg border p-3 text-sm leading-relaxed text-gray-700 dark:text-gray-300 ${
                isCriticalMissing
                  ? 'border-risk-critical/20 bg-white dark:bg-gray-900'
                  : 'border-risk-missing/20 bg-white dark:bg-gray-900'
              } ${!isExpanded ? 'line-clamp-3' : ''}`}
            >
              {suggestedText}
            </div>
          </div>
        )}

        {/* Collapsible Details */}
        <AnimatePresence>
          {isExpanded && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="overflow-hidden"
            >
              <div className="mt-3 space-y-2 border-t border-gray-200 pt-3 dark:border-gray-700">
                {clause.impact && (
                  <div>
                    <span className="text-xs font-semibold text-gray-500 dark:text-gray-400">
                      Impact:{' '}
                    </span>
                    <span className="text-sm text-gray-700 dark:text-gray-300">
                      {clause.impact}
                    </span>
                  </div>
                )}
                {clause.recommendation && (
                  <div>
                    <span className="text-xs font-semibold text-gray-500 dark:text-gray-400">
                      Recommendation:{' '}
                    </span>
                    <span className="text-sm text-gray-700 dark:text-gray-300">
                      {clause.recommendation}
                    </span>
                  </div>
                )}
                {(isJurisdiction || isMethod) && (
                  <div className="rounded-lg bg-risk-critical/5 p-3 text-xs text-risk-critical">
                    <strong>Important:</strong> Under Indian law, the absence of a{' '}
                    {isJurisdiction ? 'jurisdiction' : 'method'} clause can lead to significant legal
                    complications. It is strongly recommended to add this clause before signing.
                  </div>
                )}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}
