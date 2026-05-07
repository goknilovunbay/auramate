"use client";

import { useState } from "react";
import { X, Send } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function Chatbot() {
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([
    { role: "assistant", content: "Merhaba! Ben AuraMate. Cildin veya bir ürün hakkında ne sormak istersin?" }
  ]);
  const [loading, setLoading] = useState(false);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;

    const userMessage = message;
    setMessage("");
    setMessages(prev => [...prev, { role: "user", content: userMessage }]);
    setLoading(true);

    try {
      const savedProfile = localStorage.getItem("auramate_profile");
      const userProfile = savedProfile ? JSON.parse(savedProfile) : {};

      const response = await fetch(`${API_URL}/consultation`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_profile: userProfile, concern: userMessage })
      });
      
      const data = await response.json();
      
      setMessages(prev => [...prev, { 
        role: "assistant", 
        content: data.consultation_markdown || "Üzgünüm, şu an bağlantı kuramıyorum." 
      }]);
    } catch (error) {
      setMessages(prev => [...prev, { 
        role: "assistant", 
        content: "Üzgünüm, şu an bir hata oluştu. Daha sonra tekrar dener misin?" 
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button 
        onClick={() => setIsOpen(true)}
        className={`fixed bottom-6 right-6 p-2 bg-brand-deep/80 backdrop-blur-md border-2 border-brand-purple rounded-[2rem] shadow-[0_0_30px_rgba(138,126,196,0.6)] hover:border-brand-accent hover:scale-110 hover:shadow-[0_0_40px_rgba(242,166,166,0.6)] transition-all duration-300 z-50 ${isOpen ? 'scale-0 opacity-0' : 'scale-100 opacity-100'}`}
      >
        <img src="/auramate-bot.svg" alt="AuraMate Chat" className="w-16 h-16 object-contain" />
      </button>

      <div 
        className={`fixed top-24 bottom-6 right-6 left-6 md:left-[340px] bg-brand-deep/95 backdrop-blur-2xl border-2 border-brand-purple/30 shadow-2xl rounded-3xl flex flex-col overflow-hidden z-[100] transition-all duration-300 origin-bottom-right ${
          isOpen ? 'scale-100 opacity-100' : 'scale-0 opacity-0 pointer-events-none'
        }`}
      >
        <div className="bg-brand-dark/80 backdrop-blur-md p-6 flex items-center justify-between text-brand-light border-b border-brand-purple/20">
          <div className="flex items-center gap-4">
            <img src="/auramate-bot.svg" alt="AuraMate" className="w-12 h-12 object-contain drop-shadow-[0_0_10px_rgba(138,126,196,0.8)]" />
            <h3 className="font-bold text-xl tracking-wide">AuraMate Asistan</h3>
          </div>
          <button onClick={() => setIsOpen(false)} className="hover:bg-brand-purple/20 p-2 rounded-full transition text-brand-light/70 hover:text-brand-light">
            <X className="w-6 h-6" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-6 custom-scrollbar">
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[90%] p-6 rounded-3xl text-base shadow-lg ${
                msg.role === 'user' 
                  ? 'bg-brand-purple text-brand-deep font-semibold rounded-br-none' 
                  : 'bg-brand-dark/80 border border-brand-purple/30 text-brand-light rounded-bl-none prose prose-invert prose-base max-w-none'
              }`}>
                {msg.role === 'user' ? (
                  msg.content
                ) : (
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-brand-dark/60 border border-brand-purple/20 p-3 rounded-2xl rounded-bl-none">
                <span className="flex gap-1">
                  <span className="w-2 h-2 bg-brand-purple/80 rounded-full animate-bounce"></span>
                  <span className="w-2 h-2 bg-brand-purple/80 rounded-full animate-bounce delay-75"></span>
                  <span className="w-2 h-2 bg-brand-purple/80 rounded-full animate-bounce delay-150"></span>
                </span>
              </div>
            </div>
          )}
        </div>

        <form onSubmit={handleSend} className="p-5 bg-brand-dark/80 backdrop-blur-md border-t border-brand-purple/20">
          <div className="relative flex items-center">
            <input 
              type="text" 
              placeholder="Bir soru sor..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              className="w-full bg-brand-deep border-2 border-brand-purple/30 text-brand-light rounded-2xl pl-6 pr-16 py-4 text-base focus:outline-none focus:border-brand-purple focus:ring-1 focus:ring-brand-purple transition-all placeholder-brand-light/40"
            />
            <button 
              type="submit"
              disabled={!message.trim() || loading}
              className="absolute right-3 p-3 bg-brand-purple text-brand-deep rounded-xl disabled:opacity-50 disabled:cursor-not-allowed hover:bg-brand-accent transition"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </form>
      </div>
    </>
  );
}
