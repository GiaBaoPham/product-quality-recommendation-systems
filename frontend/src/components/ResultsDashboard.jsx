import { BarChart3, Download, RefreshCw, ThumbsUp, ThumbsDown, MessageSquare, TrendingUp, Filter } from 'lucide-react';
import { ProductCard } from './ProductCard';

export function ResultsDashboard({ results, onDownload, onReset }) {
  if (!results) return null;

  const stats = [
    { label: 'Sản phẩm phân tích', value: results.summary?.total_products || 0, icon: BarChart3, color: 'blue', bg: 'bg-blue-500' },
    { label: 'Tổng phản hồi', value: results.summary?.total_reviews_processed || 0, icon: MessageSquare, color: 'indigo', bg: 'bg-indigo-500' },
    { label: 'Tích cực', value: results.summary?.sentiment_distribution?.positive || 0, icon: ThumbsUp, color: 'emerald', bg: 'bg-emerald-500' },
    { label: 'Tiêu cực', value: results.summary?.sentiment_distribution?.negative || 0, icon: ThumbsDown, color: 'rose', bg: 'bg-rose-500' },
  ];

  return (
    <div className="max-w-[1600px] mx-auto space-y-10 animate-fade-in-up pb-20">
      
      {/* Header Actions */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6 pb-6 border-b border-slate-200">
        <div>
           <div className="flex items-center gap-3 mb-2">
              <div className="p-2 bg-indigo-600 rounded-lg shadow-lg shadow-indigo-200">
                  <TrendingUp className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-slate-900 tracking-tight">Kết quả phân tích</h2>
           </div>
           <p className="text-slate-500 text-lg">Tổng quan hiệu suất và đề xuất cải thiện chất lượng sản phẩm</p>
        </div>
        <div className="flex gap-3">
           <button
             onClick={onReset}
             className="flex items-center gap-2 px-5 py-2.5 bg-white text-slate-700 border border-slate-200 rounded-xl hover:bg-slate-50 hover:border-slate-300 transition shadow-sm font-semibold"
           >
             <RefreshCw className="w-4 h-4" />
             Thử lại
           </button>
           <button
             onClick={() => onDownload()}
             className="flex items-center gap-2 px-5 py-2.5 bg-slate-900 text-white rounded-xl hover:bg-slate-800 transition shadow-lg shadow-slate-200 font-semibold"
           >
             <Download className="w-4 h-4" />
             Xuất báo cáo
           </button>
        </div>
      </div>

      {/* Summary Stats Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
         {stats.map((stat, idx) => (
             <div key={idx} className="bg-white p-6 rounded-2xl border border-slate-100 shadow-[0_4px_20px_-4px_rgba(0,0,0,0.05)] hover:shadow-lg transition-all duration-300 group overflow-hidden relative">
                <div className={`absolute top-0 right-0 w-24 h-24 -mr-6 -mt-6 rounded-full opacity-10 ${stat.bg} group-hover:scale-110 transition-transform duration-500`}></div>
                
                <div className="relative">
                    <div className="flex items-center gap-3 mb-4">
                        <div className={`p-2.5 rounded-xl ${stat.bg} bg-opacity-10 text-${stat.color}-600`}>
                            <stat.icon className="w-5 h-5" />
                        </div>
                        <span className="text-sm font-medium text-slate-500 uppercase tracking-wide">
                            {stat.label}
                        </span>
                    </div>
                    <div>
                        <p className="text-4xl font-extrabold text-slate-900 tracking-tight">
                            {stat.value.toLocaleString()}
                        </p>
                    </div>
                </div>
             </div>
         ))}
      </div>

      {/* Product List */}
      <div>
         <div className="flex items-center justify-between mb-8">
             <h3 className="text-xl font-bold text-slate-800 flex items-center gap-3">
                <span className="w-1.5 h-6 bg-indigo-600 rounded-full"></span>
                Chi tiết từng sản phẩm
             </h3>
             
             {/* Simple visual filter placeholder */}
             <button className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-slate-600 bg-white border border-slate-200 rounded-lg hover:bg-slate-50">
                <Filter className="w-4 h-4" />
                Lọc kết quả
             </button>
         </div>
         
         <div className="grid grid-cols-1 gap-8">
            {Object.entries(results.products || {}).map(([productId, data]) => (
                <ProductCard 
                   key={productId} 
                   product={{...data, product_id: productId}}
                   onDownload={onDownload}
                />
            ))}
         </div>
      </div>
    </div>
  );
}
