import { useState, useEffect } from 'react';
import axios from 'axios';
import StockChart from './components/StockChart';
import MetricsComparison from './components/MetricsComparison';
import TickerSelector from './components/TickerSelector';
import ChatWidget from './components/ChatWidget';

function App() {
  const [tickers, setTickers] = useState([]);
  const [activeTicker, setActiveTicker] = useState('AAPL');
  const [forecastData, setForecastData] = useState([]);
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  
  // Start in Light Mode to show off the light vibe immediately
  const [isDark, setIsDark] = useState(false);

  useEffect(() => {
    const fetchInitialData = async () => {
      try {
        const [tickersRes, metricsRes] = await Promise.all([
          axios.get('http://localhost:8000/tickers'),
          axios.get('http://localhost:8000/metrics')
        ]);
        setTickers(tickersRes.data.tickers);
        setMetrics(metricsRes.data.metrics);
      } catch (error) {
        console.error('Error fetching initial data:', error);
      }
    };
    fetchInitialData();
  }, []);

  useEffect(() => {
    const fetchForecast = async () => {
      setLoading(true);
      try {
        const res = await axios.get(`http://localhost:8000/forecast/${activeTicker}`);
        setForecastData(res.data.data);
      } catch (error) {
        console.error('Error fetching forecast:', error);
      }
      setLoading(false);
    };
    
    if (activeTicker) {
      fetchForecast();
    }
  }, [activeTicker]);

  return (
    <div className={`min-h-screen font-sans transition-colors duration-300 p-4 md:p-8 ${
      isDark ? 'bg-[#0a0a0a] text-gray-100' : 'bg-gray-50 text-gray-900'
    }`}>
      <div className="max-w-6xl mx-auto space-y-8">
        
        {/* Header Section */}
        <header className={`flex flex-col md:flex-row justify-between items-center gap-6 p-6 rounded-2xl shadow-sm border transition-colors ${
          isDark ? 'bg-[#111111] border-gray-800' : 'bg-white border-gray-200'
        }`}>
          <div className="flex-1">
            <h1 className={`text-3xl font-bold bg-clip-text text-transparent tracking-tight bg-gradient-to-r ${
              isDark ? 'from-green-400 to-emerald-600' : 'from-blue-600 to-amber-500'
            }`}>
              Finance Manager AI
            </h1>
            <p className={`mt-1 font-medium text-sm tracking-wide uppercase ${
              isDark ? 'text-gray-400' : 'text-gray-500'
            }`}>
              Conversational Market-Forecasting Engine
            </p>
          </div>
          
          <div className="flex items-center gap-6">
            <TickerSelector 
              tickers={tickers} 
              activeTicker={activeTicker} 
              onSelect={setActiveTicker} 
              isDark={isDark}
            />
            
            {/* Theme Toggle Button */}
            <button 
              onClick={() => setIsDark(!isDark)}
              className={`flex items-center gap-2 px-4 py-2 rounded-full font-bold text-sm tracking-wide transition-all border ${
                isDark 
                  ? 'bg-gray-800 hover:bg-gray-700 text-green-400 border-gray-700' 
                  : 'bg-blue-50 hover:bg-blue-100 text-blue-600 border-blue-200 shadow-sm'
              }`}
              aria-label="Toggle Theme"
            >
              {isDark ? '🌙 Night Mode' : '☀️ Day Mode'}
            </button>
          </div>
        </header>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Chart Section */}
          <div className={`lg:col-span-2 p-6 rounded-2xl shadow-sm border transition-colors flex flex-col relative overflow-hidden ${
            isDark ? 'bg-[#111111] border-gray-800' : 'bg-white border-gray-200'
          }`}>
            {/* Aesthetic decorative glow in dark mode */}
            {isDark && (
              <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-3/4 h-3/4 bg-green-500/5 blur-[100px] rounded-full pointer-events-none"></div>
            )}
            
            <div className="flex justify-between items-center mb-6 relative z-10">
              <h2 className="text-xl font-bold tracking-tight">
                Forecast vs Actual <span className={isDark ? 'text-green-400' : 'text-blue-500'}>({activeTicker})</span>
              </h2>
              {loading && <span className={`text-sm font-mono animate-pulse ${isDark ? 'text-green-400' : 'text-blue-500'}`}>Syncing...</span>}
            </div>
            
            <div className="h-[450px] w-full relative z-10">
              {loading && forecastData.length === 0 ? (
                <div className={`w-full h-full flex items-center justify-center rounded-xl border border-dashed ${
                  isDark ? 'bg-[#161616] border-gray-800' : 'bg-gray-50 border-gray-300'
                }`}>
                  <p className="text-gray-400 font-mono text-sm">Fetching tensor sequences...</p>
                </div>
              ) : (
                <StockChart data={forecastData} isDark={isDark} activeTicker={activeTicker} />
              )}
            </div>
          </div>

          {/* Metrics Section */}
          <div className="lg:col-span-1 space-y-6">
            <MetricsComparison metrics={metrics} isDark={isDark} />
            
            <div className={`p-6 rounded-2xl border shadow-inner ${
              isDark ? 'bg-gradient-to-br from-gray-900 to-[#0f1412] border-green-900/30' : 'bg-gradient-to-br from-blue-50 to-amber-50 border-blue-200'
            }`}>
              <h3 className={`font-bold mb-3 tracking-tight ${isDark ? 'text-green-400' : 'text-blue-900'}`}>01. Architecture Shift</h3>
              <p className={`text-sm leading-relaxed font-medium ${isDark ? 'text-gray-300' : 'text-gray-700'}`}>
                Market data is long, noisy, and unforgiving. This system evolved from an <span className={`font-bold ${isDark ? 'text-gray-100' : 'text-amber-600'}`}>LSTM</span> baseline to a <span className={`font-bold ${isDark ? 'text-green-400' : 'text-blue-600'}`}>Transformer</span> to defeat vanishing gradients on long market sequences.
              </p>
            </div>
          </div>
          
        </div>
      </div>
      <ChatWidget isDark={isDark} />
    </div>
  );
}

export default App;
