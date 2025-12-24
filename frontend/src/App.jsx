import { useState } from 'react';
import { api } from './services/api';
import { Header } from './components/Header';
import { UploadSection } from './components/UploadSection';
import { ProcessingStatus } from './components/ProcessingStatus';
import { ResultsDashboard } from './components/ResultsDashboard';

function App() {
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [status, setStatus] = useState('idle'); // idle, uploading, processing, completed, error
  const [progress, setProgress] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  // File Selection
  const handleFileChange = (e) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      if (selectedFile.name.endsWith('.csv')) {
        setFile(selectedFile);
        setError(null);
      } else {
        setError('Vui lòng chọn file CSV');
        setFile(null);
      }
    }
  };

  const handleClearFile = () => {
    setFile(null);
    setError(null);
  };

  // Upload Logic
  const handleUpload = async () => {
    if (!file) return;

    setStatus('uploading');
    setError(null);

    try {
      const data = await api.uploadFile(file);
      setJobId(data.job_id);
      setStatus('processing');
      pollStatus(data.job_id);
    } catch (err) {
      setError(err.message);
      setStatus('error'); // Changed back to error state to show in UploadSection or Status
    }
  };

  // Polling Logic
  const pollStatus = (id) => {
    const pollInterval = setInterval(async () => {
      try {
        const data = await api.checkStatus(id);
        setProgress(data);

        if (data.status === 'completed') {
          clearInterval(pollInterval);
          setStatus('completed');
          fetchResults(id);
        } else if (data.status === 'failed') {
          clearInterval(pollInterval);
          setStatus('error');
          setError(data.error || 'Processing failed');
        }
      } catch (err) {
        console.error('Poll error:', err);
      }
    }, 2000);

    // Timeout after 10 minutes
    setTimeout(() => clearInterval(pollInterval), 600000);
  };

  const fetchResults = async (id) => {
    try {
      const data = await api.getResults(id);
      setResults(data);
    } catch (err) {
      setError('Failed to load results: ' + err.message);
      setStatus('error');
    }
  };

  // Download Logic
  const downloadJSON = (productId) => {
    let data, filename;
    
    if (productId && results.products[productId]) {
      data = results.products[productId];
      filename = `recommendations_${productId}.json`;
    } else {
      data = results;
      filename = `all_recommendations_${jobId}.json`;
    }
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleReset = () => {
    setStatus('idle');
    setFile(null);
    setJobId(null);
    setProgress(null);
    setResults(null);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900 selection:bg-indigo-100 selection:text-indigo-900">
      <Header />

      <main className="container mx-auto px-4 pb-20 pt-8">
        {status === 'idle' && (
          <UploadSection 
            file={file} 
            onFileChange={handleFileChange} 
            onUpload={handleUpload}
            error={error}
            onClear={handleClearFile}
          />
        )}

        {(status === 'uploading' || status === 'processing' || (status === 'error' && !file)) && (
           // Note: simple error handling here, usually 'error' during upload would fall back to idle or stay in processing state
           <ProcessingStatus 
             progress={progress} 
             status={status} 
             error={error} 
             onRetry={handleReset}
           />
        )}

        {status === 'completed' && results && (
          <ResultsDashboard 
            results={results} 
            onDownload={downloadJSON}
            onReset={handleReset}
          />
        )}
      </main>
    </div>
  );
}

export default App;
