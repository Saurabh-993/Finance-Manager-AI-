import { useState, useRef, useEffect } from 'react';
import axios from 'axios';

export default function ChatWidget({ isDark }) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { text: "Hello! I am Finance Manager AI. I have read the database. Ask me how the Transformer model performed!", isUser: false }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom of chat
  useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, isOpen, isTyping]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMsg = input.trim();
    setMessages(prev => [...prev, { text: userMsg, isUser: true }]);
    setInput('');
    setIsTyping(true);

    try {
      const res = await axios.post('http://localhost:8000/chat', { question: userMsg });
      setMessages(prev => [...prev, { text: res.data.answer, isUser: false }]);
    } catch (error) {
      setMessages(prev => [...prev, { 
        text: "Error connecting to the backend. Is the server running and is GROQ_API_KEY set?", 
        isUser: false 
      }]);
    }
    
    setIsTyping(false);
  };

  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end">
      
      {/* The Chat Window */}
      {isOpen && (
        <div className={`w-80 md:w-96 mb-4 rounded-2xl shadow-2xl overflow-hidden border flex flex-col transition-all animate-in slide-in-from-bottom-5 fade-in duration-300 ${
          isDark 
            ? 'bg-[#111111] border-gray-800 shadow-[0_10px_40px_rgba(74,222,128,0.1)]' 
            : 'bg-white border-gray-200 shadow-xl'
        }`} style={{ height: '500px' }}>
          
          {/* Header */}
          <div className={`p-4 border-b flex justify-between items-center ${
            isDark ? 'bg-[#0a0a0a] border-gray-800' : 'bg-blue-600 text-white border-blue-700'
          }`}>
            <div className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full animate-pulse ${isDark ? 'bg-green-400' : 'bg-green-300'}`}></div>
              <h3 className={`font-bold tracking-tight ${isDark ? 'text-gray-100' : 'text-white'}`}>Finance Manager AI</h3>
            </div>
            <button 
              onClick={() => setIsOpen(false)}
              className={`hover:opacity-70 transition-opacity ${isDark ? 'text-gray-400' : 'text-blue-100'}`}
            >
              ✕
            </button>
          </div>

          {/* Messages Area */}
          <div className={`flex-1 p-4 overflow-y-auto flex flex-col gap-3 ${
            isDark ? 'bg-[#111111]' : 'bg-gray-50'
          }`}>
            {messages.map((msg, idx) => (
              <div 
                key={idx} 
                className={`max-w-[85%] p-3 rounded-2xl text-sm leading-relaxed ${
                  msg.isUser 
                    ? (isDark ? 'bg-green-900/30 text-green-100 border border-green-800/50 rounded-tr-sm self-end' : 'bg-blue-600 text-white rounded-tr-sm self-end shadow-sm')
                    : (isDark ? 'bg-[#1e1e1e] text-gray-200 border border-gray-800 rounded-tl-sm self-start' : 'bg-white text-gray-800 border border-gray-200 rounded-tl-sm self-start shadow-sm')
                }`}
              >
                {msg.text}
              </div>
            ))}
            
            {isTyping && (
              <div className={`max-w-[85%] p-3 rounded-2xl text-sm self-start rounded-tl-sm flex gap-1 ${
                isDark ? 'bg-[#1e1e1e] border border-gray-800' : 'bg-white border border-gray-200 shadow-sm'
              }`}>
                <div className={`w-1.5 h-1.5 rounded-full animate-bounce ${isDark ? 'bg-green-500' : 'bg-blue-500'}`} style={{ animationDelay: '0ms' }}></div>
                <div className={`w-1.5 h-1.5 rounded-full animate-bounce ${isDark ? 'bg-green-500' : 'bg-blue-500'}`} style={{ animationDelay: '150ms' }}></div>
                <div className={`w-1.5 h-1.5 rounded-full animate-bounce ${isDark ? 'bg-green-500' : 'bg-blue-500'}`} style={{ animationDelay: '300ms' }}></div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <form onSubmit={handleSend} className={`p-3 border-t flex gap-2 ${
            isDark ? 'bg-[#0a0a0a] border-gray-800' : 'bg-white border-gray-200'
          }`}>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about the models..."
              className={`flex-1 px-4 py-2 text-sm rounded-xl outline-none border transition-colors ${
                isDark 
                  ? 'bg-[#161616] text-gray-200 border-gray-800 focus:border-green-500/50 placeholder-gray-600' 
                  : 'bg-gray-100 text-gray-800 border-transparent focus:border-blue-300 focus:bg-white placeholder-gray-400'
              }`}
            />
            <button 
              type="submit"
              disabled={!input.trim() || isTyping}
              className={`p-2 px-4 rounded-xl font-bold text-sm transition-all ${
                isDark 
                  ? 'bg-green-500/10 text-green-400 hover:bg-green-500/20 disabled:opacity-50' 
                  : 'bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50'
              }`}
            >
              Send
            </button>
          </form>
        </div>
      )}

      {/* Floating Action Button (FAB) */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className={`group flex items-center justify-center w-14 h-14 rounded-full shadow-2xl transition-all hover:scale-110 ${
            isDark 
              ? 'bg-[#1a1a1a] border border-gray-700 hover:border-green-500/50' 
              : 'bg-blue-600 hover:bg-blue-700'
          }`}
          aria-label="Open Chat"
        >
          <svg className={`w-6 h-6 ${isDark ? 'text-green-400' : 'text-white'}`} fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"></path>
          </svg>
        </button>
      )}
    </div>
  );
}
