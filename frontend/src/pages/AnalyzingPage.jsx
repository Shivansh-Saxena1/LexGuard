import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useResults } from '../App';
import axios from 'axios';
import { FileSearch, Cpu, Shield, FileText, Loader2, Check } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const STAGES = [
  { key: 'extracting', label: 'Extracting Text', icon: FileText, desc: 'Reading your contract PDF...' },
  { key: 'segmenting', label: 'Segmenting Clauses', icon: FileSearch, desc: 'Identifying individual clauses...' },
  { key: 'embedding', label: 'Building Embeddings', icon: Cpu, desc: 'Creating vector representations...' },
  { key: 'scoring', label: 'Scoring Risk', icon: Shield, desc: 'Evaluating clause risk levels...' },
  { key: 'redlining', label: 'Generating Redlines', icon: FileText, desc: 'Creating suggested revisions...' },
  { key: 'summarizing', label: 'Compiling Report', icon: Shield, desc: 'Writing executive summary...' },
];

const STAGE_INDEX = {
  extracting: 0,
  segmenting: 1,
  embedding: 2,
  scoring: 3,
  redlining: 4,
  summarizing: 5,
  complete: 6,
};

export default function AnalyzingPage() {
  const navigate = useNavigate();
  const { analysisId, filename, setResults } = useResults();
  const [currentStage, setCurrentStage] = useState(0);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!analysisId) {
      navigate('/');
      return;
    }

    const poll = async () => {
      try {
        const res = await axios.get(`${API_URL}/analyze/${analysisId}/status`, { timeout: 10000 });
        const data = res.data;

        if (data.status === 'complete') {
          // Fetch full results
          const resultRes = await axios.get(`${API_URL}/analyze/${analysisId}`, { timeout: 30000 });
          setResults(resultRes.data);
          navigate('/results');
          return;
        }

        if (data.status === 'error') {
          setError(data.error || 'Analysis failed');
          return;
        }

        // Update progress
        const stageIdx = STAGE_INDEX[data.status] ?? 0;
        setCurrentStage(stageIdx);
        setProgress(data.progress || 0);
      } catch (err) {
        // Don't set error on network issues, keep polling
        console.warn('Poll error:', err.message);
      }
    };

    const interval = setInterval(poll, 2000);
    poll(); // Initial poll

    return () => clearInterval(interval);
  }, [analysisId, navigate, setResults]);

  if (error) {
    return (
      <div className="max-w-lg mx-auto px-4 py-20 text-center">
        <div className="bg-red-900/20 border border-red-800 rounded-xl p-8">
          <h2 className="text-xl font-semibold text-red-400 mb-2">Analysis Failed</h2>
          <p className="text-gray-400 text-sm mb-4">{error}</p>
          <button
            onClick={() => navigate('/')}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-16">
      {/* Header */}
      <div className="text-center mb-10">
        <div className="relative inline-block">
          <div className="w-20 h-20 rounded-full bg-blue-500/10 flex items-center justify-center mx-auto animate-pulse-glow">
            <Shield className="w-10 h-10 text-blue-400" />
          </div>
        </div>
        <h2 className="text-2xl font-bold text-white mt-4">Analyzing Your Contract</h2>
        <p className="text-gray-400 mt-1">
          {filename ? `Processing: ${filename}` : 'Please wait...'}
        </p>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex justify-between text-xs text-gray-400 mb-2">
          <span>Progress</span>
          <span>{progress}%</span>
        </div>
        <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
          <div
            className="h-full bg-blue-500 rounded-full transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Stage Stepper */}
      <div className="space-y-3">
        {STAGES.map((stage, idx) => {
          const isComplete = idx < currentStage;
          const isActive = idx === currentStage;
          const isPending = idx > currentStage;
          const Icon = stage.icon;

          return (
            <div
              key={stage.key}
              className={`flex items-center gap-4 p-3 rounded-lg transition-all duration-300 ${
                isActive
                  ? 'bg-blue-500/10 border border-blue-500/30'
                  : isComplete
                  ? 'bg-green-500/5'
                  : 'bg-gray-800/30'
              }`}
            >
              <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                isComplete
                  ? 'bg-green-600'
                  : isActive
                  ? 'bg-blue-600 animate-pulse'
                  : 'bg-gray-700'
              }`}>
                {isComplete ? (
                  <Check className="w-4 h-4 text-white" />
                ) : isActive ? (
                  <Loader2 className="w-4 h-4 text-white animate-spin" />
                ) : (
                  <Icon className="w-4 h-4 text-gray-500" />
                )}
              </div>

              <div className="flex-1 min-w-0">
                <p className={`text-sm font-medium ${
                  isComplete ? 'text-green-400' : isActive ? 'text-blue-400' : 'text-gray-500'
                }`}>
                  {stage.label}
                </p>
                {isActive && (
                  <p className="text-xs text-gray-400 mt-0.5">{stage.desc}</p>
                )}
              </div>

              {isComplete && (
                <span className="text-xs text-green-400 font-medium">Done</span>
              )}
            </div>
          );
        })}
      </div>

      <p className="text-center text-xs text-gray-600 mt-8">
        Analysis typically takes 30-90 seconds depending on contract length
      </p>
    </div>
  );
}
