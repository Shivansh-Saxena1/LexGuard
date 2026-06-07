import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown, ChevronUp, AlertTriangle, Flag, Copy, Check } from 'lucide-react';
import RiskBadge from './RiskBadge';

export default function ClauseCard({ clause, onRedlineClick, index = 0 }) {
  const [expanded, setExpanded] = useState(false);

  const risk = clause.risk;
  if (!risk) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.03 }}
      className={`bg-gray-800 rounded-lg border-l-4 ${
        risk.risk_level === 'CRITICAL' ? 'border-l-red-500' :
        risk.risk_level === 'HIGH' ? 'border-l-orange-500' :
        risk.risk_level === 'MEDIUM' ? 'border-l-amber-500' :
        risk.risk_level === 'MISSING' ? 'border-l-purple-500' :
        'border-l-green-500'
      } p-4 hover:bg-gray-750 transition-colors`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <RiskBadge level={risk.risk_level} />
            <span className="text-xs text-gray-400 bg-gray-700 px-2 py-0.5 rounded">
              {clause.clause_type?.replace(/_/g, ' ')}
            </span>
            {risk.one_sided && (
              <span className="text-xs text-orange-400 bg-orange-900/30 px-2 py-0.5 rounded flex items-center gap-1">
                <AlertTriangle className="w-3 h-3" /> One-sided
              </span>
            )}
            {risk.risk_score > 0 && (
              <span className="text-[10px] text-gray-500 bg-gray-700/50 px-1.5 py-0.5 rounded">
                Score: {risk.risk_score}
              </span>
            )}
          </div>

          <p className="text-sm text-gray-300 leading-relaxed mb-2">
            {risk.plain_english}
          </p>

          {risk.flags?.length > 0 && (
            <div className="flex flex-wrap gap-1 mb-2">
              {risk.flags.map((flag, i) => (
                <span key={i} className="text-[10px] text-gray-400 bg-gray-700/50 px-1.5 py-0.5 rounded flex items-center gap-1">
                  <Flag className="w-2.5 h-2.5" />{flag}
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="flex flex-col items-end gap-2 shrink-0">
          {clause.similarity_score > 0 && (
            <span className="text-xs text-gray-500">
              Similarity: {(clause.similarity_score * 100).toFixed(0)}%
            </span>
          )}
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-gray-400 hover:text-blue-400 transition-colors p-1"
          >
            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25, ease: 'easeInOut' }}
            className="overflow-hidden"
          >
            <div className="mt-3 pt-3 border-t border-gray-700">
              <p className="text-xs text-gray-500 mb-2 font-medium uppercase tracking-wide">Original Clause Text</p>
              <pre className="text-xs text-gray-300 whitespace-pre-wrap bg-gray-900 rounded p-3 leading-relaxed font-mono max-h-64 overflow-y-auto">
                {clause.text}
              </pre>
              {clause.redline && (
                <button
                  onClick={() => onRedlineClick?.(clause)}
                  className="mt-2 text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1 transition-colors"
                >
                  View Redline Suggestion →
                </button>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

// Loading skeleton for clause cards
export function ClauseCardSkeleton() {
  return (
    <div className="bg-gray-800 rounded-lg border-l-4 border-l-gray-600 p-4 animate-pulse">
      <div className="flex items-center gap-2 mb-3">
        <div className="skeleton h-5 w-16 rounded-full" />
        <div className="skeleton h-5 w-24 rounded" />
      </div>
      <div className="skeleton h-4 w-full mb-2" />
      <div className="skeleton h-4 w-3/4" />
    </div>
  );
}
