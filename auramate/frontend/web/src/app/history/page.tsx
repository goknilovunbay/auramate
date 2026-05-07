"use client";

import { useState, useEffect } from "react";
import { Clock, Loader2, ArrowRight } from "lucide-react";
import Link from "next/link";

export default function HistoryPage() {
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const savedIds = JSON.parse(localStorage.getItem("auramate_history") || "[]");
        if (savedIds.length === 0) {
          setHistory([]);
          setLoading(false);
          return;
        }

        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";
        const res = await fetch(`${API_URL}/products`);
        const allProducts = await res.json();
        
        const historyProducts = savedIds.map((id: number) => allProducts.find((p: any) => p.id === id)).filter(Boolean);
        setHistory(historyProducts);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  const clearHistory = () => {
    localStorage.removeItem("auramate_history");
    setHistory([]);
  };

  return (
    <div className="w-full flex flex-col gap-6 relative min-h-screen">
      <div className="absolute top-[-10%] right-[-10%] w-[50%] h-[50%] rounded-full bg-blue-500 opacity-10 blur-[120px] pointer-events-none" />
      
      <div className="z-10 flex items-center justify-between mb-8">
        <div>
          <h1 className="text-4xl font-bold tracking-tight text-brand-light mb-2 flex items-center gap-3">
            <Clock className="w-8 h-8 text-blue-400" />
            Görüntüleme Geçmişi
          </h1>
          <p className="text-xl text-brand-light/70 font-light">İncelediğin ürünler burada listelenir.</p>
        </div>
        {history.length > 0 && (
          <button onClick={clearHistory} className="text-brand-light/60 hover:text-brand-light text-sm underline transition-colors">
            Geçmişi Temizle
          </button>
        )}
      </div>

      {loading ? (
        <div className="flex justify-center py-20 z-10">
          <Loader2 className="w-10 h-10 animate-spin text-brand-purple" />
        </div>
      ) : history.length === 0 ? (
        <div className="glass-panel p-16 rounded-3xl text-center z-10 flex flex-col items-center">
          <Clock className="w-16 h-16 text-brand-light/20 mb-6" />
          <h2 className="text-2xl font-bold text-brand-light mb-2">Henüz geçmişin boş</h2>
          <p className="text-brand-light/60 mb-8 max-w-md mx-auto">Ürün detaylarına göz attıkça buraya kaydedilirler.</p>
          <Link href="/">
            <button className="bg-brand-purple text-brand-deep px-8 py-3 rounded-xl font-bold flex items-center gap-2 hover:bg-brand-accent transition-colors">
              Ürünleri Keşfet <ArrowRight className="w-5 h-5" />
            </button>
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 z-10">
          {history.map(product => (
            <div key={product.id} className="glass-card rounded-3xl p-6 flex flex-col relative group">
              <div className="flex items-start gap-4 mb-5">
                <div className="w-24 h-28 bg-brand-dark/50 rounded-2xl flex items-center justify-center p-2 border border-brand-purple/10 flex-shrink-0">
                  {product.image_url ? (
                    <img src={product.image_url.startsWith("http") ? product.image_url : `https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}`} alt={product.name} className="w-full h-full object-contain" onError={(e) => { e.currentTarget.src = `https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}` }} />
                  ) : (
                    <img src={`https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}`} className="w-full h-full object-contain rounded-md" />
                  )}
                </div>
                <div className="flex-1 pr-6">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold text-brand-purple uppercase tracking-widest mb-1">{product.brand}</h3>
                  </div>
                  <h2 className="text-lg font-bold text-brand-light leading-tight mb-2 pr-2">{product.name}</h2>
                  <span className="inline-block px-2 py-1 bg-brand-dark/50 rounded-md text-xs text-brand-light/60 font-mono">₺{product.price}</span>
                </div>
              </div>
              {product.user_insights && (
                 <div className="bg-brand-purple/5 border border-brand-purple/20 rounded-xl p-3 mt-auto">
                   <p className="text-xs text-brand-light/80 italic">"{product.user_insights}"</p>
                 </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
