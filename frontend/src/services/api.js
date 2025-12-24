const API_BASE = 'http://localhost:8000/api';

export const api = {
  uploadFile: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Upload failed');
    }

    return await response.json();
  },

  checkStatus: async (jobId) => {
    const response = await fetch(`${API_BASE}/status/${jobId}`);
    if (!response.ok) throw new Error('Failed to fetch status');
    return await response.json();
  },

  getResults: async (jobId) => {
    const response = await fetch(`${API_BASE}/results/${jobId}`);
    if (!response.ok) throw new Error('Failed to fetch results');
    return await response.json();
  }
};
