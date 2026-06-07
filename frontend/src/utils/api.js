import axios from 'axios';
import toast from 'react-hot-toast';

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'Something went wrong. Please try again.';

    if (error.code === 'ECONNABORTED') {
      toast.error('Request timed out. The server is taking too long to respond.');
    } else if (error.response?.status === 413) {
      toast.error('File is too large. Please upload a file smaller than 50MB.');
    } else if (error.response?.status === 422) {
      toast.error('Invalid file format. Please upload a PDF, DOCX, or TXT file.');
    } else if (error.response?.status === 404) {
      toast.error('The requested resource was not found.');
    } else if (error.response?.status >= 500) {
      toast.error('Server error. Please try again later.');
    } else if (!error.response) {
      toast.error('Cannot connect to the server. Please check your internet connection.');
    } else {
      toast.error(message);
    }

    return Promise.reject(error);
  }
);

export async function uploadContract(formData) {
  const response = await api.post('/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    timeout: 180000,
  });
  return response.data;
}

export async function getAnalysis(id) {
  const response = await api.get(`/analysis/${id}`);
  return response.data;
}

export async function batchAnalyze(formData) {
  const response = await api.post('/analyze/batch', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    timeout: 300000,
  });
  return response.data;
}

export async function exportAnalysis(id, format = 'pdf') {
  const response = await api.get(`/analysis/${id}/export`, {
    params: { format },
    responseType: format === 'pdf' ? 'blob' : 'json',
  });

  if (format === 'pdf') {
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `lexguard-analysis-${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    return null;
  }

  const blob = new Blob([JSON.stringify(response.data, null, 2)], {
    type: format === 'csv' ? 'text/csv' : 'application/json',
  });
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `lexguard-analysis-${id}.${format}`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
  return null;
}

export async function compareContracts(id1, id2) {
  const response = await api.get('/compare', {
    params: { id1, id2 },
  });
  return response.data;
}

export async function sendChatMessage(analysisId, question) {
  const response = await api.post(`/chat/${analysisId}`, {
    question,
  });
  return response.data;
}

export async function getChatHistory(analysisId) {
  const response = await api.get(`/chat/${analysisId}/history`);
  return response.data;
}

export async function checkHealth() {
  try {
    const response = await api.get('/health', { timeout: 5000 });
    return response.data.status === 'healthy';
  } catch {
    return false;
  }
}

export default api;
