import { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  GitCompare,
  ArrowRight,
  ArrowLeft,
  FileText,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Loader2,
} from 'lucide-react';
import toast from 'react-hot-toast';
import { compareContracts, getAnalysis } from '../utils/api';
import { useQuery } from '@tanstack/react-query';
import ScoreGauge from '../components/ScoreGauge';
import RiskBadge from '../components/RiskBadge';
import MissingClauseAlert from '../components/MissingClauseAlert';
import RedlineDiff from '../components/RedlineDiff';
import { RISK_LEVELS, CONTRACT_TYPES } from '../utils/constants';

const pageVariants = {
  initial: { opacity: 0 },
  animate: { opacity: 1, transition: { duration: 0.4 } },
  exit: { opacity: 0 },
};

export default function ComparePage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [id1, setId1] = useState(searchParams.get('id1') || '');
  const [id2, setId2] = useState(searchParams.get('id2') || '');
  const [comparison, setComparison] = useState(null);
  const [isComparing, setIsComparing] = useState(false);
  const [contract1, setContract1] = useState(null);
  const [contract2, setContract2] = useState(null);

  const handleCompare = async () => {
    if (!id1.trim() || !id2.trim()) {
      toast.error('Please enter both Analysis IDs to compare.');
      return;
    }
    if (id1.trim() === id2.trim()) {
      toast.error('Please enter two different Analysis IDs.');
      return;
    }

    setIsComparing(true);
    try {
      const [compResult, result1, result2] = await Promise.all([
        compareContracts(id1.trim(), id2.trim()),
        getAnalysis(id1.trim()),
        getAnalysis(id2.trim()),
      ]);
      setComparison(compResult);
      setContract1(result1);
      setContract2(result2);
    } catch {
      toast.error('Failed to compare contracts. Check the IDs and try again.');
    } finally {
      setIsComparing(false);
    }
  };

  const renderContractSummary = (contract, label) => {
    if (!contract) return null;
    const riskScore = contract.risk_score ?? 0;
    const typeLabel = CONTRACT_TYPES[contract.contract_type]?.label || contract.contract_type || 'Unknown';

    return (
      <div className="card p-6">
        <h3 className="mb-4 text-lg font-bold text-brand-navy dark:text-white">
          {label}
        </h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500 dark:text-gray-400">Contract Type</span>
            <span className="text-sm font-semibold text-brand-navy dark:text-white">{typeLabel}</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500 dark:text-gray-400">Risk Score</span>
            <div className="flex items-center gap-2">
              <span className="text-lg font-bold" style={{ color: RISK_LEVELS[riskScore >= 80 ? 'CRITICAL' : riskScore >= 60 ? 'HIGH' : riskScore >= 40 ? 'MEDIUM' : 'LOW']?.color }}>
                {riskScore}
              </span>
              <RiskBadge level={riskScore >= 80 ? 'CRITICAL' : riskScore >= 60 ? 'HIGH' : riskScore >= 40 ? 'MEDIUM' : 'LOW'} />
            </div>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500 dark:text-gray-400">Total Clauses</span>
            <span className="text-sm font-semibold">{contract.clauses?.length || 0}</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-500 dark:text-gray-400">Missing Clauses</span>
            <span className="text-sm font-semibold text-risk-critical">{contract.missing_clauses?.length || 0}</span>
          </div>
          {contract.clauses && (
            <div className="mt-2 space-y-2">
              <p className="text-xs font-medium text-gray-500 dark:text-gray-400">Risk Distribution</p>
              {['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map((level) => {
                const count = contract.clauses.filter((c) => c.risk_level === level).length;
                return (
                  <div key={level} className="flex items-center justify-between text-xs">
                    <span style={{ color: RISK_LEVELS[level].color }}>{RISK_LEVELS[level].label}</span>
                    <span className="font-medium">{count}</span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    );
  };

  return (
    <motion.div
      variants={pageVariants}
      initial="initial"
      animate="animate"
      exit="exit"
      className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8"
    >
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-8"
      >
        <button
          onClick={() => navigate('/')}
          className="mb-4 flex items-center gap-2 text-sm text-gray-500 hover:text-brand-navy dark:hover:text-brand-gold"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Upload
        </button>
        <h1 className="flex items-center gap-3 text-2xl font-bold text-brand-navy dark:text-white">
          <GitCompare className="h-7 w-7 text-brand-gold" />
          Compare Contracts
        </h1>
        <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
          Enter two analysis IDs to compare risk scores, missing clauses, and key differences side by side.
        </p>
      </motion.div>

      {/* Input Section */}
      <div className="card mb-8 p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end">
          <div className="flex-1">
            <label htmlFor="id1" className="mb-1.5 block text-sm font-semibold text-gray-700 dark:text-gray-300">
              First Analysis ID
            </label>
            <input
              id="id1"
              type="text"
              value={id1}
              onChange={(e) => setId1(e.target.value)}
              placeholder="e.g. abc-123-def"
              className="input-field"
              aria-label="First analysis ID"
            />
          </div>
          <div className="flex items-center justify-center">
            <GitCompare className="h-5 w-5 text-gray-400" />
          </div>
          <div className="flex-1">
            <label htmlFor="id2" className="mb-1.5 block text-sm font-semibold text-gray-700 dark:text-gray-300">
              Second Analysis ID
            </label>
            <input
              id="id2"
              type="text"
              value={id2}
              onChange={(e) => setId2(e.target.value)}
              placeholder="e.g. xyz-456-uvw"
              className="input-field"
              aria-label="Second analysis ID"
            />
          </div>
          <button
            onClick={handleCompare}
            disabled={isComparing}
            className="btn-gold whitespace-nowrap"
          >
            {isComparing ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <GitCompare className="h-4 w-4" />
            )}
            Compare
          </button>
        </div>
      </div>

      {/* Comparison Results */}
      {(contract1 || contract2) && (
        <div className="space-y-8">
          {/* Side by Side Summary */}
          <div className="grid gap-6 lg:grid-cols-2">
            {renderContractSummary(contract1, 'Contract A')}
            {renderContractSummary(contract2, 'Contract B')}
          </div>

          {/* Score Comparison */}
          {contract1 && contract2 && (
            <div className="card p-6">
              <h3 className="mb-4 text-lg font-bold text-brand-navy dark:text-white">
                Risk Score Comparison
              </h3>
              <div className="flex items-center justify-center gap-8 py-4">
                <div className="text-center">
                  <ScoreGauge score={contract1.risk_score ?? 0} size="md" />
                  <p className="mt-2 text-sm font-medium text-gray-500 dark:text-gray-400">Contract A</p>
                </div>
                <div className="text-2xl font-bold text-gray-300 dark:text-gray-600">vs</div>
                <div className="text-center">
                  <ScoreGauge score={contract2.risk_score ?? 0} size="md" />
                  <p className="mt-2 text-sm font-medium text-gray-500 dark:text-gray-400">Contract B</p>
                </div>
              </div>
            </div>
          )}

          {/* Missing Clause Comparison */}
          {contract1 && contract2 && (
            <div className="card p-6">
              <h3 className="mb-4 flex items-center gap-2 text-lg font-bold text-brand-navy dark:text-white">
                <AlertTriangle className="h-5 w-5 text-risk-critical" />
                Missing Clause Comparison
              </h3>
              <div className="grid gap-6 lg:grid-cols-2">
                <div>
                  <h4 className="mb-3 text-sm font-semibold text-gray-700 dark:text-gray-300">
                    Contract A — Missing ({contract1.missing_clauses?.length || 0})
                  </h4>
                  {(contract1.missing_clauses || []).length === 0 ? (
                    <p className="flex items-center gap-2 text-sm text-risk-low">
                      <CheckCircle2 className="h-4 w-4" /> All important clauses present
                    </p>
                  ) : (
                    <div className="space-y-2">
                      {contract1.missing_clauses.map((mc, idx) => (
                        <div key={idx} className="rounded-lg border border-risk-missing/30 bg-risk-missing/5 p-3">
                          <p className="text-sm font-semibold text-risk-missing">
                            {mc.category || mc.clause_type || 'Unknown'}
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                            {mc.reason || mc.description || ''}
                          </p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
                <div>
                  <h4 className="mb-3 text-sm font-semibold text-gray-700 dark:text-gray-300">
                    Contract B — Missing ({contract2.missing_clauses?.length || 0})
                  </h4>
                  {(contract2.missing_clauses || []).length === 0 ? (
                    <p className="flex items-center gap-2 text-sm text-risk-low">
                      <CheckCircle2 className="h-4 w-4" /> All important clauses present
                    </p>
                  ) : (
                    <div className="space-y-2">
                      {contract2.missing_clauses.map((mc, idx) => (
                        <div key={idx} className="rounded-lg border border-risk-missing/30 bg-risk-missing/5 p-3">
                          <p className="text-sm font-semibold text-risk-missing">
                            {mc.category || mc.clause_type || 'Unknown'}
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                            {mc.reason || mc.description || ''}
                          </p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Highlighted Differences from comparison API */}
          {comparison && comparison.differences && (
            <div className="card p-6">
              <h3 className="mb-4 flex items-center gap-2 text-lg font-bold text-brand-navy dark:text-white">
                <FileText className="h-5 w-5 text-brand-gold" />
                Key Differences
              </h3>
              <div className="space-y-4">
                {comparison.differences.map((diff, idx) => (
                  <RedlineDiff
                    key={idx}
                    original={diff.original || diff.contract_a_text || ''}
                    suggested={diff.suggested || diff.contract_b_text || ''}
                    riskLevel={diff.risk_level || 'MEDIUM'}
                    changeDescription={diff.description || diff.reason || 'Difference detected'}
                  />
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Empty State */}
      {!contract1 && !contract2 && !isComparing && (
        <div className="card p-12 text-center">
          <GitCompare className="mx-auto h-12 w-12 text-gray-300 dark:text-gray-600" />
          <h3 className="mt-4 text-lg font-semibold text-gray-700 dark:text-gray-300">
            Compare Two Contracts
          </h3>
          <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">
            Enter the analysis IDs from two previously analysed contracts to see a detailed comparison.
          </p>
        </div>
      )}
    </motion.div>
  );
}
