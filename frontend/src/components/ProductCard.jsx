import { Download, AlertTriangle, ArrowUpRight, Star, TrendingUp, Info } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';

export function ProductCard({ product, onDownload }) {
  // Helpers
  const getRatingColor = (rating) => {
      if (rating >= 4.5) return 'text-emerald-700 bg-emerald-50 border-emerald-200';
      if (rating >= 3.5) return 'text-amber-700 bg-amber-50 border-amber-200';
      return 'text-rose-700 bg-rose-50 border-rose-200';
  };

  const totalSentiments = Object.values(product.sentiment_distribution || {}).reduce((a, b) => a + b, 0);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 shadow-sm hover:shadow-[0_8px_30px_rgb(0,0,0,0.04)] hover:border-indigo-100 transition-all duration-300 flex flex-col h-full">
      
      {/* Card Header */}
      <div className="p-6 pb-4 border-b border-slate-100">
         <div className="flex justify-between items-start gap-4">
            <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-2">
                   <div className="p-1.5 bg-indigo-50 rounded text-indigo-600">
                      <TrendingUp className="w-4 h-4" />
                   </div>
                   <span className="text-xs font-mono text-slate-400 uppercase tracking-wider">
                      ID: {product.product_id}
                   </span>
                </div>
                <h3 className="text-xl font-bold text-slate-800 leading-tight group-hover:text-indigo-600 transition-colors duration-200 line-clamp-2" title={product.product_name}>
                   {product.product_name}
                </h3>
            </div>
            
            <div className={`flex flex-col items-center justify-center w-20 h-20 rounded-2xl border-2 ${getRatingColor(product.avg_rating)}`}>
               <div className="flex items-center gap-0.5 mb-1">
                  <span className="text-2xl font-bold">{product.avg_rating}</span>
               </div>
               <div className="flex -space-x-0.5">
                 {[...Array(5)].map((_, i) => (
                    <Star key={i} className={`w-3 h-3 ${i < Math.round(product.avg_rating) ? 'fill-current' : 'text-slate-300 fill-slate-300 opacity-50'}`} />
                 ))}
               </div>
            </div>
         </div>
         
         <div className="mt-4 flex items-center gap-6 text-sm text-slate-500">
            <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-slate-400"></div>
                {product.total_reviews} reviews
            </div>
         </div>
      </div>

      {/* Sentiment Analysis Section - Donut Chart */}
      <div className="px-6 py-5 bg-slate-50/50">
         <div className="flex items-center justify-between mb-4">
             <h4 className="text-sm font-bold text-slate-700 uppercase tracking-wider">Phân tích cảm xúc</h4>
             <span className="text-xs font-medium text-slate-400 bg-slate-100 px-2 py-1 rounded-full">{product.total_reviews} mẫu</span>
         </div>
         
         <div className="flex flex-col sm:flex-row items-center gap-6">
             {/* Donut Chart */}
             <div className="relative w-40 h-40 flex-shrink-0">
                 <ResponsiveContainer width="100%" height="100%">
                     <PieChart>
                         <Pie
                             data={[
                                 { name: 'Tích cực', value: product.sentiment_distribution?.positive || 0, fill: '#22c55e' },
                                 { name: 'Trung lập', value: product.sentiment_distribution?.neutral || 0, fill: '#94a3b8' },
                                 { name: 'Tiêu cực', value: product.sentiment_distribution?.negative || 0, fill: '#ef4444' },
                             ]}
                             cx="50%"
                             cy="50%"
                             innerRadius={60}
                             outerRadius={80}
                             paddingAngle={2}
                             dataKey="value"
                             stroke="none"
                         >
                             <Cell key="pos" fill="#22c55e" />
                             <Cell key="neu" fill="#94a3b8" />
                             <Cell key="neg" fill="#ef4444" />
                         </Pie>
                         <Tooltip 
                             formatter={(value) => [`${value} mẫu`, '']}
                             contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                         />
                     </PieChart>
                 </ResponsiveContainer>
                 {/* Center Label */}
                 <div className="absolute inset-0 flex items-center justify-center flex-col pointer-events-none">
                     <div className="text-2xl font-bold text-slate-700">{product.total_reviews}</div>
                     <div className="text-[10px] uppercase text-slate-400 font-medium">Reviews</div>
                 </div>
             </div>

             {/* Legend */}
             <div className="flex-1 w-full grid grid-cols-1 gap-3">
                 <div className="flex items-center justify-between p-2 rounded-lg hover:bg-green-50 transition-colors cursor-default group">
                     <div className="flex items-center gap-2">
                         <div className="w-3 h-3 rounded-full bg-green-500 shadow-sm shadow-green-200"></div>
                         <span className="text-sm font-medium text-slate-600 group-hover:text-green-700 transition-colors">Tích cực</span>
                     </div>
                     <span className="font-bold text-slate-700">{product.sentiment_distribution?.positive || 0}</span>
                 </div>
                 <div className="flex items-center justify-between p-2 rounded-lg hover:bg-slate-50 transition-colors cursor-default group">
                     <div className="flex items-center gap-2">
                         <div className="w-3 h-3 rounded-full bg-slate-400 shadow-sm shadow-slate-200"></div>
                         <span className="text-sm font-medium text-slate-600 group-hover:text-slate-700 transition-colors">Trung lập</span>
                     </div>
                     <span className="font-bold text-slate-700">{product.sentiment_distribution?.neutral || 0}</span>
                 </div>
                 <div className="flex items-center justify-between p-2 rounded-lg hover:bg-red-50 transition-colors cursor-default group">
                     <div className="flex items-center gap-2">
                         <div className="w-3 h-3 rounded-full bg-red-500 shadow-sm shadow-red-200"></div>
                         <span className="text-sm font-medium text-slate-600 group-hover:text-red-700 transition-colors">Tiêu cực</span>
                     </div>
                     <span className="font-bold text-slate-700">{product.sentiment_distribution?.negative || 0}</span>
                 </div>
             </div>
         </div>
      </div>

      {/* Recommendations Section */}
      <div className="p-6 flex-1 flex flex-col">
         {product.recommendations && product.recommendations.length > 0 ? (
             <div className="bg-white rounded-xl border border-indigo-100 shadow-[0_2px_8px_rgba(99,102,241,0.05)] overflow-hidden flex-1">
                <div className="px-4 py-3 bg-indigo-50/50 border-b border-indigo-50 flex items-center gap-2">
                    <ArrowUpRight className="w-4 h-4 text-indigo-600" />
                    <h4 className="text-sm font-bold text-indigo-900">Chiến lược cải thiện</h4>
                </div>
                <ul className="divide-y divide-indigo-50/50">
                   {product.recommendations.map((rec, i) => {
                      const parts = rec.includes('||') ? rec.split('||') : [rec];
                      const problem = parts[0].trim();
                      const solution = parts.length > 1 ? parts[1].trim() : null;

                      return (
                        <li key={i} className="p-4 text-sm text-slate-700 hover:bg-slate-50 transition-colors">
                           <div className="flex gap-3 items-start">
                               <span className="flex-shrink-0 w-1.5 h-1.5 bg-rose-500 rounded-full mt-2"></span>
                               <div className="flex-1">
                                  <div className="font-medium text-slate-800 mb-2 leading-relaxed">
                                      <div dangerouslySetInnerHTML={{ 
                                          __html: problem.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') 
                                      }} />
                                  </div>
                                  
                                  {solution && (
                                     <div className="mt-2 bg-indigo-50 border border-indigo-100 rounded-lg p-3 relative">
                                        <div className="absolute top-3 left-0 w-1 h-full bg-indigo-500 rounded-r-sm hidden"></div>
                                        <div className="flex gap-2 items-start">
                                            <span className="text-indigo-600 font-bold text-xs uppercase mt-0.5 tracking-wide">Giải pháp:</span>
                                            <span className="text-slate-600 leading-relaxed">
                                                {solution.replace(/^(\*\*Giải pháp:\*\*|Giải pháp:)/i, '').trim()}
                                            </span>
                                        </div>
                                     </div>
                                  )}
                               </div>
                           </div>
                        </li>
                      );
                   })}
                </ul>
             </div>
         ) : (
             <div className="flex-1 flex flex-col items-center justify-center text-center p-6 bg-slate-50 rounded-xl border border-dashed border-slate-200 text-slate-400 text-sm min-h-[160px]">
                 <Info className="w-8 h-8 mb-2 opacity-50" />
                 Sản phẩm chưa có đủ dữ liệu để đề xuất
             </div>
         )}
      </div>
      
      {/* Footer */}
      <div className="px-6 py-4 bg-slate-50 border-t border-slate-100 flex justify-end rounded-b-2xl">
         <button 
           onClick={() => onDownload(product.product_id)}
           className="flex items-center gap-2 px-4 py-2 bg-white text-slate-700 text-sm font-medium border border-slate-200 rounded-lg hover:border-indigo-300 hover:text-indigo-600 hover:shadow-sm transition-all shadow-sm"
         >
            <Download className="w-4 h-4" />
            Tải chi tiết JSON
         </button>
      </div>
    </div>
  );
}
