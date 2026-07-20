import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

export default function StockChart({ data, isDark, activeTicker }) {
  if (!data || data.length === 0) {
    return <div className="h-full flex items-center justify-center text-gray-400 font-mono">No data available</div>;
  }

  const formatDate = (dateStr) => {
    const d = new Date(dateStr);
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className={`p-4 rounded-xl shadow-2xl border backdrop-blur-md text-sm font-mono ${
          isDark 
            ? 'bg-[#0a0a0a]/90 border-gray-800 text-gray-200 shadow-green-900/20' 
            : 'bg-white/90 border-gray-100 text-gray-800'
        }`}>
          <p className={`font-bold mb-3 border-b pb-2 ${isDark ? 'border-gray-800' : 'border-gray-100'}`}>
            {label}
          </p>
          {payload.map((entry, index) => (
            <div key={index} className="flex items-center justify-between gap-6 mb-2">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full shadow-[0_0_8px_currentColor]" style={{ backgroundColor: entry.color, color: entry.color }} />
                <span className={isDark ? 'text-gray-400' : 'text-gray-500'}>
                  {entry.name}
                </span>
              </div>
              <span className="font-semibold tracking-tight">
                ${Number(entry.value).toFixed(2)}
              </span>
            </div>
          ))}
        </div>
      );
    }
    return null;
  };

  // Theming colors
  const actualColor = isDark ? '#4ade80' : '#3b82f6'; // Neon green vs Blue
  const transformerColor = isDark ? '#c084fc' : '#f59e0b'; // Bright Purple vs Amber
  const lstmColor = isDark ? '#475569' : '#94a3b8'; // Slate/Gray

  const gridColor = isDark ? '#1e293b' : '#f1f5f9';
  const textColor = isDark ? '#64748b' : '#94a3b8';

  // Check if we actually have forecast lines in this data
  const hasForecast = data.some(d => d.transformer || d.lstm);

  return (
    <ResponsiveContainer width="100%" height="100%">
      <LineChart
        data={data}
        margin={{ top: 20, right: 20, left: 0, bottom: 0 }}
      >
        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={gridColor} />
        <XAxis 
          dataKey="date" 
          tickFormatter={formatDate}
          tick={{ fontSize: 12, fill: textColor, fontFamily: 'monospace' }}
          axisLine={false}
          tickLine={false}
          minTickGap={40}
          dy={10}
        />
        <YAxis 
          domain={['auto', 'auto']}
          tick={{ fontSize: 12, fill: textColor, fontFamily: 'monospace' }}
          axisLine={false}
          tickLine={false}
          tickFormatter={(val) => `$${val}`}
          dx={-10}
        />
        <Tooltip content={<CustomTooltip />} cursor={{ stroke: isDark ? '#334155' : '#e2e8f0', strokeWidth: 1, strokeDasharray: '5 5' }} />
        
        <Legend 
          iconType="circle"
          wrapperStyle={{ fontSize: '13px', paddingTop: '20px', fontFamily: 'monospace' }}
        />
        
        <Line 
          type="monotone" 
          dataKey="actual" 
          name={`${activeTicker} Actual`}
          stroke={actualColor} 
          strokeWidth={3}
          dot={false}
          activeDot={{ r: 6, fill: isDark ? '#000' : '#fff', stroke: actualColor, strokeWidth: 2 }}
          style={{ filter: isDark ? `drop-shadow(0px 0px 8px ${actualColor}80)` : 'none' }}
        />
        
        {hasForecast && (
          <Line 
            type="monotone" 
            dataKey="transformer" 
            name="Transformer AI" 
            stroke={transformerColor} 
            strokeWidth={3}
            dot={false}
            activeDot={{ r: 6, fill: isDark ? '#000' : '#fff', stroke: transformerColor, strokeWidth: 2 }}
            style={{ filter: isDark ? `drop-shadow(0px 0px 8px ${transformerColor}80)` : 'none' }}
          />
        )}
        
        {hasForecast && (
          <Line 
            type="monotone" 
            dataKey="lstm" 
            name="LSTM Baseline" 
            stroke={lstmColor} 
            strokeWidth={2}
            strokeDasharray="4 4"
            dot={false}
            activeDot={{ r: 4 }}
          />
        )}
      </LineChart>
    </ResponsiveContainer>
  );
}
