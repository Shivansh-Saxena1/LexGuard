import React from 'react';
import ReactDiffViewer, { DiffMethod } from 'react-diff-viewer-continued';
import { Copy, Check } from 'lucide-react';
import { motion } from 'framer-motion';

export default function RedlineDiff({ original, revised, title }) {
  const [copied, setCopied] = React.useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(revised);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const newStyles = {
    variables: {
      dark: {
        diffViewerBackground: '#111827',
        addedBackground: '#052e16',
        addedColor: '#bbf7d0',
        removedBackground: '#450a0a',
        removedColor: '#fecaca',
        wordAddedBackground: '#166534',
        wordRemovedBackground: '#991b1b',
        addedGutterBackground: '#052e16',
        removedGutterBackground: '#450a0a',
        gutterBackground: '#1f2937',
        gutterBackgroundDark: '#111827',
        highlightBackground: '#1e3a5f',
        highlightGutterBackground: '#1e3a5f',
        codeFoldGutterBackground: '#1f2937',
        codeFoldBackground: '#1f2937',
        emptyLineBackground: '#1f2937',
        gutterColor: '#9ca3af',
        addedGutterColor: '#4ade80',
        removedGutterColor: '#f87171',
        codeFoldContentColor: '#9ca3af',
        diffViewerTitleColor: '#f3f4f6',
        diffViewerTitleBackground: '#1f2937',
      }
    },
    line: {
      padding: '4px 8px',
      fontSize: '13px',
    },
    gutter: {
      padding: '4px 8px',
      minWidth: '40px',
    },
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className="bg-gray-800 rounded-lg overflow-hidden border border-gray-700"
    >
      <div className="flex items-center justify-between px-4 py-3 bg-gray-900 border-b border-gray-700">
        <h4 className="text-sm font-medium text-gray-200">{title || 'Redline Suggestion'}</h4>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 text-xs text-blue-400 hover:text-blue-300 transition-colors px-2 py-1 rounded hover:bg-blue-500/10"
        >
          {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
          {copied ? 'Copied!' : 'Copy Revised'}
        </button>
      </div>
      <div className="diff-viewer">
        <ReactDiffViewer
          oldValue={original}
          newValue={revised}
          splitView={true}
          compareMethod={DiffMethod.WORDS}
          useDarkTheme={true}
          styles={newStyles}
          leftTitle="Original"
          rightTitle="Revised"
        />
      </div>
    </motion.div>
  );
}
