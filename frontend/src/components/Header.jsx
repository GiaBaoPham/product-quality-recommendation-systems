import { Package, Sparkles } from 'lucide-react';

export function Header() {
  return (
    <div className="bg-white border-b border-slate-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center gap-3">
            <div className="bg-indigo-600 p-2 rounded-lg">
              <Package className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-900 leading-none">
                QualityAI
              </h1>
              <p className="text-xs text-slate-500 font-medium mt-0.5">
                Product Improvement System
              </p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center gap-2 px-3 py-1.5 bg-indigo-50 text-indigo-700 rounded-full text-xs font-medium border border-indigo-100">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Powered by PhoBERT & Coze AI</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
