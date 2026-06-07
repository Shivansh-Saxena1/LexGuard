import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useResults } from '../App';
import { MessageSquare, Send, ArrowLeft, Bot, User, ChevronDown, ChevronUp, Sparkles, Loader2 } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const SUGGESTED_QUESTIONS = {
  Rent: [
    "What are my rights if the landlord doesn't return my deposit?",
    "Can I be evicted without notice?",
    "Is this lock-in period enforceable?",
  ],
  Sale: [
    "What happens if the property has hidden encumbrances?",
    "Is RERA registration required?",
    "What are my remedies for delayed possession?",
  ],
  Partnership: [
    "What happens if a partner wants to leave?",
    "Is this partnership deed legally valid without registration?",
    "How are profits and losses distributed?",
  ],
  Generic: [
    "What are the biggest risks in this contract?",
    "Is this contract enforceable under Indian law?",
    "What should I negotiate before signing?",
  ],
};

function getSuggestedQuestions(contractType) {
  if (!contractType) return SUGGESTED_QUESTIONS.Generic;
  const type = contractType.toLowerCase();
  if (type.includes('rent') || type.includes('lease') || type.includes('tenancy')) {
    return SUGGESTED_QUESTIONS.Rent;
  }
  if (type.includes('sale') || type.includes('purchase') || type.includes('property')) {
    return SUGGESTED_QUESTIONS.Sale;
  }
  if (type.includes('partnership') || type.includes('joint venture')) {
    return SUGGESTED_QUESTIONS.Partnership;
  }
  return SUGGESTED_QUESTIONS.Generic;
}

// Collapsible source references component
function SourceReferences({ sources }) {
  const [expanded, setExpanded] = useState(false);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-1.5 text-xs text-gray-400 hover:text-gray-300 transition-colors group"
      >
        {expanded ? (
          <ChevronUp className="w-3.5 h-3.5 group-hover:text-gray-200" />
        ) : (
          <ChevronDown className="w-3.5 h-3.5 group-hover:text-gray-200" />
        )}
        <span className="font-medium">
          {expanded ? 'Hide' : 'Show'} source clauses ({sources.length})
        </span>
      </button>
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25, ease: 'easeInOut' }}
            className="overflow-hidden"
          >
            <div className="mt-2 space-y-2 border-l-2 border-gray-700 pl-3">
              {sources.map((source, index) => (
                <div
                  key={index}
                  className="bg-gray-900/60 rounded-lg p-3 text-xs text-gray-400 leading-relaxed"
                >
                  <span className="text-gray-500 font-mono mr-1.5">[{index + 1}]</span>
                  {source}
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default function ChatPage() {
  const navigate = useNavigate();
  const { analysisId, results } = useResults();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const contractType = results?.contract_type || '';
  const suggestedQuestions = getSuggestedQuestions(contractType);

  // Redirect to home if no analysisId
  useEffect(() => {
    if (!analysisId) {
      navigate('/');
    }
  }, [analysisId, navigate]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSend = async (questionText) => {
    const question = (questionText || input).trim();
    if (!question || loading) return;

    setInput('');
    setError(null);

    // Add user message
    const userMessage = { id: Date.now(), role: 'user', content: question };
    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, analysis_id: analysisId }),
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();

      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.answer,
        sources: data.sources || [],
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (err) {
      console.error('Chat error:', err);
      setError('Failed to get a response. Please try again.');
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content:
          'I apologize, but I encountered an error processing your question. This might be because the AI service is temporarily unavailable. Please try again in a moment.',
        sources: [],
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleSuggestedQuestion = (question) => {
    handleSend(question);
  };

  if (!analysisId) return null;

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] max-w-4xl mx-auto">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="flex items-center gap-4 px-4 py-4 border-b border-gray-800"
      >
        <button
          onClick={() => navigate('/results')}
          className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors text-sm shrink-0"
        >
          <ArrowLeft className="w-4 h-4" />
          <span className="hidden sm:inline">Back to Results</span>
        </button>
        <div className="flex items-center gap-3 flex-1 min-w-0">
          <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-blue-500/20 to-purple-500/20 border border-blue-500/20 shrink-0">
            <MessageSquare className="w-4.5 h-4.5 text-blue-400" />
          </div>
          <div className="min-w-0">
            <h1 className="text-base font-semibold text-gray-100 leading-tight">
              Ask about your contract
            </h1>
            <p className="text-xs text-gray-500 truncate">
              {contractType ? `${contractType} contract` : 'RAG-powered Q&A'}
              {results?.filename && (
                <span className="ml-1.5">· {results.filename}</span>
              )}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-gray-500 shrink-0">
          <Sparkles className="w-3.5 h-3.5 text-blue-400" />
          <span className="hidden sm:inline">AI-Powered</span>
        </div>
      </motion.div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-1">
        {/* Empty state with suggested questions */}
        {messages.length === 0 && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.1 }}
            className="flex flex-col items-center justify-center h-full text-center pb-8"
          >
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-gray-700/50 flex items-center justify-center mb-5">
              <Bot className="w-8 h-8 text-blue-400/70" />
            </div>
            <h2 className="text-lg font-semibold text-gray-200 mb-2">
              What would you like to know?
            </h2>
            <p className="text-sm text-gray-500 mb-8 max-w-md">
              Ask anything about your analyzed contract. I'll reference specific clauses and Indian law to give you clear answers.
            </p>

            {/* Suggested Questions */}
            <div className="w-full max-w-lg space-y-2.5">
              <p className="text-[11px] text-gray-500 uppercase tracking-wider font-medium mb-3">
                Suggested questions
              </p>
              {suggestedQuestions.map((question, index) => (
                <motion.button
                  key={index}
                  initial={{ opacity: 0, x: -12 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.3, delay: 0.15 + index * 0.08 }}
                  onClick={() => handleSuggestedQuestion(question)}
                  className="w-full text-left px-4 py-3 bg-gray-800/60 hover:bg-gray-800 border border-gray-700/50 hover:border-gray-600 rounded-xl text-sm text-gray-300 hover:text-gray-100 transition-all duration-200 group flex items-center gap-3"
                >
                  <Sparkles className="w-3.5 h-3.5 text-blue-400/60 group-hover:text-blue-400 transition-colors shrink-0" />
                  <span>{question}</span>
                </motion.button>
              ))}
            </div>
          </motion.div>
        )}

        {/* Conversation Messages */}
        <AnimatePresence initial={false}>
          {messages.map((message, index) => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 12, scale: 0.98 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.3, ease: 'easeOut' }}
              className={`flex gap-3 mb-4 ${
                message.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              {/* AI Avatar */}
              {message.role === 'assistant' && (
                <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-gray-800 border border-gray-700 flex items-center justify-center mt-1">
                  <Bot className="w-4 h-4 text-blue-400" />
                </div>
              )}

              {/* Message Bubble */}
              <div
                className={`max-w-[80%] sm:max-w-[70%] rounded-2xl px-4 py-3 ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white rounded-br-md'
                    : message.isError
                    ? 'bg-gray-800 border border-red-500/20 text-gray-200 rounded-bl-md'
                    : 'bg-gray-800 text-gray-200 rounded-bl-md'
                }`}
              >
                {/* User message */}
                {message.role === 'user' && (
                  <div className="flex items-start gap-2">
                    <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
                    <User className="w-4 h-4 text-blue-200/60 shrink-0 mt-0.5" />
                  </div>
                )}

                {/* AI message */}
                {message.role === 'assistant' && (
                  <div>
                    <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
                    {message.sources && message.sources.length > 0 && (
                      <SourceReferences sources={message.sources} />
                    )}
                  </div>
                )}
              </div>

              {/* User Avatar */}
              {message.role === 'user' && (
                <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-blue-600/20 border border-blue-500/30 flex items-center justify-center mt-1">
                  <User className="w-4 h-4 text-blue-300" />
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>

        {/* Loading indicator */}
        {loading && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex gap-3 mb-4"
          >
            <div className="flex-shrink-0 w-8 h-8 rounded-lg bg-gray-800 border border-gray-700 flex items-center justify-center mt-1">
              <Bot className="w-4 h-4 text-blue-400" />
            </div>
            <div className="bg-gray-800 rounded-2xl rounded-bl-md px-4 py-3 max-w-[70%]">
              <div className="flex items-center gap-2.5">
                <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
                <span className="text-sm text-gray-400">Analyzing your contract...</span>
              </div>
              <div className="mt-2 flex gap-1">
                <span className="w-1.5 h-1.5 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-1.5 h-1.5 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-1.5 h-1.5 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </motion.div>
        )}

        {/* Error banner */}
        {error && !loading && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-4 bg-red-900/20 border border-red-700/30 rounded-xl px-4 py-3 text-sm text-red-300 flex items-center gap-2"
          >
            <span className="shrink-0">⚠️</span>
            {error}
          </motion.div>
        )}

        {/* Suggested questions below conversation (shown after first message) */}
        {messages.length > 0 && !loading && (
          <div className="pt-2 pb-2">
            <div className="flex flex-wrap gap-2">
              {suggestedQuestions
                .filter((q) => !messages.some((m) => m.content === q))
                .slice(0, 2)
                .map((question, index) => (
                  <motion.button
                    key={index}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.2 }}
                    onClick={() => handleSuggestedQuestion(question)}
                    className="text-xs px-3 py-1.5 bg-gray-800/50 hover:bg-gray-800 border border-gray-700/40 hover:border-gray-600 rounded-full text-gray-400 hover:text-gray-200 transition-all duration-200 flex items-center gap-1.5"
                  >
                    <Sparkles className="w-3 h-3 text-blue-400/50" />
                    {question}
                  </motion.button>
                ))}
            </div>
          </div>
        )}

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-800 bg-gray-950/80 backdrop-blur-sm px-4 py-3">
        <div className="flex items-end gap-3 max-w-4xl mx-auto">
          <div className="flex-1 relative">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question about your contract..."
              rows={1}
              disabled={loading}
              className="w-full bg-gray-800 border border-gray-700 focus:border-blue-500/50 focus:ring-1 focus:ring-blue-500/20 rounded-xl px-4 py-3 pr-12 text-sm text-gray-100 placeholder-gray-500 resize-none transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed max-h-32 overflow-y-auto"
              style={{ minHeight: '46px' }}
              onInput={(e) => {
                e.target.style.height = '46px';
                e.target.style.height = Math.min(e.target.scrollHeight, 128) + 'px';
              }}
            />
          </div>
          <motion.button
            whileHover={{ scale: 1.04 }}
            whileTap={{ scale: 0.96 }}
            onClick={() => handleSend()}
            disabled={!input.trim() || loading}
            className="flex items-center justify-center w-11 h-11 bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-xl text-white transition-colors duration-200 shrink-0 shadow-lg shadow-blue-500/20 disabled:shadow-none"
          >
            {loading ? (
              <Loader2 className="w-4.5 h-4.5 animate-spin" />
            ) : (
              <Send className="w-4.5 h-4.5" />
            )}
          </motion.button>
        </div>
        <p className="text-[10px] text-gray-600 mt-2 text-center">
          AI responses are based on your contract analysis. Always verify with a legal professional.
        </p>
      </div>
    </div>
  );
}
