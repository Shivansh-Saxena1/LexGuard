import React, { useState, useMemo, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useResults } from '../App';
import RiskBadge, { SeverityBadge, ConfidenceBadge, ContradictionBadge } from '../components/RiskBadge';
import ClauseCard, { ClauseCardSkeleton } from '../components/ClauseCard';
import RedlineDiff from '../components/RedlineDiff';
import ScoreGauge, { ScoreGaugeSkeleton } from '../components/ScoreGauge';
import {
  ArrowLeft, Download, AlertTriangle, FileWarning, CheckCircle2, Search, Filter,
  MapPin, Gavel, ShieldAlert, Clock, Zap, AlertCircle, BookOpen, ShieldCheck,
  XCircle, CheckCircle, ChevronRight, Scale, FileText, ArrowRightLeft, Tag, Lightbulb,
  FileDown, FileCheck, Loader2
} from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const TABS = [
  { key: 'overview', label: 'Overview', icon: FileText },
  { key: 'clauses', label: 'Risk Clauses', icon: AlertTriangle },
  { key: 'compliance', label: 'Compliance', icon: ShieldCheck },
  { key: 'redlines', label: 'Redlines', icon: ArrowRightLeft },
];

const RISK_COLORS = {
  CRITICAL: 'bg-red-600',
  HIGH: 'bg-orange-500',
  MEDIUM: 'bg-amber-500',
  LOW: 'bg-green-600',
  MISSING: 'bg-purple-600',
};

export default function ResultsPage() {
  const navigate = useNavigate();
  const { results, analysisId, filename } = useResults();
  const [activeTab, setActiveTab] = useState('overview');
  const [riskFilter, setRiskFilter] = useState('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [redlineClause, setRedlineClause] = useState(null);
  const [loaded, setLoaded] = useState(false);
  const redlineRef = useRef(null);

  // Redirect if no results
  useEffect(() => {
    if (!results) {
      navigate('/');
    } else {
      // Trigger animations after mount
      const timer = setTimeout(() => setLoaded(true), 100);
      return () => clearTimeout(timer);
    }
  }, [results, navigate]);

  if (!results) return null;

  const {
    clauses, risk_breakdown, overall_score, executive_summary,
    missing_clauses, missing_clause_details, contract_type,
    contract_type_detection, total_clauses, contradictions,
    compliance, processing_time_ms, analysis_timestamp
  } = results;

  // Identify jurisdiction and dispute resolution missing clauses
  const jurisdictionMissing = missing_clauses?.some(m =>
    typeof m === 'string' ? m.includes('Jurisdiction') : m.clause_type?.includes('jurisdiction')
  ) || false;
  const disputeResolutionMissing = missing_clauses?.some(m =>
    typeof m === 'string' ? m.includes('Dispute Resolution') : m.clause_type?.includes('dispute')
  ) || false;

  // Filtered clauses
  const filteredClauses = useMemo(() => {
    let filtered = [...(clauses || [])];

    if (riskFilter !== 'ALL') {
      filtered = filtered.filter(c => c.risk?.risk_level === riskFilter);
    }

    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      filtered = filtered.filter(c =>
        c.text?.toLowerCase().includes(q) ||
        c.risk?.plain_english?.toLowerCase().includes(q) ||
        c.clause_type?.toLowerCase().includes(q)
      );
    }

    // Sort: highest risk first
    filtered.sort((a, b) => (b.risk?.risk_score || 0) - (a.risk?.risk_score || 0));
    return filtered;
  }, [clauses, riskFilter, searchQuery]);

  // Redline clauses
  const redlineClauses = useMemo(() => {
    return (clauses || []).filter(c => c.redline);
  }, [clauses]);

  // Missing jurisdiction/DR clauses with redline suggestions
  const missingWithRedlines = useMemo(() => {
    return (clauses || []).filter(c =>
      c.risk?.risk_level === 'MISSING' && c.redline &&
      (c.clause_type === 'jurisdiction' || c.clause_type === 'dispute_resolution')
    );
  }, [clauses]);

  const handleRedlineClick = (clause) => {
    setRedlineClause(clause);
    setActiveTab('redlines');
    setTimeout(() => {
      redlineRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 150);
  };

  const handleExport = () => {
    window.open(`${API_URL}/analyze/${analysisId}/export`, '_blank');
  };

  const [downloadingDoc, setDownloadingDoc] = useState(false);
  const [downloadingReport, setDownloadingReport] = useState(false);

  const handleDownloadCorrected = async () => {
    setDownloadingDoc(true);
    try {
      const response = await fetch(`${API_URL}/analyze/${analysisId}/corrected-document`);
      if (!response.ok) throw new Error('Download failed');
      const blob = await response.blob();
      const contentDisposition = response.headers.get('Content-Disposition');
      let filename = `${filename_base}_corrected.pdf`;
      if (contentDisposition) {
        const match = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
        if (match) filename = match[1].replace(/['"]/g, '');
      }
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = filename;
      document.body.appendChild(a); a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('Corrected doc download error:', err);
    } finally {
      setDownloadingDoc(false);
    }
  };

  const handleDownloadReport = async () => {
    setDownloadingReport(true);
    try {
      const response = await fetch(`${API_URL}/analyze/${analysisId}/report-pdf`);
      if (!response.ok) throw new Error('Download failed');
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = `LexGuard_Report_${analysisId?.slice(0, 8) || 'report'}.pdf`;
      document.body.appendChild(a); a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('PDF report download error:', err);
    } finally {
      setDownloadingReport(false);
    }
  };

  const filename_base = filename ? filename.replace(/\.[^.]+$/, '') : 'document';

  // Format processing time
  const formatProcessingTime = (ms) => {
    if (!ms) return 'N/A';
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(1)}s`;
  };

  // Format timestamp
  const formatTimestamp = (ts) => {
    if (!ts) return 'N/A';
    try {
      return new Date(ts).toLocaleString('en-IN', {
        dateStyle: 'medium',
        timeStyle: 'short',
      });
    } catch {
      return ts;
    }
  };

  // Get contract type confidence
  const contractConfidence = contract_type_detection?.confidence || null;

  // Get compliance data
  const complianceData = compliance || {
    compliance_score: 0,
    checks_passed: 0,
    checks_total: 0,
    violations: [],
    recommendations: [],
    act_references: [],
  };

  // Tab content animation variants
  const tabVariants = {
    hidden: { opacity: 0, y: 8 },
    visible: { opacity: 1, y: 0 },
    exit: { opacity: 0, y: -8 },
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="flex items-center justify-between mb-6"
      >
        <button
          onClick={() => navigate('/')}
          className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors text-sm"
        >
          <ArrowLeft className="w-4 h-4" /> New Analysis
        </button>
        <div className="flex items-center gap-3">
          <span className="text-xs text-gray-500 flex items-center gap-1.5">
            {contract_type}
            {contractConfidence !== null && (
              <ConfidenceBadge confidence={contractConfidence} />
            )}
            <span className="text-gray-600 mx-1">•</span>
            {total_clauses} clauses
          </span>
          <button
            onClick={handleExport}
            className="flex items-center gap-1.5 text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg border border-gray-600 transition-colors"
            title="Export analysis as HTML"
          >
            <Download className="w-3.5 h-3.5" /> Export HTML
          </button>
          <button
            onClick={handleDownloadCorrected}
            disabled={downloadingDoc}
            className="flex items-center gap-1.5 text-xs bg-emerald-800/60 hover:bg-emerald-700/70 text-emerald-300 px-3 py-1.5 rounded-lg border border-emerald-600/50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            title="Download corrected document with AI-suggested fixes applied (preserves original layout)"
          >
            {downloadingDoc ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileCheck className="w-3.5 h-3.5" />} 
            Corrected Doc
          </button>
          <button
            onClick={handleDownloadReport}
            disabled={downloadingReport}
            className="flex items-center gap-1.5 text-xs bg-blue-800/60 hover:bg-blue-700/70 text-blue-300 px-3 py-1.5 rounded-lg border border-blue-600/50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            title="Download professional PDF analysis report"
          >
            {downloadingReport ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileDown className="w-3.5 h-3.5" />} 
            PDF Report
          </button>
        </div>
      </motion.div>

      {/* Jurisdiction & Dispute Resolution Alert Banner */}
      <AnimatePresence>
        {(jurisdictionMissing || disputeResolutionMissing) && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
            className="mb-6 bg-red-900/20 border border-red-700/50 rounded-xl p-4"
          >
            <div className="flex items-center gap-2 mb-3">
              <ShieldAlert className="w-5 h-5 text-red-400" />
              <h3 className="text-sm font-semibold text-red-400">Critical Missing Clauses Detected</h3>
            </div>
            <div className="space-y-2">
              {jurisdictionMissing && (
                <div className="flex items-start gap-3 bg-red-900/30 rounded-lg p-3">
                  <MapPin className="w-4 h-4 text-red-400 mt-0.5 shrink-0" />
                  <div>
                    <p className="text-sm font-medium text-red-300">Missing Jurisdiction Clause</p>
                    <p className="text-xs text-red-400/80 mt-1">
                      This contract does not specify which court has jurisdiction. Without this, you may have to travel to a distant city to file a case.
                      <button
                        onClick={() => { setActiveTab('redlines'); }}
                        className="ml-1 text-red-300 underline hover:text-red-200"
                      >
                        View suggested clause →
                      </button>
                    </p>
                  </div>
                </div>
              )}
              {disputeResolutionMissing && (
                <div className="flex items-start gap-3 bg-red-900/30 rounded-lg p-3">
                  <Gavel className="w-4 h-4 text-red-400 mt-0.5 shrink-0" />
                  <div>
                    <p className="text-sm font-medium text-red-300">Missing Dispute Resolution Method</p>
                    <p className="text-xs text-red-400/80 mt-1">
                      This contract does not specify how disputes will be resolved. Without this, you are forced into civil court litigation which can take 3-5+ years.
                      <button
                        onClick={() => { setActiveTab('redlines'); }}
                        className="ml-1 text-red-300 underline hover:text-red-200"
                      >
                        View suggested clause →
                      </button>
                    </p>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Tabs */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.4, delay: 0.1 }}
        className="flex border-b border-gray-800 mb-6 overflow-x-auto"
      >
        {TABS.map(tab => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`flex items-center gap-2 px-5 py-3 text-sm font-medium transition-all duration-200 border-b-2 whitespace-nowrap ${
                activeTab === tab.key
                  ? 'text-blue-400 border-blue-400'
                  : 'text-gray-400 border-transparent hover:text-gray-200'
              }`}
            >
              <Icon className="w-4 h-4" />
              {tab.label}
              {tab.key === 'clauses' && (risk_breakdown?.HIGH || 0) + (risk_breakdown?.CRITICAL || 0) > 0 && (
                <span className="text-[10px] bg-red-500/20 text-red-400 px-1.5 py-0.5 rounded-full">
                  {(risk_breakdown?.HIGH || 0) + (risk_breakdown?.CRITICAL || 0)}
                </span>
              )}
              {tab.key === 'redlines' && redlineClauses.length > 0 && (
                <span className="text-[10px] bg-blue-500/20 text-blue-400 px-1.5 py-0.5 rounded-full">
                  {redlineClauses.length}
                </span>
              )}
              {tab.key === 'redlines' && missingWithRedlines.length > 0 && (
                <span className="text-[10px] bg-red-500/20 text-red-400 px-1.5 py-0.5 rounded-full">
                  +{missingWithRedlines.length}
                </span>
              )}
              {tab.key === 'compliance' && complianceData.violations?.length > 0 && (
                <span className="text-[10px] bg-amber-500/20 text-amber-400 px-1.5 py-0.5 rounded-full">
                  {complianceData.violations.length}
                </span>
              )}
            </button>
          );
        })}
      </motion.div>

      {/* Tab Content */}
      <AnimatePresence mode="wait">
        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <motion.div
            key="overview"
            variants={tabVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={{ duration: 0.25 }}
            className="space-y-6"
          >
            {/* Score Gauges Row */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Risk Score Gauge */}
              <div className="flex justify-center">
                <ScoreGauge score={overall_score} type="risk" />
              </div>

              {/* Risk Breakdown */}
              <div className="md:col-span-2 bg-gray-800 rounded-xl p-5">
                <h3 className="text-sm font-medium text-gray-300 mb-4">Risk Breakdown</h3>
                <div className="grid grid-cols-5 gap-3">
                  {Object.entries(risk_breakdown || {}).map(([level, count]) => (
                    <button
                      key={level}
                      onClick={() => { setRiskFilter(level); setActiveTab('clauses'); }}
                      className="text-center p-3 bg-gray-900 rounded-lg hover:bg-gray-700 transition-colors cursor-pointer group"
                    >
                      <div className={`inline-block w-3 h-3 rounded-full ${RISK_COLORS[level] || 'bg-gray-500'} mb-2 group-hover:scale-110 transition-transform`} />
                      <p className="text-2xl font-bold text-white">{count}</p>
                      <p className="text-[10px] text-gray-400 uppercase tracking-wide">{level}</p>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Executive Summary */}
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
              className="bg-gray-800 rounded-xl p-6"
            >
              <h3 className="text-sm font-medium text-gray-300 mb-3 flex items-center gap-2">
                <FileWarning className="w-4 h-4 text-blue-400" /> Executive Summary
              </h3>
              <div className="text-sm text-gray-300 leading-relaxed whitespace-pre-line">
                {executive_summary || 'Summary generation in progress...'}
              </div>
            </motion.div>

            {/* Contradiction Detection Section */}
            {contradictions?.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="bg-gray-800 rounded-xl p-5 border border-red-500/10"
              >
                <h3 className="text-sm font-medium text-red-400 mb-4 flex items-center gap-2">
                  <Zap className="w-4 h-4" /> Contradictions Detected
                </h3>
                <div className="space-y-4">
                  {contradictions.map((contra, i) => (
                    <div
                      key={i}
                      className="bg-gray-900 rounded-lg p-4 contradiction-glow"
                    >
                      <div className="flex items-center gap-2 mb-3 flex-wrap">
                        <ContradictionBadge severity={contra.severity} />
                        <span className="text-xs text-gray-400 capitalize">
                          {contra.contradiction_type?.replace(/_/g, ' ')}
                        </span>
                      </div>
                      <p className="text-sm text-gray-300 mb-3 leading-relaxed">
                        {contra.explanation}
                      </p>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        <div className="bg-red-900/10 border border-red-800/20 rounded-lg p-3">
                          <p className="text-[10px] text-red-400 font-semibold uppercase tracking-wide mb-1">
                            Clause A
                          </p>
                          <p className="text-xs text-gray-400 line-clamp-3">
                            {contra.clause_a_text?.length > 150
                              ? contra.clause_a_text.slice(0, 150) + '...'
                              : contra.clause_a_text}
                          </p>
                        </div>
                        <div className="bg-orange-900/10 border border-orange-800/20 rounded-lg p-3">
                          <p className="text-[10px] text-orange-400 font-semibold uppercase tracking-wide mb-1">
                            Clause B
                          </p>
                          <p className="text-xs text-gray-400 line-clamp-3">
                            {contra.clause_b_text?.length > 150
                              ? contra.clause_b_text.slice(0, 150) + '...'
                              : contra.clause_b_text}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Missing Clauses with Severity */}
            {(missing_clauses?.length > 0 || missing_clause_details?.length > 0) && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.25 }}
                className="bg-purple-900/10 border border-purple-800/50 rounded-xl p-5"
              >
                <h3 className="text-sm font-medium text-purple-400 mb-3 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4" /> Missing Standard Clauses
                </h3>
                <div className="space-y-2">
                  {/* Use missing_clause_details if available, otherwise fall back to missing_clauses */}
                  {(missing_clause_details?.length > 0 ? missing_clause_details : (missing_clauses || []).map((name, i) => ({
                    clause_type: name,
                    display_name: name,
                    severity: name.includes('Jurisdiction') ? 'CRITICAL' : name.includes('Dispute') ? 'HIGH' : 'MEDIUM',
                    suggestion: '',
                    legal_basis: '',
                  }))).map((detail, i) => {
                    const isJurisdiction = (detail.clause_type || detail.display_name || '').includes('Jurisdiction') || (detail.clause_type || '').includes('jurisdiction');
                    const isDR = (detail.clause_type || detail.display_name || '').includes('Dispute') || (detail.clause_type || '').includes('dispute');
                    return (
                      <div
                        key={i}
                        className={`flex items-start gap-3 text-sm p-3 rounded-lg transition-colors ${
                          isJurisdiction
                            ? 'bg-red-900/20 border border-red-800/30'
                            : isDR
                            ? 'bg-orange-900/20 border border-orange-800/30'
                            : 'bg-gray-800/30 border border-gray-700/20'
                        }`}
                      >
                        {isJurisdiction ? (
                          <MapPin className="w-4 h-4 text-red-400 mt-0.5 shrink-0" />
                        ) : isDR ? (
                          <Gavel className="w-4 h-4 text-orange-400 mt-0.5 shrink-0" />
                        ) : (
                          <AlertCircle className="w-4 h-4 text-purple-400 mt-0.5 shrink-0" />
                        )}
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className={`font-medium ${isJurisdiction || isDR ? 'text-red-300' : 'text-gray-300'}`}>
                              {detail.display_name || detail.clause_type}
                            </span>
                            <SeverityBadge severity={detail.severity || 'MEDIUM'} />
                            {detail.legal_basis && (
                              <span className="text-[10px] text-gray-500 bg-gray-700/50 px-1.5 py-0.5 rounded flex items-center gap-1">
                                <BookOpen className="w-2.5 h-2.5" />{detail.legal_basis}
                              </span>
                            )}
                          </div>
                          {detail.suggestion && (
                            <p className="text-xs text-gray-500 mt-1 leading-relaxed">
                              {detail.suggestion}
                            </p>
                          )}
                          {isJurisdiction && !detail.suggestion && (
                            <span className="text-red-400 text-xs">— Add Jurisdiction Clause</span>
                          )}
                          {isDR && !detail.suggestion && (
                            <span className="text-orange-400 text-xs">— Add Dispute Resolution Method</span>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </motion.div>
            )}

            {/* Contract Metadata */}
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-gray-800/50 rounded-xl p-4"
            >
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
                <div>
                  <p className="text-gray-500 text-xs">File</p>
                  <p className="text-gray-300 truncate">{filename}</p>
                </div>
                <div>
                  <p className="text-gray-500 text-xs">Contract Type</p>
                  <div className="flex items-center gap-2">
                    <p className="text-gray-300">{contract_type}</p>
                    {contractConfidence !== null && (
                      <ConfidenceBadge confidence={contractConfidence} />
                    )}
                  </div>
                </div>
                <div>
                  <p className="text-gray-500 text-xs">Total Clauses</p>
                  <p className="text-gray-300">{total_clauses}</p>
                </div>
                <div>
                  <p className="text-gray-500 text-xs">Processing Time</p>
                  <p className="text-gray-300 flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5 text-gray-500" />
                    {formatProcessingTime(processing_time_ms)}
                  </p>
                </div>
                <div>
                  <p className="text-gray-500 text-xs">Analysis ID</p>
                  <p className="text-gray-300 font-mono text-xs">{analysisId?.slice(0, 8)}...</p>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}

        {/* Risk Clauses Tab */}
        {activeTab === 'clauses' && (
          <motion.div
            key="clauses"
            variants={tabVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={{ duration: 0.25 }}
            className="space-y-4"
          >
            {/* Filter Bar */}
            <div className="flex flex-wrap items-center gap-3 mb-4">
              <div className="flex items-center gap-1.5">
                <Filter className="w-4 h-4 text-gray-400" />
                <span className="text-xs text-gray-400">Filter:</span>
              </div>
              {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'MISSING'].map(level => (
                <button
                  key={level}
                  onClick={() => setRiskFilter(level)}
                  className={`text-xs px-3 py-1 rounded-full transition-all duration-200 ${
                    riskFilter === level
                      ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20'
                      : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                  }`}
                >
                  {level === 'ALL' ? 'All' : level}
                  {level !== 'ALL' && (risk_breakdown?.[level] || 0) > 0 && ` (${risk_breakdown[level]})`}
                </button>
              ))}

              <div className="flex-1 min-w-[200px]">
                <div className="relative">
                  <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
                  <input
                    type="text"
                    placeholder="Search clauses..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="w-full bg-gray-800 border border-gray-700 rounded-lg pl-9 pr-3 py-1.5 text-sm text-gray-200 focus:outline-none focus:ring-1 focus:ring-blue-500"
                  />
                </div>
              </div>
            </div>

            <p className="text-xs text-gray-500">
              Showing {filteredClauses.length} of {(clauses || []).length} clauses
            </p>

            {/* Clause Cards */}
            <div className="space-y-3 stagger-children">
              {filteredClauses.map((clause, index) => (
                <ClauseCard
                  key={clause.id}
                  clause={clause}
                  onRedlineClick={handleRedlineClick}
                  index={index}
                />
              ))}
            </div>

            {filteredClauses.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                <CheckCircle2 className="w-12 h-12 mx-auto mb-3 text-green-500/50" />
                <p>No clauses match the current filter.</p>
              </div>
            )}
          </motion.div>
        )}

        {/* Compliance Tab */}
        {activeTab === 'compliance' && (
          <motion.div
            key="compliance"
            variants={tabVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={{ duration: 0.25 }}
            className="space-y-6"
          >
            {/* Compliance Score & Checks */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {/* Compliance Gauge */}
              <div className="flex justify-center">
                <ScoreGauge
                  score={complianceData.compliance_score || 0}
                  type="compliance"
                  label="Compliance Score"
                />
              </div>

              {/* Pass/Fail Checks */}
              <div className="md:col-span-2 bg-gray-800 rounded-xl p-5">
                <h3 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-green-400" /> Compliance Checks
                </h3>
                <div className="flex items-center gap-6 mb-4">
                  <div className="flex items-center gap-2">
                    <CheckCircle className="w-5 h-5 text-green-500" />
                    <span className="text-lg font-bold text-green-400">{complianceData.checks_passed || 0}</span>
                    <span className="text-xs text-gray-500">Passed</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <XCircle className="w-5 h-5 text-red-500" />
                    <span className="text-lg font-bold text-red-400">
                      {(complianceData.checks_total || 0) - (complianceData.checks_passed || 0)}
                    </span>
                    <span className="text-xs text-gray-500">Failed</span>
                  </div>
                  <div className="flex items-center gap-2 ml-auto">
                    <span className="text-xs text-gray-500">Total:</span>
                    <span className="text-sm font-medium text-gray-300">{complianceData.checks_total || 0}</span>
                  </div>
                </div>
                {/* Progress bar */}
                <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ease-out ${
                      (complianceData.compliance_score || 0) >= 70
                        ? 'bg-green-500'
                        : (complianceData.compliance_score || 0) >= 40
                        ? 'bg-amber-500'
                        : 'bg-red-500'
                    }`}
                    style={{ width: `${complianceData.compliance_score || 0}%` }}
                  />
                </div>
              </div>
            </div>

            {/* Violations */}
            {complianceData.violations?.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
                className="bg-red-900/10 border border-red-800/30 rounded-xl p-5"
              >
                <h3 className="text-sm font-medium text-red-400 mb-3 flex items-center gap-2">
                  <XCircle className="w-4 h-4" /> Violations
                </h3>
                <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
                  {complianceData.violations.map((violation, i) => (
                    <div
                      key={i}
                      className="flex items-start gap-3 p-3 bg-red-900/15 rounded-lg border border-red-800/15"
                    >
                      <XCircle className="w-4 h-4 text-red-400 mt-0.5 shrink-0" />
                      <p className="text-sm text-gray-300 leading-relaxed">{violation}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Recommendations */}
            {complianceData.recommendations?.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.15 }}
                className="bg-blue-900/10 border border-blue-800/30 rounded-xl p-5"
              >
                <h3 className="text-sm font-medium text-blue-400 mb-3 flex items-center gap-2">
                  <Lightbulb className="w-4 h-4" /> Recommendations
                </h3>
                <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
                  {complianceData.recommendations.map((rec, i) => (
                    <div
                      key={i}
                      className="flex items-start gap-3 p-3 bg-blue-900/15 rounded-lg border border-blue-800/15"
                    >
                      <ChevronRight className="w-4 h-4 text-blue-400 mt-0.5 shrink-0" />
                      <p className="text-sm text-gray-300 leading-relaxed">{rec}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Act References */}
            {complianceData.act_references?.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="bg-gray-800 rounded-xl p-5"
              >
                <h3 className="text-sm font-medium text-gray-300 mb-3 flex items-center gap-2">
                  <Scale className="w-4 h-4 text-amber-400" /> Indian Law References
                </h3>
                <div className="flex flex-wrap gap-2">
                  {complianceData.act_references.map((act, i) => (
                    <span
                      key={i}
                      className="inline-flex items-center gap-1.5 text-xs bg-amber-500/10 text-amber-400 border border-amber-500/20 px-3 py-1.5 rounded-full"
                    >
                      <Tag className="w-3 h-3" />
                      {act}
                    </span>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Empty compliance state */}
            {(!complianceData.violations?.length && !complianceData.recommendations?.length && !complianceData.act_references?.length) && (
              <div className="text-center py-12 text-gray-500">
                <ShieldCheck className="w-12 h-12 mx-auto mb-3 text-green-500/50" />
                <p>No compliance data available for this analysis.</p>
              </div>
            )}
          </motion.div>
        )}

        {/* Redlines Tab */}
        {activeTab === 'redlines' && (
          <motion.div
            key="redlines"
            variants={tabVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            transition={{ duration: 0.25 }}
            className="space-y-6"
            ref={redlineRef}
          >
            {/* Missing clause redlines (jurisdiction & dispute resolution) - shown first */}
            {missingWithRedlines.length > 0 && (
              <div className="mb-6">
                <h3 className="text-sm font-semibold text-red-400 mb-3 flex items-center gap-2">
                  <ShieldAlert className="w-4 h-4" />
                  Suggested Clauses for Missing Provisions
                </h3>
                <p className="text-xs text-gray-500 mb-4">
                  These clauses are missing from your contract. Click "Copy Revised" to get the suggested text to add.
                </p>
                <div className="space-y-4">
                  {missingWithRedlines.map(clause => (
                    <motion.div
                      key={clause.id}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3 }}
                      className="border border-red-800/50 rounded-lg overflow-hidden"
                    >
                      <div className="flex items-center gap-2 p-3 bg-red-900/20 border-b border-red-800/30">
                        <RiskBadge level="MISSING" />
                        <span className="text-xs text-red-300 font-medium">
                          {clause.clause_type === 'jurisdiction' ? (
                            <span className="flex items-center gap-1"><MapPin className="w-3 h-3" /> Add Jurisdiction Clause</span>
                          ) : clause.clause_type === 'dispute_resolution' ? (
                            <span className="flex items-center gap-1"><Gavel className="w-3 h-3" /> Add Dispute Resolution Method</span>
                          ) : (
                            clause.clause_type?.replace(/_/g, ' ')
                          )}
                        </span>
                      </div>
                      <RedlineDiff
                        original={clause.text}
                        revised={clause.redline}
                        title={`Suggested: ${clause.clause_type === 'jurisdiction' ? 'Jurisdiction Clause' : 'Dispute Resolution Clause'}`}
                      />
                    </motion.div>
                  ))}
                </div>
              </div>
            )}

            {/* Regular risky clause redlines */}
            {redlineClauses.filter(c => c.clause_type !== 'jurisdiction' && c.clause_type !== 'dispute_resolution').length > 0 ? (
              <div>
                <h3 className="text-sm font-semibold text-gray-300 mb-3">Redline Suggestions for Risky Clauses</h3>
                <p className="text-xs text-gray-500 mb-4">
                  Each redline below shows: the <span className="text-red-400">issue identified</span>, the <span className="text-amber-400">risk level</span>, and a <span className="text-green-400">recommended revision</span>. Additions are shown in green, deletions in red.
                </p>
                <div className="space-y-6">
                  {redlineClauses
                    .filter(c => c.clause_type !== 'jurisdiction' && c.clause_type !== 'dispute_resolution')
                    .map((clause, i) => (
                      <motion.div
                        key={clause.id}
                        initial={{ opacity: 0, y: 8 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.3, delay: i * 0.05 }}
                        className="bg-gray-800/30 rounded-lg border border-gray-700/50 overflow-hidden"
                      >
                        {/* Redline Header: Issue + Risk */}
                        <div className="p-3 border-b border-gray-700/30">
                          <div className="flex items-center gap-2 mb-2">
                            <RiskBadge level={clause.risk?.risk_level} />
                            <span className="text-xs text-gray-400 bg-gray-700/50 px-2 py-0.5 rounded">
                              {clause.clause_type?.replace(/_/g, ' ')}
                            </span>
                          </div>
                          {/* Structured Issue / Risk / Recommendation */}
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-2 text-xs">
                            <div className="bg-red-900/15 border border-red-800/20 rounded p-2">
                              <span className="text-red-400 font-semibold uppercase tracking-wide block mb-0.5">Issue</span>
                              <span className="text-gray-400">{clause.risk?.flags?.[0] || 'Risky clause detected'}</span>
                            </div>
                            <div className="bg-amber-900/15 border border-amber-800/20 rounded p-2">
                              <span className="text-amber-400 font-semibold uppercase tracking-wide block mb-0.5">Risk</span>
                              <span className="text-gray-400">{clause.risk?.plain_english?.slice(0, 120) || 'This clause poses legal risk'}...</span>
                            </div>
                            <div className="bg-green-900/15 border border-green-800/20 rounded p-2">
                              <span className="text-green-400 font-semibold uppercase tracking-wide block mb-0.5">Recommendation</span>
                              <span className="text-gray-400">Replace with the revised version shown below</span>
                            </div>
                          </div>
                        </div>
                        {/* Diff View */}
                        <RedlineDiff
                          original={clause.text}
                          revised={clause.redline}
                          title={`Redline: ${clause.id}`}
                        />
                      </motion.div>
                    ))}
                </div>
              </div>
            ) : missingWithRedlines.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <p>No redline suggestions were generated for this contract.</p>
                <p className="text-xs mt-2">Redlines are generated for the top 5 riskiest clauses only.</p>
              </div>
            ) : null}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Legal Disclaimer */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="mt-8 border-t border-gray-800 pt-4"
      >
        <div className="bg-gray-900/50 rounded-lg p-4 border border-gray-800/50">
          <div className="flex items-center gap-2 mb-2">
            <Scale className="w-4 h-4 text-amber-500/60" />
            <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Legal Disclaimer</h4>
          </div>
          <p className="text-[11px] text-gray-500 leading-relaxed">
            LexGuard is an AI-powered tool that provides preliminary contract risk analysis. It is <span className="text-gray-400 font-medium">NOT a substitute for professional legal advice</span>. 
            The risk scores, compliance checks, and redline suggestions are generated by an AI model and may contain errors or omissions. 
            Always consult a qualified Indian legal professional before making decisions based on this analysis. 
            LexGuard does not establish an attorney-client relationship. Indian law references are provided for educational purposes only.
          </p>
        </div>
      </motion.div>
    </div>
  );
}
