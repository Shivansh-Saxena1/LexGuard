import React, { createContext, useContext, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import UploadPage from './pages/UploadPage';
import AnalyzingPage from './pages/AnalyzingPage';
import ResultsPage from './pages/ResultsPage';
import ChatPage from './pages/ChatPage';

// Results Context for sharing analysis data between pages
const ResultsContext = createContext(null);

export function useResults() {
  const context = useContext(ResultsContext);
  if (!context) {
    throw new Error('useResults must be used within ResultsProvider');
  }
  return context;
}

function ResultsProvider({ children }) {
  const [analysisId, setAnalysisId] = useState(null);
  const [results, setResults] = useState(null);
  const [filename, setFilename] = useState('');

  return (
    <ResultsContext.Provider value={{
      analysisId, setAnalysisId,
      results, setResults,
      filename, setFilename,
    }}>
      {children}
    </ResultsContext.Provider>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <ResultsProvider>
        <div className="min-h-screen bg-gray-950 text-gray-100">
          <Navbar />
          <main className="pt-16">
            <Routes>
              <Route path="/" element={<UploadPage />} />
              <Route path="/analyzing" element={<AnalyzingPage />} />
              <Route path="/results" element={<ResultsPage />} />
              <Route path="/chat" element={<ChatPage />} />
            </Routes>
          </main>
        </div>
      </ResultsProvider>
    </BrowserRouter>
  );
}
