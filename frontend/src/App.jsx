import { useState } from 'react';
import { Upload, FileText, Package, TrendingUp, AlertCircle, CheckCircle, Loader, Download, BarChart } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [status, setStatus] = useState('idle');
  const [progress, setProgress] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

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

  const handleUpload = async () => {
    if (!file) return;

    setStatus('uploading');
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE}/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Upload failed');
      }

      const data = await response.json();
      setJobId(data.job_id);
      setStatus('processing');
      
      pollStatus(data.job_id);

    } catch (err) {
      setError(err.message);
      setStatus('error');
    }
  };

  const pollStatus = async (id) => {
    const pollInterval = setInterval(async () => {
      try {
        const response = await fetch(`${API_BASE}/status/${id}`);
        
        if (!response.ok) throw new Error('Failed to fetch status');
        
        const data = await response.json();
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

    setTimeout(() => clearInterval(pollInterval), 600000);
  };

  const fetchResults = async (id) => {
    try {
      const response = await fetch(`${API_BASE}/results/${id}`);
      
      if (!response.ok) throw new Error('Failed to fetch results');
      
      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError('Failed to load results: ' + err.message);
    }
  };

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
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 p-4 sm:p-8">
      <div className="max-w-6xl mx-auto">
        
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Package className="w-12 h-12 text-indigo-600" />
            <h1 className="text-3xl sm:text-4xl font-bold text-gray-800">
              Product Recommendation System
            </h1>
          </div>
          <p className="text-gray-600 text-sm sm:text-base">
            Upload CSV với đánh giá sản phẩm → Nhận khuyến nghị nâng cấp dựa trên AI
          </p>
        </div>

        {/* Upload Section */}
        {status === 'idle' && (
          <div className="bg-white rounded-xl shadow-xl p-6 sm:p-8">
            <div className="border-2 border-dashed border-indigo-300 rounded-lg p-8 sm:p-12 text-center hover:border-indigo-400 transition">
              <Upload className="w-16 h-16 text-indigo-400 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-700 mb-2">
                Upload File CSV
              </h3>
              <p className="text-gray-500 mb-6 text-sm">
                File cần có: <span className="font-mono text-indigo-600">comment, rating, product_id, product_name</span>
              </p>
              
              <input
                type="file"
                accept=".csv"
                onChange={handleFileChange}
                className="hidden"
                id="file-upload"
              />
              
              <label
                htmlFor="file-upload"
                className="inline-flex items-center gap-2 px-6 py-3 bg-indigo-600 text-white rounded-lg cursor-pointer hover:bg-indigo-700 transition font-medium"
              >
                <FileText className="w-5 h-5" />
                Chọn file CSV
              </label>

              {file && (
                <div className="mt-6 p-4 bg-indigo-50 rounded-lg border border-indigo-200">
                  <div className="flex items-center justify-center gap-2 mb-3">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <p className="text-indigo-700 font-medium">{file.name}</p>
                  </div>
                  <p className="text-sm text-gray-600 mb-4">
                    Size: {(file.size / 1024).toFixed(2)} KB
                  </p>
                  <button
                    onClick={handleUpload}
                    className="px-8 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition font-semibold shadow-md hover:shadow-lg"
                  >
                    🚀 Bắt đầu phân tích
                  </button>
                </div>
              )}
            </div>

            <div className="mt-6 p-4 bg-gray-50 rounded-lg text-left">
              <p className="text-sm font-semibold text-gray-700 mb-2">📄 Format CSV mẫu:</p>
              <pre className="text-xs bg-white p-3 rounded border overflow-x-auto">
{`comment,rating,product_id,product_name
"Sản phẩm tốt",5,P001,"Điện thoại ABC"
"Pin yếu",3,P001,"Điện thoại ABC"`}
              </pre>
            </div>
          </div>
        )}

        {/* Processing Status */}
        {(status === 'uploading' || status === 'processing') && (
          <div className="bg-white rounded-xl shadow-xl p-8">
            <div className="text-center">
              <Loader className="w-16 h-16 text-indigo-600 mx-auto mb-4 animate-spin" />
              <h3 className="text-2xl font-semibold text-gray-800 mb-2">
                {status === 'uploading' ? '📤 Đang tải file...' : '⚙️ Đang xử lý dữ liệu...'}
              </h3>
              
              {progress && (
                <>
                  <p className="text-gray-600 mb-6">{progress.current_step}</p>
                  
                  <div className="max-w-md mx-auto space-y-3 text-left">
                    <ProcessStep 
                      label="1. Data Cleaning" 
                      status={progress.progress?.step1_clean || 'pending'}
                      detail={progress.rows_after_clean ? `${progress.rows_after_clean} rows` : null}
                    />
                    <ProcessStep 
                      label="2. SVM Filtering" 
                      status={progress.progress?.step2_filter || 'pending'}
                      detail={progress.rows_after_filter ? `${progress.rows_after_filter} relevant` : null}
                    />
                    <ProcessStep 
                      label="3. Sentiment Analysis" 
                      status={progress.progress?.step3_sentiment || 'pending'}
                      detail={progress.sentiment_distribution ? 
                        `${Object.values(progress.sentiment_distribution).reduce((a, b) => a + b, 0)} analyzed` : null}
                    />
                    <ProcessStep 
                      label="4. Generate Recommendations" 
                      status={progress.progress?.step4_recommend || 'pending'}
                    />
                  </div>
                </>
              )}
            </div>
          </div>
        )}

        {/* Results */}
        {status === 'completed' && results && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-xl p-6">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
                  <BarChart className="w-6 h-6 text-indigo-600" />
                  Tổng quan kết quả
                </h2>
                <button
                  onClick={() => downloadJSON()}
                  className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition text-sm"
                >
                  <Download className="w-4 h-4" />
                  Tải tất cả
                </button>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <StatCard 
                  label="Sản phẩm" 
                  value={results.summary?.total_products || 0}
                  color="blue"
                />
                <StatCard 
                  label="Đánh giá" 
                  value={results.summary?.total_reviews_processed || 0}
                  color="green"
                />
                <StatCard 
                  label="Tích cực" 
                  value={results.summary?.sentiment_distribution?.positive || 0}
                  color="emerald"
                />
                <StatCard 
                  label="Tiêu cực" 
                  value={results.summary?.sentiment_distribution?.negative || 0}
                  color="red"
                />
              </div>
            </div>

            {Object.entries(results.products || {}).map(([productId, data]) => (
              <div key={productId} className="bg-white rounded-xl shadow-xl p-6 hover:shadow-2xl transition">
                <div className="flex flex-col sm:flex-row justify-between items-start gap-4 mb-6 pb-4 border-b">
                  <div>
                    <h3 className="text-xl font-bold text-gray-800 mb-1">
                      {data.product_name || `Product ${productId}`}
                    </h3>
                    <p className="text-sm text-gray-500">ID: {productId}</p>
                    <div className="flex gap-4 mt-2">
                      <span className="text-sm">
                        <span className="font-semibold text-indigo-600">{data.total_reviews}</span> reviews
                      </span>
                      <span className="text-sm">
                        <span className="font-semibold text-amber-600">{data.avg_rating}/5</span> ⭐
                      </span>
                    </div>
                  </div>
                  <button
                    onClick={() => downloadJSON(productId)}
                    className="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition text-sm"
                  >
                    <Download className="w-4 h-4" />
                    JSON
                  </button>
                </div>

                {data.sentiment_distribution && (
                  <div className="mb-6">
                    <h4 className="font-semibold text-gray-700 mb-3 text-sm">Phân bố cảm xúc:</h4>
                    <div className="flex gap-2 flex-wrap">
                      {Object.entries(data.sentiment_distribution).map(([sentiment, count]) => (
                        <div
                          key={sentiment}
                          className={`px-3 py-1 rounded-full text-sm font-medium ${
                            sentiment === 'positive' ? 'bg-green-100 text-green-700' :
                            sentiment === 'negative' ? 'bg-red-100 text-red-700' :
                            'bg-gray-100 text-gray-700'
                          }`}
                        >
                          {sentiment}: {count}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {data.recommendations && data.recommendations.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-3 flex items-center gap-2">
                      <TrendingUp className="w-5 h-5 text-amber-600" />
                      Khuyến nghị nâng cấp:
                    </h4>
                    <div className="space-y-3">
                      {data.recommendations.map((rec, idx) => (
                        <div key={idx} className="flex gap-3 items-start p-3 bg-amber-50 border-l-4 border-amber-400 rounded">
                          <span className="font-bold text-amber-600 min-w-[24px]">{idx + 1}.</span>
                          <p className="text-gray-700 text-sm">{rec}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}

            <div className="text-center pt-4">
              <button
                onClick={handleReset}
                className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition font-medium"
              >
                ← Phân tích file mới
              </button>
            </div>
          </div>
        )}

        {/* Error State */}
        {status === 'error' && (
          <div className="bg-white rounded-xl shadow-xl p-8">
            <div className="text-center">
              <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
              <h3 className="text-2xl font-semibold text-red-700 mb-2">Có lỗi xảy ra</h3>
              <p className="text-red-600 mb-6">{error}</p>
              <button
                onClick={handleReset}
                className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition font-medium"
              >
                Thử lại
              </button>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

function ProcessStep({ label, status, detail }) {
  return (
    <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
      <div className="flex items-center gap-3">
        {status === 'completed' && <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0" />}
        {status === 'running' && <Loader className="w-5 h-5 text-indigo-600 animate-spin flex-shrink-0" />}
        {status === 'pending' && <div className="w-5 h-5 border-2 border-gray-300 rounded-full flex-shrink-0" />}
        {status === 'failed' && <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />}
        <span className={`text-sm ${status === 'completed' ? 'text-green-700 font-medium' : 'text-gray-600'}`}>
          {label}
        </span>
      </div>
      {detail && <span className="text-xs text-gray-500">{detail}</span>}
    </div>
  );
}

function StatCard({ label, value, color }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-700 border-blue-200',
    green: 'bg-green-50 text-green-700 border-green-200',
    emerald: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    red: 'bg-red-50 text-red-700 border-red-200',
  };

  return (
    <div className={`p-4 rounded-lg border ${colorClasses[color]}`}>
      <p className="text-xs font-medium opacity-75 mb-1">{label}</p>
      <p className="text-2xl font-bold">{value}</p>
    </div>
  );
}

export default App;
