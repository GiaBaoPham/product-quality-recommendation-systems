import { CheckCircle, Loader2, Circle, AlertCircle } from 'lucide-react';

export function ProcessingStatus({ progress, status, error, onRetry }) {
  const steps = [
    { key: 'step1_clean', label: 'Làm sạch dữ liệu', detail: progress?.rows_after_clean ? `${progress.rows_after_clean} dòng` : null },
    { key: 'step2_filter', label: 'Phân loại SVM', detail: progress?.rows_after_filter ? `${progress.rows_after_filter} dòng` : null },
    { key: 'step3_sentiment', label: 'Phân tích cảm xúc', detail: progress?.sentiment_distribution ? 'Hoàn tất' : null },
    { key: 'step4_recommend', label: 'Tạo khuyến nghị', detail: null },
  ];

  if (status === 'error') {
     return (
        <div className="max-w-xl mx-auto mt-12 bg-white rounded-2xl shadow-xl p-8 text-center">
            <div className="w-16 h-16 bg-red-50 rounded-full flex items-center justify-center mx-auto mb-4">
                <AlertCircle className="w-8 h-8 text-red-500" />
            </div>
            <h3 className="text-xl font-bold text-red-900 mb-2">Đã xảy ra lỗi</h3>
            <p className="text-red-600 mb-6">{error || 'Quy trình xử lý gặp sự cố.'}</p>
            <button
                onClick={onRetry}
                 className="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
            >
                Thử lại
            </button>
        </div>
     )
  }

  return (
    <div className="max-w-xl mx-auto mt-12">
        <div className="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8">
            <div className="text-center mb-8">
                <div className="w-16 h-16 bg-indigo-50 rounded-full flex items-center justify-center mx-auto mb-4 relative">
                   <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
                   <div className="absolute inset-0 rounded-full border-4 border-indigo-100 border-t-transparent animate-spin opacity-50"></div>
                </div>
                <h3 className="text-xl font-bold text-slate-900 mb-1">
                    Đang xử lý dữ liệu...
                </h3>
                <p className="text-slate-500 text-sm">
                    {progress?.current_step || 'Khởi động pipeline...'}
                </p>
            </div>

            <div className="space-y-4 relative before:absolute before:inset-0 before:ml-[1.4rem] before:-translate-x-px before:h-full before:w-0.5 before:bg-slate-100 before:z-0">
                {steps.map((step, index) => {
                    const stepStatus = progress?.progress?.[step.key] || 'pending';
                    const isCompleted = stepStatus === 'completed';
                    const isRunning = stepStatus === 'running';
                    
                    return (
                        <div key={index} className="relative z-10 flex items-center gap-4 bg-white p-2 rounded-lg transition-all duration-500">
                             <div className="flex-shrink-0">
                                {isCompleted ? (
                                    <div className="w-10 h-10 bg-green-50 rounded-full flex items-center justify-center border-2 border-green-200 transition-colors duration-500">
                                        <CheckCircle className="w-5 h-5 text-green-600" />
                                    </div>
                                ) : isRunning ? (
                                    <div className="w-10 h-10 bg-indigo-50 rounded-full flex items-center justify-center border-2 border-indigo-200 transition-colors duration-500">
                                        <Loader2 className="w-5 h-5 text-indigo-600 animate-spin" />
                                    </div>
                                ) : (
                                    <div className="w-10 h-10 bg-slate-50 rounded-full flex items-center justify-center border-2 border-slate-100">
                                        <Circle className="w-5 h-5 text-slate-300" />
                                    </div>
                                )}
                             </div>
                             
                             <div className="flex-1 min-w-0">
                                <div className="flex items-center justify-between">
                                    <p className={`font-semibold ${isCompleted ? 'text-slate-800' : isRunning ? 'text-indigo-700' : 'text-slate-400'}`}>
                                        {step.label}
                                    </p>
                                    {isCompleted && step.detail && (
                                        <span className="text-xs font-medium px-2 py-0.5 bg-green-100 text-green-700 rounded-full animate-fade-in">
                                            {step.detail}
                                        </span>
                                    )}
                                </div>
                             </div>
                        </div>
                    );
                })}
            </div>
        </div>
    </div>
  );
}
