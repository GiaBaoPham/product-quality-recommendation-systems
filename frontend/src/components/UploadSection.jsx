import { Upload, FileText, X, AlertCircle } from 'lucide-react';

export function UploadSection({ file, onFileChange, onUpload, error, onClear }) {
  return (
    <div className="max-w-2xl mx-auto mt-12 px-4">
      <div className="text-center mb-10">
        <h2 className="text-3xl font-bold text-slate-900 mb-4">
          Phân tích chất lượng sản phẩm
        </h2>
        <p className="text-slate-600 max-w-lg mx-auto leading-relaxed">
          Upload file dữ liệu phản hồi khách hàng (CSV) để nhận phân tích chi tiết và đề xuất cải thiện thực tế từ AI.
        </p>
      </div>

      <div className="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 overflow-hidden">
        <div className="p-8">
          {!file ? (
            <div className="relative group">
              <div className="absolute -inset-1 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl opacity-20 group-hover:opacity-40 blur transition duration-500" />
              <div className="relative border-2 border-dashed border-slate-300 rounded-xl p-10 text-center hover:border-indigo-400 hover:bg-slate-50/50 transition duration-300 bg-white">
                <div className="w-16 h-16 bg-indigo-50 rounded-full flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition duration-300">
                  <Upload className="w-8 h-8 text-indigo-600" />
                </div>
                
                <h3 className="text-lg font-semibold text-slate-900 mb-2">
                  Kéo thả file CSV vào đây
                </h3>
                <p className="text-slate-500 text-sm mb-6">
                  hoặc chọn file từ máy tính của bạn
                </p>

                <input
                  type="file"
                  accept=".csv"
                  onChange={onFileChange}
                  className="hidden"
                  id="file-upload"
                />
                
                <label
                  htmlFor="file-upload"
                  className="inline-flex items-center justify-center px-6 py-2.5 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 focus:ring-4 focus:ring-indigo-200 transition-all cursor-pointer shadow-lg shadow-indigo-200"
                >
                  <FileText className="w-4 h-4 mr-2" />
                  Chọn File CSV
                </label>

                <div className="mt-6 pt-6 border-t border-slate-100">
                  <p className="text-xs text-slate-400 font-medium uppercase tracking-wider mb-2">
                    Yêu cầu định dạng
                  </p>
                  <code className="px-2 py-1 bg-slate-100 text-slate-600 rounded text-xs">
                    comment, rating, product_id, product_name
                  </code>
                </div>
              </div>
            </div>
          ) : (
            <div className="space-y-6">
              <div className="flex items-center p-4 bg-indigo-50 border border-indigo-100 rounded-xl">
                <div className="p-3 bg-white rounded-lg shadow-sm">
                  <FileText className="w-6 h-6 text-indigo-600" />
                </div>
                <div className="ml-4 flex-1 overflow-hidden">
                  <p className="text-sm font-medium text-indigo-900 truncate">
                    {file.name}
                  </p>
                  <p className="text-xs text-indigo-600 mt-0.5">
                    {(file.size / 1024).toFixed(2)} KB
                  </p>
                </div>
                <button 
                  onClick={onClear}
                  className="p-2 hover:bg-indigo-100 rounded-lg text-indigo-400 hover:text-indigo-700 transition"
                  title="Remove file"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {error && (
                <div className="flex items-center gap-3 p-4 bg-red-50 text-red-700 rounded-xl border border-red-100 text-sm">
                  <AlertCircle className="w-5 h-5 flex-shrink-0" />
                  <p>{error}</p>
                </div>
              )}

              <button
                onClick={onUpload}
                className="w-full py-3.5 bg-indigo-600 text-white rounded-xl font-semibold shadow-lg shadow-indigo-200 hover:bg-indigo-700 hover:shadow-indigo-300 hover:-translate-y-0.5 active:translate-y-0 transition-all duration-200 flex items-center justify-center gap-2"
              >
                <span>Bắt đầu phân tích</span>
                <span className="text-indigo-200">→</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
