export default function TickerSelector({ tickers, activeTicker, onSelect, isDark }) {
  if (!tickers || tickers.length === 0) return null;

  return (
    <div className={`flex flex-wrap gap-2 p-1.5 rounded-2xl border ${
      isDark ? 'bg-[#161616] border-gray-800' : 'bg-gray-100 border-gray-200'
    }`}>
      {tickers.map((ticker) => {
        const isActive = activeTicker === ticker;
        return (
          <button
            key={ticker}
            onClick={() => onSelect(ticker)}
            className={`px-4 py-2 rounded-xl text-sm font-bold tracking-wide transition-all duration-300 ${
              isActive
                ? (isDark 
                    ? 'bg-[#222222] text-green-400 shadow-[0_4px_12px_rgba(74,222,128,0.1)] border border-gray-700' 
                    : 'bg-white text-blue-700 shadow-md border border-gray-200')
                : (isDark
                    ? 'text-gray-500 hover:text-gray-300 hover:bg-[#222222]/50 border border-transparent'
                    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-200/80 border border-transparent')
            }`}
          >
            {ticker}
          </button>
        )
      })}
    </div>
  );
}
