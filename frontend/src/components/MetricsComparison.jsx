import { useState } from 'react';

const METRIC_EXPLANATIONS = {
  RMSE: "Root Mean Square Error. It heavily penalizes large mistakes. If a model is usually off by $1 but occasionally off by $50, RMSE will skyrocket. Lower is better.",
  MAE: "Mean Absolute Error. The simple average of how many dollars the prediction was off by. If it says $5.00, it means the model is off by 5 bucks on average. Easy to explain.",
  MAPE: "Mean Absolute Percentage Error. Because a $5 error on a $150 stock is different than a $5 error on a $500 stock, this normalizes it to a percentage. 1.10% is extremely precise for stock data."
};

export default function MetricsComparison({ metrics, isDark }) {
  const [activeExplain, setActiveExplain] = useState(null);

  if (!metrics || metrics.length === 0) {
    return (
      <div className={`p-6 rounded-2xl shadow-sm border ${isDark ? 'bg-[#111111] border-gray-800' : 'bg-white border-gray-200'}`}>
        <h2 className={`text-xl font-bold tracking-tight mb-4 ${isDark ? 'text-gray-100' : 'text-gray-900'}`}>02. Faculties</h2>
        <p className="text-gray-400 font-mono text-sm">No benchmark data loaded.</p>
      </div>
    );
  }

  return (
    <div className={`p-6 rounded-2xl shadow-sm border transition-colors ${isDark ? 'bg-[#111111] border-gray-800' : 'bg-white border-gray-200'}`}>
      <div className="flex justify-between items-end mb-6">
        <div>
          <h2 className={`text-xl font-bold tracking-tight ${isDark ? 'text-gray-100' : 'text-gray-900'}`}>02. Faculties</h2>
          <p className={`text-sm mt-1 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Benchmark Metrics (Click to inspect)</p>
        </div>
      </div>
      
      {/* Tooltip display box for interactive learning */}
      {activeExplain && (
        <div className={`mb-6 p-4 rounded-xl border text-sm animate-in fade-in zoom-in duration-200 ${
          isDark 
            ? 'bg-gray-800/50 border-gray-700 text-gray-300' 
            : 'bg-blue-50 border-blue-200 text-blue-900 shadow-sm'
        }`}>
          <span className={`font-bold mr-2 ${isDark ? 'text-green-400' : 'text-blue-600'}`}>{activeExplain}:</span>
          {METRIC_EXPLANATIONS[activeExplain]}
        </div>
      )}
      
      <div className="space-y-4">
        {metrics.map((m) => {
          const isTransformer = m.model === 'transformer';
          return (
            <div 
              key={m.model} 
              className={`p-5 rounded-xl border transition-all ${
                isDark
                  ? 'bg-[#161616] border-gray-800 hover:border-gray-600' 
                  : 'bg-gray-50 border-gray-200 hover:border-gray-300 hover:shadow-sm'
              }`}
            >
              <div className="flex justify-between items-center mb-4">
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${
                    isTransformer 
                      ? (isDark ? 'bg-purple-400 shadow-[0_0_8px_#c084fc]' : 'bg-amber-500') 
                      : (isDark ? 'bg-gray-500' : 'bg-blue-500')
                  }`} />
                  <span className={`font-bold capitalize tracking-wide ${isDark ? 'text-gray-200' : 'text-gray-800'}`}>
                    {m.model}
                  </span>
                </div>
                <span className={`text-xs font-mono tracking-wider ${isDark ? 'text-gray-500' : 'text-gray-500'}`}>
                  {m.epochs} EP • {Number(m.train_seconds).toFixed(1)}s
                </span>
              </div>
              
              <div className="grid grid-cols-3 gap-3">
                {['RMSE', 'MAE', 'MAPE'].map((metricKey) => {
                  const val = m[metricKey.toLowerCase()];
                  const formattedVal = metricKey === 'MAPE' 
                    ? `${Number(val).toFixed(2)}%` 
                    : `$${Number(val).toFixed(2)}`;
                    
                  return (
                    <button 
                      key={metricKey}
                      onClick={() => setActiveExplain(activeExplain === metricKey ? null : metricKey)}
                      className={`p-3 rounded-lg text-center border transition-all cursor-pointer ${
                        isDark 
                          ? `bg-[#0a0a0a] border-gray-800 hover:border-green-900/50 hover:bg-green-900/10 ${activeExplain === metricKey ? 'ring-1 ring-green-500/50' : ''}`
                          : `bg-white border-gray-200 hover:border-blue-300 hover:bg-blue-50 ${activeExplain === metricKey ? 'ring-2 ring-blue-400 border-transparent shadow-sm' : ''}`
                      }`}
                    >
                      <p className={`text-[10px] font-bold uppercase tracking-wider mb-1 ${
                        isDark ? 'text-gray-500' : 'text-gray-400'
                      }`}>{metricKey}</p>
                      <p className={`text-sm font-mono font-medium ${
                        metricKey === 'MAPE' 
                          ? (isDark ? 'text-green-400' : 'text-green-600') 
                          : (isDark ? 'text-gray-200' : 'text-gray-800')
                      }`}>
                        {formattedVal}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
