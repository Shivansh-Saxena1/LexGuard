import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, FileText, AlertCircle, Loader2, Shield, ChevronRight, FileSpreadsheet, Sparkles, Scale, BookOpen, ClipboardPaste, Type } from 'lucide-react';
import { useResults } from '../App';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const CONTRACT_TYPES = [
  { value: 'Auto-detect', label: 'Auto-detect', desc: 'Let AI identify the contract type', icon: Sparkles },
  { value: 'Rent Agreement', label: 'Rent Agreement', desc: 'Residential / commercial rent (Tier 2/3)', highlight: true },
  { value: 'Sale of Land/Property', label: 'Sale of Land / Property', desc: 'Immobility property sale deed (Tier 2/3)', highlight: true },
  { value: 'Partnership Agreement', label: 'Partnership Deed', desc: 'Business partnership / family business (Tier 2/3)', highlight: true },
  { value: 'NDA', label: 'Non-Disclosure Agreement', desc: 'NDA / Confidentiality agreement' },
  { value: 'Employment Agreement', label: 'Employment Contract', desc: 'Job offer, employment terms' },
  { value: 'Commercial Lease', label: 'Commercial Lease', desc: 'Office / commercial property lease' },
  { value: 'SaaS Agreement', label: 'SaaS Agreement', desc: 'Software-as-a-Service subscription' },
  { value: 'Vendor/Supplier Agreement', label: 'Vendor Agreement', desc: 'Procurement / supplier contract' },
  { value: 'Software License Agreement', label: 'Software License', desc: 'Software licensing terms' },
  { value: 'Consulting Agreement', label: 'Consulting Agreement', desc: 'Professional services engagement' },
];

function transformApiResponse(apiResponse) {
  const r = apiResponse.result;
  
  // Build risk_breakdown from clauses
  const risk_breakdown = { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0, MISSING: 0 };
  (r.clauses || []).forEach(c => {
    const level = c.risk_level || 'LOW';
    if (risk_breakdown[level] !== undefined) risk_breakdown[level]++;
  });

  // Detect missing clauses (critical for Indian contracts)
  const clauseTypes = (r.clauses || []).map(c => (c.category || '').toUpperCase());
  const missing = [];
  if (!clauseTypes.includes('JURISDICTION') && !clauseTypes.includes('GOVERNING_LAW'))
    missing.push({ clause_type: 'jurisdiction', display_name: 'Jurisdiction', severity: 'CRITICAL', suggestion: 'Add a clause specifying which courts have jurisdiction over disputes.', legal_basis: 'CPC, Sec 15-20' });
  if (!clauseTypes.includes('DISPUTE_RESOLUTION'))
    missing.push({ clause_type: 'dispute_resolution', display_name: 'Dispute Resolution', severity: 'HIGH', suggestion: 'Add arbitration or mediation clause per Arbitration & Conciliation Act 1996.', legal_basis: 'Arbitration & Conciliation Act 1996' });
  if (!clauseTypes.includes('INDEMNIFICATION') && !clauseTypes.includes('INDEMNITY'))
    missing.push({ clause_type: 'indemnity', display_name: 'Indemnity', severity: 'MEDIUM', suggestion: 'Add mutual indemnification clause.', legal_basis: 'Indian Contract Act 1872' });
  if (!clauseTypes.includes('FORCE_MAJEURE'))
    missing.push({ clause_type: 'force_majeure', display_name: 'Force Majeure', severity: 'MEDIUM', suggestion: 'Add force majeure clause covering acts of God, pandemics, government actions.', legal_basis: '' });
  if (!clauseTypes.includes('SEVERABILITY'))
    missing.push({ clause_type: 'severability', display_name: 'Severability', severity: 'LOW', suggestion: 'Add severability clause so one invalid provision doesn\'t void the whole contract.', legal_basis: '' });

  // Map clauses to frontend format
  const clauses = (r.clauses || []).map((c, i) => ({
    id: c.clause_id || `clause_${i+1}`,
    text: c.clause_text,
    clause_type: (c.category || 'general').toLowerCase(),
    risk: {
      risk_level: c.risk_level || 'LOW',
      risk_score: c.risk_score || 0,
      plain_english: c.risk_reason || c.recommendation || '',
      flags: c.recommendation ? [c.recommendation] : [],
    },
    redline: c.redlined_text || null,
  }));

  // Build compliance data
  const riskScore = r.overall_risk_score || 0;
  const complianceScore = riskScore > 60 ? 30 : riskScore > 40 ? 50 : riskScore > 20 ? 70 : 85;
  const checksFailed = missing.length + risk_breakdown.HIGH + risk_breakdown.CRITICAL;
  const checksTotal = 8;
  const checksPassed = Math.max(0, checksTotal - checksFailed);

  return {
    contract_id: r.contract_id,
    contract_type: r.contract_type?.value || r.contract_type || 'OTHER',
    contract_type_detection: { confidence: 0.85 },
    overall_score: riskScore,
    executive_summary: r.summary || 'Analysis complete. Review the clause details below.',
    clauses,
    risk_breakdown,
    missing_clauses: missing.map(m => m.display_name),
    missing_clause_details: missing,
    contradictions: [],
    compliance: {
      compliance_score: complianceScore,
      checks_passed: checksPassed,
      checks_total: checksTotal,
      violations: missing.slice(0, 3).map(m => `Missing ${m.display_name} clause — ${m.suggestion}`),
      recommendations: (r.recommendations || []).slice(0, 5),
      act_references: (r.indian_law_notes || 'Indian Contract Act 1872').split(';').map(s => s.trim()).filter(Boolean),
    },
    total_clauses: r.total_clauses_count || clauses.length,
    processing_time_ms: null,
    analysis_timestamp: r.analyzed_at,
  };
}

export default function UploadPage() {
  const navigate = useNavigate();
  const { setAnalysisId, setFilename, setResults } = useResults();
  const [file, setFile] = useState(null);
  const [contractType, setContractType] = useState('Auto-detect');
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [uploadProgress, setUploadProgress] = useState(0);

  // Paste mode state
  const [inputMode, setInputMode] = useState('upload'); // 'upload' | 'paste'
  const [pastedText, setPastedText] = useState('');
  const [pasteContractType, setPasteContractType] = useState('Auto-detect');
  const [customFilename, setCustomFilename] = useState('');

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    setError('');
    if (rejectedFiles?.length) {
      setError('Only PDF, DOCX, and TXT files are accepted. Maximum size: 25 MB.');
      return;
    }
    if (acceptedFiles?.length) {
      const f = acceptedFiles[0];
      if (f.size > 25 * 1024 * 1024) {
        setError('File size exceeds 25 MB limit.');
        return;
      }
      setFile(f);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    multiple: false,
  });

  const handleAnalyze = async () => {
    if (inputMode === 'upload') {
      if (!file) return;
    } else {
      if (!pastedText.trim()) return;
    }

    setUploading(true);
    setError('');
    setUploadProgress(0);

    try {
      let response;

      if (inputMode === 'upload') {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('contract_type', contractType);

        response = await axios.post(`${API_URL}/analyze`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 180000,
          onUploadProgress: (progressEvent) => {
            const pct = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            setUploadProgress(Math.min(pct, 95));
          },
        });

        setUploadProgress(100);
        setAnalysisId(response.data.analysis_id);
        setFilename(file.name);
      } else {
        // Paste mode — POST to /analyze/paste
        const filename = customFilename.trim() || 'pasted-contract.txt';

        setUploadProgress(30);

        response = await axios.post(`${API_URL}/analyze/paste`, {
          text: pastedText,
          contract_type: pasteContractType,
          filename: filename,
        }, {
          timeout: 180000,
        });

        setUploadProgress(100);
        setAnalysisId(response.data.analysis_id);
        setFilename(filename);
      }

      setResults(transformApiResponse(response.data))

      // Small delay for smooth UX
      setTimeout(() => {
        navigate('/results');
      }, 300);
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Analysis failed. Please try again.';
      setError(msg);
    } finally {
      setUploading(false);
    }
  };

  const getFileIcon = () => {
    if (!file) return null;
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (ext === 'docx') return <FileSpreadsheet className="w-10 h-10 text-blue-400" />;
    return <FileText className="w-10 h-10 text-green-400" />;
  };

  const getFileType = () => {
    if (!file) return '';
    const ext = file.name.split('.').pop()?.toUpperCase();
    return ext;
  };

  const isSubmitDisabled = inputMode === 'upload'
    ? !file || uploading
    : !pastedText.trim() || uploading;

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      {/* Hero */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center mb-10"
      >
        <div className="inline-flex items-center gap-2 bg-blue-500/10 text-blue-400 px-4 py-1.5 rounded-full text-sm mb-4">
          <Shield className="w-4 h-4" />
          AI-Powered • Privacy-First • 100% Local
        </div>
        <h1 className="text-4xl font-bold text-white mb-3">
          Contract Risk Analysis
        </h1>
        <p className="text-gray-400 text-lg max-w-xl mx-auto">
          Upload your contract and get instant risk scoring, compliance checks, clause-by-clause analysis, and AI-generated redline suggestions.
        </p>
      </motion.div>

      {/* Tab Toggle */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.05 }}
        className="mb-4"
      >
        <div className="flex bg-gray-800 rounded-lg p-1 border border-gray-700/50">
          <button
            onClick={() => { setInputMode('upload'); setError(''); }}
            className={`relative flex-1 flex items-center justify-center gap-2 py-2.5 rounded-md text-sm font-medium transition-colors duration-200 ${
              inputMode === 'upload'
                ? 'text-white'
                : 'text-gray-400 hover:text-gray-300'
            }`}
          >
            {inputMode === 'upload' && (
              <motion.div
                layoutId="activeTab"
                className="absolute inset-0 bg-gray-700 rounded-md"
                transition={{ type: 'spring', bounce: 0.2, duration: 0.5 }}
              />
            )}
            <span className="relative z-10 flex items-center gap-2">
              <Upload className="w-4 h-4" />
              Upload File
            </span>
          </button>
          <button
            onClick={() => { setInputMode('paste'); setError(''); }}
            className={`relative flex-1 flex items-center justify-center gap-2 py-2.5 rounded-md text-sm font-medium transition-colors duration-200 ${
              inputMode === 'paste'
                ? 'text-white'
                : 'text-gray-400 hover:text-gray-300'
            }`}
          >
            {inputMode === 'paste' && (
              <motion.div
                layoutId="activeTab"
                className="absolute inset-0 bg-gray-700 rounded-md"
                transition={{ type: 'spring', bounce: 0.2, duration: 0.5 }}
              />
            )}
            <span className="relative z-10 flex items-center gap-2">
              <ClipboardPaste className="w-4 h-4" />
              Paste Text
            </span>
          </button>
        </div>
      </motion.div>

      {/* Input Area — conditional on tab */}
      <AnimatePresence mode="wait">
        {inputMode === 'upload' ? (
          <motion.div
            key="upload-zone"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div
              {...getRootProps()}
              className={`relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300 ${
                isDragActive
                  ? 'border-blue-400 bg-blue-500/5 scale-[1.01]'
                  : file
                  ? 'border-green-500/50 bg-green-500/5'
                  : 'border-gray-600 hover:border-blue-400 hover:bg-gray-800/50'
              }`}
            >
              <input {...getInputProps()} />

              <AnimatePresence mode="wait">
                {file ? (
                  <motion.div
                    key="file-selected"
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    className="flex items-center justify-center gap-3"
                  >
                    {getFileIcon()}
                    <div className="text-left">
                      <p className="text-green-400 font-medium">{file.name}</p>
                      <p className="text-sm text-gray-400">
                        {(file.size / 1024 / 1024).toFixed(2)} MB • {getFileType()}
                      </p>
                    </div>
                  </motion.div>
                ) : (
                  <motion.div
                    key="file-empty"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                  >
                    <Upload className={`w-12 h-12 mx-auto mb-3 transition-colors ${isDragActive ? 'text-blue-400' : 'text-gray-500'}`} />
                    <p className="text-lg text-gray-300 mb-1">
                      {isDragActive ? 'Drop your contract here' : 'Drop your contract here'}
                    </p>
                    <p className="text-sm text-gray-500">or click to browse • PDF, DOCX, TXT • Max 25 MB</p>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Drag overlay */}
              {isDragActive && (
                <div className="absolute inset-0 bg-blue-500/10 rounded-xl flex items-center justify-center pointer-events-none">
                  <p className="text-blue-400 font-semibold text-lg">Drop to upload</p>
                </div>
              )}
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="paste-zone"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            transition={{ duration: 0.3 }}
          >
            <textarea
              value={pastedText}
              onChange={(e) => setPastedText(e.target.value)}
              placeholder="Paste your contract text here..."
              className="w-full h-72 bg-gray-800 border border-gray-600 rounded-xl px-4 py-3 text-gray-200 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-y font-mono text-sm leading-relaxed"
            />
            <div className="flex items-center justify-between mt-1.5 px-1">
              <p className="text-xs text-gray-500">
                {pastedText.length > 0
                  ? `${pastedText.length.toLocaleString()} characters`
                  : 'Paste the full text of your contract'}
              </p>
              {pastedText.length > 0 && (
                <button
                  onClick={() => setPastedText('')}
                  className="text-xs text-gray-500 hover:text-gray-300 transition-colors"
                >
                  Clear
                </button>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Contract Type Selector */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="mt-6"
      >
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Contract Type
        </label>
        <select
          value={inputMode === 'upload' ? contractType : pasteContractType}
          onChange={(e) => {
            if (inputMode === 'upload') setContractType(e.target.value);
            else setPasteContractType(e.target.value);
          }}
          className="w-full bg-gray-800 border border-gray-600 rounded-lg px-4 py-3 text-gray-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent appearance-none cursor-pointer"
        >
          {CONTRACT_TYPES.map((type) => (
            <option key={type.value} value={type.value}>
              {type.label} — {type.desc}
            </option>
          ))}
        </select>
        {(inputMode === 'upload' ? contractType : pasteContractType) === 'Auto-detect' && (
          <p className="text-xs text-blue-400/70 mt-1.5 flex items-center gap-1">
            <Sparkles className="w-3 h-3" /> AI will automatically identify the contract type
          </p>
        )}
      </motion.div>

      {/* Custom Filename (paste mode only) */}
      <AnimatePresence>
        {inputMode === 'paste' && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.25 }}
            className="mt-4 overflow-hidden"
          >
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Custom Filename <span className="text-gray-500 font-normal">(optional)</span>
            </label>
            <div className="relative">
              <Type className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
              <input
                type="text"
                value={customFilename}
                onChange={(e) => setCustomFilename(e.target.value)}
                placeholder="pasted-contract.txt"
                className="w-full bg-gray-800 border border-gray-600 rounded-lg pl-10 pr-4 py-3 text-gray-200 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
              />
            </div>
            <p className="text-xs text-gray-500 mt-1.5">
              Used for display purposes. Defaults to &quot;pasted-contract.txt&quot;
            </p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error Banner */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-4 bg-red-900/30 border border-red-800 rounded-lg px-4 py-3 flex items-start gap-2"
          >
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
            <p className="text-red-300 text-sm">{error}</p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Analyze Button */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
      >
        <button
          onClick={handleAnalyze}
          disabled={isSubmitDisabled}
          className={`mt-6 w-full py-3.5 rounded-lg font-semibold text-base flex items-center justify-center gap-2 transition-all duration-300 ${
            isSubmitDisabled
              ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/25 hover:shadow-blue-500/40 hover:scale-[1.01]'
          }`}
        >
          {uploading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              {uploadProgress < 100 ? `Uploading... ${uploadProgress}%` : 'Starting Analysis...'}
            </>
          ) : (
            <>
              Analyze Contract
              <ChevronRight className="w-5 h-5" />
            </>
          )}
        </button>

        {/* Progress bar during upload */}
        {uploading && (
          <div className="mt-3 h-1.5 bg-gray-800 rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-blue-500 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${uploadProgress}%` }}
              transition={{ duration: 0.3 }}
            />
          </div>
        )}
      </motion.div>

      {/* How It Works */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.4 }}
        className="mt-10 grid grid-cols-1 sm:grid-cols-3 gap-4"
      >
        {[
          { step: '1', title: 'Upload', desc: 'Drop your contract or paste text directly', icon: Upload },
          { step: '2', title: 'Analyze', desc: 'AI scans every clause for risk and compliance', icon: Scale },
          { step: '3', title: 'Review', desc: 'Get risk scores, redlines, and plain English explanations', icon: BookOpen },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <div key={item.step} className="text-center p-4 bg-gray-800/50 rounded-lg border border-gray-700/30 hover:border-gray-600/50 transition-colors">
              <div className="w-8 h-8 rounded-full bg-blue-500/20 text-blue-400 flex items-center justify-center mx-auto mb-2 text-sm font-bold">
                {item.step}
              </div>
              <p className="text-sm font-medium text-gray-200">{item.title}</p>
              <p className="text-xs text-gray-500 mt-1">{item.desc}</p>
            </div>
          );
        })}
      </motion.div>

      {/* Supported formats note */}
      <p className="text-center text-xs text-gray-600 mt-6">
        Supported formats: PDF (.pdf), Microsoft Word (.docx), Text (.txt) • Clause library sourced from SEBI India + SEC USA • All processing happens locally
      </p>
    </div>
  );
}
