"use client";

import { useState, useEffect } from "react";
import { Search, Loader2, ThumbsUp, ThumbsDown, ChevronRight, Filter, AlertTriangle, CheckCircle2, MessageCircle, X, Scale, Heart, Sparkles } from "lucide-react";
import Link from "next/link";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function Dashboard() {
  const [profileData, setProfileData] = useState<any>({
    skinType: "Karma",
    skinTone: "Orta",
    budgetMin: 0,
    budgetMax: 2000,
    sensitivities: [],
    concerns: [],
    preferences: []
  });
  const [products, setProducts] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [compareIds, setCompareIds] = useState<number[]>([]);
  const [favoriteIds, setFavoriteIds] = useState<number[]>([]);
  const [showCompareModal, setShowCompareModal] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState<any>(null);
  const [isLoaded, setIsLoaded] = useState(false);
  
  // Chatbot states
  const [chatMessage, setChatMessage] = useState("");
  const [chatResponse, setChatResponse] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("auramate_profile");
    if (saved) {
      setProfileData((prev: any) => ({ ...prev, ...JSON.parse(saved) }));
    }
    const savedFavs = localStorage.getItem("auramate_favorites");
    if (savedFavs) {
      setFavoriteIds(JSON.parse(savedFavs));
    }
    setIsLoaded(true);
  }, []);

  const fetchProducts = () => {
    setLoading(true);
    const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8005/api/v1";

    fetch(`${API_URL}/recommend`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_profile: profileData })
    })
    .then(res => res.json())
    .then(data => {
      if (Array.isArray(data)) {
        setProducts(data);
      } else {
        setProducts([]);
      }
    })
    .catch(console.error)
    .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (isLoaded) {
      fetchProducts();
    }
  }, [isLoaded]);

  const updateProfile = (key: string, value: any) => {
    setProfileData((prev: any) => {
      const next = { ...prev, [key]: value };
      localStorage.setItem("auramate_profile", JSON.stringify(next));
      return next;
    });
  };

  const openProductDetail = (p: any) => {
    setSelectedProduct(p);
    const historyIds = JSON.parse(localStorage.getItem("auramate_history") || "[]");
    if (!historyIds.includes(p.id)) {
      localStorage.setItem("auramate_history", JSON.stringify([p.id, ...historyIds].slice(0, 50)));
    } else {
      const newIds = [p.id, ...historyIds.filter((id: number) => id !== p.id)];
      localStorage.setItem("auramate_history", JSON.stringify(newIds));
    }
  };

  const toggleCompare = (id: number) => {
    setCompareIds(prev => 
      prev.includes(id) ? prev.filter(pId => pId !== id) : [...prev, id]
    );
  };

  const toggleFavorite = (id: number) => {
    setFavoriteIds(prev => {
      const next = prev.includes(id) ? prev.filter(pId => pId !== id) : [...prev, id];
      localStorage.setItem("auramate_favorites", JSON.stringify(next));
      return next;
    });
  };

  const handleAskChatbot = async (isAutoTrigger = false) => {
    if (!isAutoTrigger && !chatMessage.trim()) return;
    setChatLoading(true);
    try {
      const selectedProducts = products.filter(p => compareIds.includes(p.id));
      const context = selectedProducts.map(p => `${p.brand} ${p.name}`).join(" ve ");
      
      const question = isAutoTrigger 
        ? `Seçtiğim şu ürünleri (${context}) detaylı bir dermatolog gözüyle karşılaştır. Lütfen yanıtını bolca emoji, markdown tabloları ve açık maddeler kullanarak, bana özel (cilt tipim, bütçem ve tercihlerime göre) Sabah ve Akşam kullanım rutini şeklinde ver.` 
        : `Şu ürünleri karşılaştırıyoruz: ${context}. Sorum şu: ${chatMessage}`;
      
      const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8005/api/v1";
      const response = await fetch(`${API_URL}/consultation`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_profile: profileData,
          concern: question
        })
      });
      const data = await response.json();
      setChatResponse(data.consultation_markdown || data.reply || "Yanıt alınamadı.");
    } catch (err) {
      console.error(err);
    } finally {
      setChatLoading(false);
      if (!isAutoTrigger) setChatMessage("");
    }
  };

  useEffect(() => {
    if (showCompareModal && !chatResponse) {
      handleAskChatbot(true);
    }
  }, [showCompareModal]);

  const selectedProducts = products.filter(p => compareIds.includes(p.id));

  return (
    <div className="w-full flex flex-col md:flex-row h-full relative">
      
      {/* Background blobs for lavender aesthetic */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full bg-brand-purple opacity-20 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[60%] h-[60%] rounded-full bg-brand-accent opacity-20 blur-[150px] pointer-events-none" />

      {/* LEFT SIDEBAR: FILTERS */}
      <div className="w-full md:w-80 flex-shrink-0 flex flex-col gap-6 z-10 h-[calc(100vh-80px)] sticky top-0 overflow-y-auto px-6 py-8 border-r border-brand-purple/20 bg-brand-deep/40 custom-scrollbar">
        <div className="flex items-center gap-2 mb-2 border-b border-brand-purple/20 pb-4">
          <Filter className="w-5 h-5 text-brand-purple" />
          <h2 className="text-lg font-bold text-brand-light">Dinamik Filtreler</h2>
        </div>

        {/* Category */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Kategori</label>
          <select 
            value={profileData.category || "Tümü"}
            onChange={(e) => updateProfile("category", e.target.value)}
            className="w-full bg-brand-dark/50 border border-brand-purple/20 rounded-xl p-3 text-brand-light text-sm focus:outline-none focus:border-brand-purple"
          >
            <option value="Tümü">Tümü (Tüm Ürünler)</option>
            <option value="Yüz Temizleme Jeli">Yüz Temizleme Jeli / Köpüğü</option>
            <option value="Güneş Kremi">Güneş Kremi</option>
            <option value="Serum">Serum / Booster</option>
            <option value="Nemlendirici">Nemlendirici Krem</option>
            <option value="Kozmetik">Genel Kozmetik / Diğer</option>
          </select>
        </div>

        {/* Skin Type */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Cilt Tipi</label>
          <select 
            value={profileData.skinType || ""}
            onChange={(e) => updateProfile("skinType", e.target.value)}
            className="w-full bg-brand-dark/50 border border-brand-purple/20 rounded-xl p-3 text-brand-light text-sm focus:outline-none focus:border-brand-purple"
          >
            <option value="Normal">Normal</option>
            <option value="Kuru">Kuru</option>
            <option value="Yağlı">Yağlı</option>
            <option value="Karma">Karma</option>
            <option value="Hassas">Hassas</option>
          </select>
        </div>

        {/* Skin Tone */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Cilt Tonu</label>
          <select 
            value={profileData.skinTone || ""}
            onChange={(e) => updateProfile("skinTone", e.target.value)}
            className="w-full bg-brand-dark/50 border border-brand-purple/20 rounded-xl p-3 text-brand-light text-sm focus:outline-none focus:border-brand-purple"
          >
            <option value="Çok Açık">Çok Açık / Porselen</option>
            <option value="Açık">Açık / Buğday</option>
            <option value="Orta">Orta / Esmer</option>
            <option value="Bronz">Bronz</option>
            <option value="Koyu">Koyu</option>
            <option value="Çok Koyu">Çok Koyu</option>
          </select>
        </div>

        {/* Budget */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Bütçe (₺)</label>
          <div className="flex items-center gap-2">
            <input 
              type="number" 
              value={profileData.budgetMin || 0}
              onChange={(e) => updateProfile("budgetMin", Number(e.target.value))}
              className="w-1/2 bg-brand-dark/50 border border-brand-purple/20 rounded-xl p-2 text-brand-light text-sm text-center"
            />
            <span className="text-brand-light/50">-</span>
            <input 
              type="number" 
              value={profileData.budgetMax || 1000}
              onChange={(e) => updateProfile("budgetMax", Number(e.target.value))}
              className="w-1/2 bg-brand-dark/50 border border-brand-purple/20 rounded-xl p-2 text-brand-light text-sm text-center"
            />
          </div>
        </div>

        {/* Sensitivities */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Hassasiyetler</label>
          {["Parfüm", "Alkol", "Sülfat", "Paraben"].map(item => (
            <label key={item} className="flex items-center gap-3 mb-2 cursor-pointer group">
              <div className={`w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${profileData.sensitivities?.includes(item) ? "bg-brand-purple border-brand-purple" : "bg-brand-dark/50 border-brand-purple/30 group-hover:border-brand-purple"}`}>
                {profileData.sensitivities?.includes(item) && <CheckCircle2 className="w-3 h-3 text-brand-deep" />}
              </div>
              <span className="text-sm text-brand-light/90">{item} İçermesin</span>
              <input 
                type="checkbox" 
                className="hidden"
                checked={profileData.sensitivities?.includes(item) || false}
                onChange={(e) => {
                  const sens = profileData.sensitivities || [];
                  if (e.target.checked) updateProfile("sensitivities", [...sens, item]);
                  else updateProfile("sensitivities", sens.filter((s: string) => s !== item));
                }}
              />
            </label>
          ))}
        </div>

        {/* Concerns */}
        <div className="mb-2">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Cilt Endişeleri</label>
          {["Akne / Sivilce", "Leke / Pigmentasyon", "Kırışıklık", "Kızarıklık"].map(item => (
            <label key={item} className="flex items-center gap-3 mb-2 cursor-pointer group">
              <div className={`w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${profileData.concerns?.includes(item) ? "bg-brand-purple border-brand-purple" : "bg-brand-dark/50 border-brand-purple/30 group-hover:border-brand-purple"}`}>
                {profileData.concerns?.includes(item) && <CheckCircle2 className="w-3 h-3 text-brand-deep" />}
              </div>
              <span className="text-sm text-brand-light/90">{item}</span>
              <input 
                type="checkbox" 
                className="hidden"
                checked={profileData.concerns?.includes(item) || false}
                onChange={(e) => {
                  const conc = profileData.concerns || [];
                  if (e.target.checked) updateProfile("concerns", [...conc, item]);
                  else updateProfile("concerns", conc.filter((c: string) => c !== item));
                }}
              />
            </label>
          ))}
        </div>

        {/* Tercihler */}
        <div className="mb-6">
          <label className="text-xs font-semibold text-brand-light/70 uppercase tracking-wider mb-2 block">Tercihler</label>
          {["Vegan", "Cruelty-Free", "Çevre Dostu", "Gluten-Free"].map(item => (
            <label key={item} className="flex items-center gap-3 mb-2 cursor-pointer group">
              <div className={`w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${profileData.preferences?.includes(item) ? "bg-brand-purple border-brand-purple" : "bg-brand-dark/50 border-brand-purple/30 group-hover:border-brand-purple"}`}>
                {profileData.preferences?.includes(item) && <CheckCircle2 className="w-3 h-3 text-brand-deep" />}
              </div>
              <span className="text-sm text-brand-light/90">{item}</span>
              <input 
                type="checkbox" 
                className="hidden"
                checked={profileData.preferences?.includes(item) || false}
                onChange={(e) => {
                  const prefs = profileData.preferences || [];
                  if (e.target.checked) updateProfile("preferences", [...prefs, item]);
                  else updateProfile("preferences", prefs.filter((p: string) => p !== item));
                }}
              />
            </label>
          ))}
        </div>

        <button 
          onClick={fetchProducts}
          disabled={loading}
          className="w-full bg-brand-purple text-brand-deep py-3.5 rounded-xl font-bold flex items-center justify-center gap-2 hover:bg-brand-accent transition-colors shadow-lg shadow-brand-purple/20 disabled:opacity-50"
        >
          {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Search className="w-5 h-5" />}
          Filtreleri Uygula
        </button>

      </div>

      {/* RIGHT CONTENT: PRODUCT GRID */}
      <div className="flex-1 flex flex-col gap-6 z-10 p-6 md:p-8 h-[calc(100vh-80px)] overflow-y-auto custom-scrollbar pb-32">
        
        <div className="flex items-end justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-brand-light mb-1">Dürüst Asistan Önerileri 🪄</h1>
            <p className="text-brand-light/70">Senin cilt profiline göre analiz edilen en iyi ürünler.</p>
          </div>
          {loading && <Loader2 className="w-6 h-6 text-brand-purple animate-spin" />}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {products.map(product => (
            <div 
              key={product.id} 
              className="glass-card rounded-3xl p-6 flex flex-col h-full relative overflow-hidden group cursor-pointer hover:shadow-[0_0_20px_rgba(138,126,196,0.3)] transition-all"
              onClick={() => openProductDetail(product)}
            >
              
              {/* Uyum Skoru Badge */}
              <div className="absolute top-4 right-4 bg-brand-dark/80 backdrop-blur-md px-3 py-1.5 rounded-xl border border-brand-purple/20 flex items-center gap-1.5 shadow-lg z-10">
                <div className={`w-2 h-2 rounded-full ${product.match_score >= 85 ? 'bg-green-400' : product.match_score >= 60 ? 'bg-yellow-400' : 'bg-red-400'}`} />
                <span className="text-xs font-bold text-brand-light">%{(product.match_score || 0).toFixed(0)} Uyum</span>
              </div>

              {/* Product Header */}
              <div className="flex gap-5 mb-4">
                <div className="w-28 h-32 bg-white rounded-xl flex-shrink-0 flex items-center justify-center p-1 border border-brand-purple/10 overflow-hidden group-hover:border-brand-purple/30 transition-all hover:scale-105">
                  {product.image_url ? (
                    <img referrerPolicy="no-referrer" src={product.image_url.startsWith("http") || product.image_url.startsWith("/") ? product.image_url : `https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}`} alt={product.name} className="w-full h-full object-contain mix-blend-multiply" onError={(e) => { e.currentTarget.src = `https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}` }} />
                  ) : (
                    <img src={`https://placehold.co/300x400/2a1b38/e0d4f5?text=${product.brand.split(" ")[0]}`} className="w-full h-full object-contain rounded-md mix-blend-multiply" />
                  )}
                </div>
                <div className="flex-1 pr-4 flex flex-col justify-center">
                  <div className="flex items-center justify-between mb-1">
                    <h3 className="text-xs font-bold text-brand-purple uppercase tracking-widest line-clamp-1" title={product.brand}>{product.brand}</h3>
                  </div>
                  <h2 className="text-lg font-bold text-brand-light leading-tight mb-2 pr-2 line-clamp-2" title={product.name}>{product.name}</h2>
                  <div>
                    <span className="inline-block px-3 py-1 bg-brand-dark/80 border border-brand-purple/20 rounded-lg text-sm text-brand-light font-mono font-bold">₺{product.price}</span>
                  </div>
                </div>
              </div>

              {/* AI Summary */}
              {product.ai_summary && (
                <div className="bg-brand-purple/5 border border-brand-purple/20 rounded-xl p-3 mb-4">
                  <p className="text-xs text-brand-light/90 italic leading-relaxed line-clamp-2" title={product.ai_summary}>"{product.ai_summary}"</p>
                </div>
              )}

              {/* Pros & Cons */}
              <div className="flex gap-3 mb-4 flex-1">
                <div className="flex-1 bg-green-500/10 border border-green-500/20 rounded-xl p-3 flex flex-col">
                  <div className="flex items-center gap-1.5 mb-2">
                    <ThumbsUp className="w-3 h-3 text-green-400" />
                    <span className="text-[10px] font-bold text-green-400 uppercase">Neden Almalısın?</span>
                  </div>
                  <ul className="text-[11px] text-brand-light/80 space-y-1 list-disc pl-3">
                    {product.pros && product.pros.length > 0 ? product.pros.map((p: string, i: number) => <li key={i} className="line-clamp-2" title={p}>{p}</li>) : <li>Cilt tipinize uygun formül.</li>}
                  </ul>
                </div>

                <div className="flex-1 bg-red-500/10 border border-red-500/20 rounded-xl p-3 flex flex-col">
                  <div className="flex items-center gap-1.5 mb-2">
                    <ThumbsDown className="w-3 h-3 text-red-400" />
                    <span className="text-[10px] font-bold text-red-400 uppercase">Dikkat Et!</span>
                  </div>
                  <ul className="text-[11px] text-brand-light/80 space-y-1 list-disc pl-3">
                    {product.allergens_found && product.allergens_found.length > 0 && (
                      <li className="text-red-300 font-semibold line-clamp-2" title={`Alerjen: ${product.allergens_found.join(", ")}`}>Alerjen: {product.allergens_found.join(", ")}</li>
                    )}
                    {product.cons && product.cons.length > 0 ? product.cons.map((c: string, i: number) => <li key={i} className="line-clamp-2" title={c}>{c}</li>) : <li>Önemli bir uyarı bulunamadı.</li>}
                  </ul>
                </div>
              </div>

              {/* Compare Checkbox */}
              <label 
                className="mt-auto flex items-center gap-2 cursor-pointer w-fit group pt-2 border-t border-brand-purple/10"
                onClick={(e) => e.stopPropagation()}
              >
                <div className={`w-5 h-5 rounded-md border flex items-center justify-center transition-colors ${compareIds.includes(product.id) ? "bg-brand-accent border-brand-accent" : "bg-brand-dark/50 border-brand-purple/30 group-hover:border-brand-purple"}`}>
                  {compareIds.includes(product.id) && <CheckCircle2 className="w-3 h-3 text-brand-deep" />}
                </div>
                <span className="text-sm font-semibold text-brand-light/80 group-hover:text-brand-light transition-colors">Karşılaştırmak için seç</span>
                <input type="checkbox" className="hidden" checked={compareIds.includes(product.id)} onChange={() => toggleCompare(product.id)} />
              </label>

              <button 
                onClick={(e) => { e.stopPropagation(); toggleFavorite(product.id); }} 
                className="absolute bottom-4 right-4 p-2 rounded-full bg-brand-dark/80 hover:bg-brand-purple/20 transition-colors z-10 shadow-lg border border-brand-purple/20"
              >
                <Heart className={`w-5 h-5 transition-colors ${favoriteIds.includes(product.id) ? "fill-red-400 text-red-400" : "text-brand-light/40 hover:text-brand-light/80"}`} />
              </button>

            </div>
          ))}
          
          {products.length === 0 && !loading && (
            <div className="col-span-1 lg:col-span-2 xl:col-span-3 text-center py-20 text-brand-light/50">
              Bu filtrelere uygun ürün bulunamadı. Lütfen filtreleri esnetmeyi deneyin.
            </div>
          )}
        </div>
      </div>

      {/* FLOATING COMPARE BUTTON */}
      {compareIds.length >= 2 && (
        <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-50 animate-in slide-in-from-bottom-10 fade-in">
          <button 
            onClick={() => setShowCompareModal(true)}
            className="flex items-center gap-3 bg-brand-accent text-brand-deep px-8 py-4 rounded-full font-bold shadow-[0_0_30px_rgba(242,166,166,0.4)] hover:scale-105 transition-all"
          >
            <Scale className="w-5 h-5" />
            Seçili {compareIds.length} Ürünü Karşılaştır
          </button>
        </div>
      )}

      {/* COMPARE MODAL */}
      {showCompareModal && (
        <div className="fixed inset-0 z-[100] bg-brand-dark/90 backdrop-blur-xl flex flex-col items-center justify-center p-4">
          <div className="w-full max-w-5xl max-h-[90vh] bg-brand-deep border border-brand-purple/30 rounded-3xl overflow-hidden flex flex-col shadow-2xl">
            
            <div className="p-6 border-b border-brand-purple/20 flex items-center justify-between bg-brand-dark/50">
              <h2 className="text-2xl font-bold text-brand-light flex items-center gap-2"><Scale className="w-6 h-6 text-brand-accent" /> Ürün Karşılaştırması</h2>
              <button onClick={() => setShowCompareModal(false)} className="p-2 hover:bg-brand-purple/20 rounded-full transition-colors text-brand-light/70 hover:text-brand-light">
                <X className="w-6 h-6" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-6 scrollbar-hide">
              <div className="flex gap-6 overflow-x-auto pb-4">
                {selectedProducts.map(p => (
                  <div key={p.id} className="min-w-[300px] flex-1 glass-panel rounded-2xl p-5 flex flex-col">
                    <div className="h-32 bg-brand-dark/50 rounded-xl mb-4 p-2 flex items-center justify-center">
                      {p.image_url ? <img referrerPolicy="no-referrer" src={p.image_url.startsWith("http") ? p.image_url : `https://placehold.co/300x400/2a1b38/e0d4f5?text=${p.brand.split(" ")[0]}`} className="h-full object-contain" onError={(e) => { e.currentTarget.src = `https://placehold.co/300x400/2a1b38/e0d4f5?text=${p.brand.split(" ")[0]}` }} /> : <img src={`https://placehold.co/300x400/2a1b38/e0d4f5?text=${p.brand.split(" ")[0]}`} className="h-full object-contain rounded-md" />}
                    </div>
                    <h3 className="font-bold text-brand-purple text-xs mb-1">{p.brand}</h3>
                    <h2 className="font-bold text-brand-light text-lg mb-2">{p.name}</h2>
                    <div className="text-2xl font-bold text-brand-accent mb-4">{(p.match_score || 0).toFixed(0)}% Uyum</div>
                    
                    <div className="space-y-4 flex-1">
                      <div className="bg-green-500/10 border border-green-500/20 p-3 rounded-xl">
                        <h4 className="text-xs font-bold text-green-400 mb-2 uppercase flex items-center gap-1"><ThumbsUp className="w-3 h-3" /> Artılar</h4>
                        <ul className="text-xs text-brand-light/90 space-y-1 list-disc pl-4">
                          {p.pros?.map((x: string, i: number) => <li key={i}>{x}</li>)}
                          {(!p.pros || p.pros.length === 0) && <li>Cilt tipinize uygun zengin formül.</li>}
                        </ul>
                      </div>
                      <div className="bg-red-500/10 border border-red-500/20 p-3 rounded-xl">
                        <h4 className="text-xs font-bold text-red-400 mb-2 uppercase flex items-center gap-1"><ThumbsDown className="w-3 h-3" /> Eksiler</h4>
                        <ul className="text-xs text-brand-light/90 space-y-1 list-disc pl-4">
                          {p.cons?.map((x: string, i: number) => <li key={i}>{x}</li>)}
                          {(!p.cons || p.cons.length === 0) && <li>Önemli bir uyarı veya yan etki bildirilmedi.</li>}
                        </ul>
                      </div>
                      {p.user_insights && (
                        <div className="bg-brand-accent/10 border border-brand-accent/20 p-3 rounded-xl">
                          <h4 className="text-xs font-bold text-brand-accent mb-2 uppercase flex items-center gap-1"><MessageCircle className="w-3 h-3" /> Kullanıcı Yorumları</h4>
                          <p className="text-xs text-brand-light/80 italic line-clamp-3">"{p.user_insights}"</p>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {/* Ask Chatbot Section inside Modal */}
              <div className="mt-8 bg-brand-dark/50 border border-brand-purple/20 rounded-2xl p-6">
                <h3 className="text-lg font-bold text-brand-light mb-4 flex items-center gap-2">
                  <MessageCircle className="w-5 h-5 text-brand-purple" />
                  Kararsız mısın? Uzmana Sor.
                </h3>
                <div className="flex gap-3">
                  <input 
                    type="text" 
                    value={chatMessage}
                    onChange={(e) => setChatMessage(e.target.value)}
                    placeholder="Örn: Benim kuru cildime hangisi daha iyi nem verir?"
                    className="flex-1 bg-brand-deep border border-brand-purple/30 rounded-xl px-4 py-3 text-brand-light focus:outline-none focus:border-brand-accent"
                    onKeyDown={(e) => e.key === 'Enter' && handleAskChatbot()}
                  />
                  <button 
                    onClick={() => handleAskChatbot()}
                    disabled={chatLoading}
                    className="bg-brand-purple text-brand-deep px-6 py-3 rounded-xl font-bold hover:bg-brand-accent transition-colors flex items-center gap-2 disabled:opacity-50"
                  >
                    {chatLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Sor"}
                  </button>
                </div>
                
                {chatResponse && (
                  <div className="mt-6 bg-brand-deep border border-brand-purple/20 rounded-xl p-6 relative">
                    <div className="absolute -top-3 left-6 bg-brand-purple text-brand-deep text-[10px] font-bold px-2 py-1 rounded-md uppercase tracking-wider">AuraMate Uzman Yanıtı</div>
                    <div className="prose prose-invert prose-brand prose-sm max-w-none whitespace-pre-wrap">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>{chatResponse}</ReactMarkdown>
                    </div>
                  </div>
                )}
              </div>
            </div>

          </div>
        </div>
      )}

      {/* PRODUCT DETAIL MODAL */}
      {selectedProduct && (
        <div className="fixed inset-0 bg-brand-deep/90 backdrop-blur-md z-[100] flex items-center justify-center p-4 lg:p-8 overflow-y-auto">
          <div className="bg-brand-dark/95 border border-brand-purple/20 w-full max-w-5xl rounded-[2rem] shadow-2xl relative flex flex-col md:flex-row overflow-hidden my-auto animate-in zoom-in-95 fade-in">
            
            {/* Close Button */}
            <button 
              onClick={() => setSelectedProduct(null)}
              className="absolute top-6 right-6 p-2 bg-brand-deep/80 hover:bg-brand-purple/30 text-brand-light rounded-full transition-colors z-20"
            >
              <X className="w-6 h-6" />
            </button>

            {/* Left: Image Side */}
            <div className="md:w-2/5 bg-white p-8 flex items-center justify-center relative">
              <div className="absolute top-6 left-6 bg-brand-dark/80 backdrop-blur-md px-4 py-2 rounded-xl border border-brand-purple/20 flex items-center gap-2 shadow-lg z-10">
                <div className={`w-3 h-3 rounded-full ${selectedProduct.match_score >= 85 ? 'bg-green-400' : selectedProduct.match_score >= 60 ? 'bg-yellow-400' : 'bg-red-400'}`} />
                <span className="text-sm font-bold text-brand-light">%{(selectedProduct.match_score || 0).toFixed(0)} Uyum</span>
              </div>
              
              <img 
                referrerPolicy="no-referrer"
                src={selectedProduct.image_url && (selectedProduct.image_url.startsWith("http") || selectedProduct.image_url.startsWith("/")) ? selectedProduct.image_url : `https://placehold.co/400x500/2a1b38/e0d4f5?text=${selectedProduct.brand.split(" ")[0]}`} 
                alt={selectedProduct.name} 
                className="w-full h-full max-h-[400px] object-contain mix-blend-multiply" 
                onError={(e) => { e.currentTarget.src = `https://placehold.co/400x500/2a1b38/e0d4f5?text=${selectedProduct.brand.split(" ")[0]}` }} 
              />
            </div>

            {/* Right: Details Side */}
            <div className="md:w-3/5 p-8 lg:p-12 flex flex-col max-h-[80vh] overflow-y-auto custom-scrollbar">
              <h3 className="text-sm font-bold text-brand-purple uppercase tracking-widest mb-2">{selectedProduct.brand}</h3>
              <h2 className="text-2xl lg:text-3xl font-bold text-brand-light leading-tight mb-4">{selectedProduct.name}</h2>
              
              <div className="flex items-center gap-4 mb-8">
                <span className="px-4 py-2 bg-brand-purple/10 border border-brand-purple/30 rounded-xl text-lg text-brand-accent font-mono font-bold">₺{selectedProduct.price}</span>
                <span className="px-3 py-1 bg-brand-dark/50 rounded-lg text-xs text-brand-light/60">{selectedProduct.category}</span>
              </div>

              {/* AuraMate Summary */}
              {selectedProduct.ai_summary && (
                <div className="bg-brand-purple/10 border border-brand-purple/30 rounded-2xl p-5 mb-6 relative">
                  <div className="absolute -top-3 left-6 bg-brand-purple text-brand-deep text-[10px] font-bold px-2 py-1 rounded-md uppercase tracking-wider flex items-center gap-1">
                    <Sparkles className="w-3 h-3" /> AuraMate Analizi
                  </div>
                  <p className="text-brand-light text-sm italic leading-relaxed mt-2">"{selectedProduct.ai_summary}"</p>
                </div>
              )}

              {/* Pros & Cons */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
                <div className="bg-green-500/10 border border-green-500/20 rounded-2xl p-5">
                  <div className="flex items-center gap-2 mb-3">
                    <ThumbsUp className="w-4 h-4 text-green-400" />
                    <h4 className="text-xs font-bold text-green-400 uppercase tracking-wider">Neden Almalısın?</h4>
                  </div>
                  <ul className="text-sm text-brand-light/80 space-y-2 list-disc pl-4">
                    {selectedProduct.pros?.map((p: string, i: number) => <li key={i}>{p}</li>)}
                    {!selectedProduct.pros?.length && <li>Cilt tipinize uygun formül.</li>}
                  </ul>
                </div>
                
                <div className="bg-red-500/10 border border-red-500/20 rounded-2xl p-5">
                  <div className="flex items-center gap-2 mb-3">
                    <ThumbsDown className="w-4 h-4 text-red-400" />
                    <h4 className="text-xs font-bold text-red-400 uppercase tracking-wider">Dikkat Et!</h4>
                  </div>
                  <ul className="text-sm text-brand-light/80 space-y-2 list-disc pl-4">
                    {selectedProduct.allergens_found && selectedProduct.allergens_found.length > 0 && (
                      <li className="text-red-300 font-semibold">Alerjen İçerikler: {selectedProduct.allergens_found.join(", ")}</li>
                    )}
                    {selectedProduct.cons?.map((c: string, i: number) => <li key={i}>{c}</li>)}
                    {!selectedProduct.cons?.length && <li>Önemli bir uyarı bulunamadı.</li>}
                  </ul>
                </div>
              </div>

              {/* User Insights */}
              {selectedProduct.user_insights && (
                <div className="bg-gradient-to-r from-brand-accent/10 to-transparent border-l-4 border-brand-accent rounded-r-2xl p-5 mb-8">
                  <h4 className="text-sm font-bold text-brand-accent uppercase tracking-wider mb-2 flex items-center gap-2">
                    <MessageCircle className="w-5 h-5" /> Kullanıcıların Gerçek Deneyimi
                  </h4>
                  <p className="text-sm text-brand-light/90 leading-relaxed italic font-medium">
                    "{selectedProduct.user_insights}"
                  </p>
                </div>
              )}

              {/* Ingredients */}
              {selectedProduct.ingredients && (
                <div className="bg-brand-dark/50 border border-brand-purple/10 rounded-2xl p-5">
                  <h4 className="text-xs font-bold text-brand-light/60 uppercase tracking-wider mb-3 flex items-center gap-2">
                    <Search className="w-4 h-4" /> İçindekiler
                  </h4>
                  <p className="text-xs text-brand-light/50 leading-relaxed font-mono">
                    {selectedProduct.ingredients}
                  </p>
                </div>
              )}

            </div>
          </div>
        </div>
      )}

    </div>
  );
}
