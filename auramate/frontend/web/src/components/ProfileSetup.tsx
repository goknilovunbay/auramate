"use client";

import { useState } from "react";
import { Sparkles, Check, ChevronRight } from "lucide-react";

interface ProfileSetupProps {
  onComplete: (profile: any) => void;
}

export function ProfileSetup({ onComplete }: ProfileSetupProps) {
  const [step, setStep] = useState(1);
  const [skinType, setSkinType] = useState("");
  const [budgetMin, setBudgetMin] = useState(0);
  const [budgetMax, setBudgetMax] = useState(5000);
  const [filters, setFilters] = useState<string[]>([]);

  const skinTypes = ["Kuru", "Yağlı", "Karma", "Hassas", "Normal"];
  const filterOptions = ["Vegan", "Cruelty-Free", "Gluten-Free", "Parfüm İçermez", "Alkol İçermez"];

  const handleMinChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = Math.min(Number(e.target.value), budgetMax - 100);
    setBudgetMin(val);
  };

  const handleMaxChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = Math.max(Number(e.target.value), budgetMin + 100);
    setBudgetMax(val);
  };

  const handleFilterToggle = (filter: string) => {
    setFilters(prev => 
      prev.includes(filter) ? prev.filter(f => f !== filter) : [...prev, filter]
    );
  };

  const handleNext = () => {
    if (step < 3) {
      setStep(step + 1);
    } else {
      const userProfile = { skinType, budget: budgetMax, budgetMin, filters };
      onComplete(userProfile);
    }
  };

  return (
    <div className="fixed inset-0 bg-brand-deep z-50 flex items-center justify-center p-6 relative overflow-hidden">
      
      {/* Background blobs */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full bg-brand-purple opacity-20 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[60%] h-[60%] rounded-full bg-brand-accent opacity-20 blur-[150px] pointer-events-none" />

      <div className="max-w-xl w-full flex flex-col items-center z-10">
        
        <div className="w-16 h-16 bg-brand-purple/20 rounded-full flex items-center justify-center mb-8 border border-brand-purple/30 shadow-[0_0_20px_rgba(138,126,196,0.3)]">
          <Sparkles className="w-8 h-8 text-brand-light" />
        </div>
        
        <h2 className="text-3xl font-bold text-brand-light mb-2 text-center">
          Seni Daha Yakından Tanıyalım
        </h2>
        <p className="text-brand-light/70 text-center mb-10">
          Sana en doğru sonuçları ve dürüst tavsiyeleri sunabilmemiz için profilini kişiselleştir.
        </p>

        <div className="w-full glass-panel rounded-3xl p-8">
          {/* Adım 1: Cilt Tipi */}
          {step === 1 && (
            <div className="w-full animate-in fade-in slide-in-from-right-4 duration-500">
              <h3 className="text-xl font-semibold mb-6 text-center text-brand-light">Cilt tipin hangisi?</h3>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {skinTypes.map(type => (
                  <button
                    key={type}
                    onClick={() => setSkinType(type)}
                    className={`p-4 rounded-xl border transition-all ${
                      skinType === type 
                        ? "border-brand-purple bg-brand-purple/30 text-brand-light font-bold shadow-[0_0_15px_rgba(138,126,196,0.2)]" 
                        : "border-brand-purple/10 bg-brand-dark/40 text-brand-light/60 hover:border-brand-purple/30 hover:bg-brand-dark/60"
                    }`}
                  >
                    {type}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Adım 2: Bütçe */}
          {step === 2 && (
            <div className="w-full animate-in fade-in slide-in-from-right-4 duration-500">
              <h3 className="text-xl font-semibold mb-6 text-center text-brand-light">Maksimum Bütçeni Belirle</h3>
              <div className="px-4 py-8 bg-brand-dark/40 border border-brand-purple/20 rounded-2xl">
                <div className="flex justify-between items-center mb-8">
                  <div className="text-center">
                    <span className="text-brand-light/50 text-xs block mb-1">Minimum</span>
                    <span className="text-xl font-bold text-brand-light bg-brand-dark/80 px-4 py-1.5 rounded-lg border border-brand-purple/30">
                      ₺{budgetMin}
                    </span>
                  </div>
                  <div className="text-center">
                    <span className="text-brand-light/50 text-xs block mb-1">Maksimum</span>
                    <span className="text-xl font-bold text-brand-light bg-brand-purple/20 px-4 py-1.5 rounded-lg border border-brand-purple/50 shadow-[0_0_15px_rgba(138,126,196,0.3)]">
                      ₺{budgetMax}{budgetMax >= 10000 ? "+" : ""}
                    </span>
                  </div>
                </div>
                
                <div className="relative w-full h-2 rounded-lg bg-brand-purple/20 mt-4">
                  <div 
                    className="absolute h-full bg-brand-purple rounded-lg"
                    style={{ left: `${(budgetMin / 10000) * 100}%`, right: `${100 - (budgetMax / 10000) * 100}%` }}
                  ></div>
                  <input
                    type="range"
                    min="0"
                    max="10000"
                    step="100"
                    value={budgetMin}
                    onChange={handleMinChange}
                    className="absolute w-full h-2 appearance-none bg-transparent pointer-events-none dual-slider z-20"
                  />
                  <input
                    type="range"
                    min="0"
                    max="10000"
                    step="100"
                    value={budgetMax}
                    onChange={handleMaxChange}
                    className="absolute w-full h-2 appearance-none bg-transparent pointer-events-none dual-slider z-30"
                  />
                </div>
                <style jsx>{`
                  .dual-slider::-webkit-slider-thumb {
                    pointer-events: auto;
                    appearance: none;
                    width: 20px;
                    height: 20px;
                    border-radius: 50%;
                    background: #fff;
                    border: 3px solid #8A7EC4;
                    cursor: pointer;
                    box-shadow: 0 0 10px rgba(138, 126, 196, 0.5);
                  }
                `}</style>
              </div>
            </div>
          )}

          {/* Adım 3: Filtreler */}
          {step === 3 && (
            <div className="w-full animate-in fade-in slide-in-from-right-4 duration-500">
              <h3 className="text-xl font-semibold mb-6 text-center text-brand-light">Hassasiyetler & Filtreler</h3>
              <div className="flex flex-wrap gap-3 justify-center">
                {filterOptions.map(filter => {
                  const isSelected = filters.includes(filter);
                  return (
                    <button
                      key={filter}
                      onClick={() => handleFilterToggle(filter)}
                      className={`px-5 py-3 rounded-full border transition-all flex items-center gap-2 ${
                        isSelected 
                          ? "bg-brand-purple border-brand-purple text-brand-deep shadow-[0_0_15px_rgba(138,126,196,0.4)] font-semibold" 
                          : "bg-brand-dark/40 border-brand-purple/10 text-brand-light/60 hover:bg-brand-dark/60 hover:text-brand-light"
                      }`}
                    >
                      {isSelected && <Check className="w-4 h-4" />}
                      {filter}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          <div className="mt-10 w-full flex justify-between items-center pt-6 border-t border-brand-purple/10">
            <div className="flex gap-2">
              {[1, 2, 3].map(i => (
                <div 
                  key={i} 
                  className={`w-2 h-2 rounded-full ${i === step ? "bg-brand-purple w-6" : "bg-brand-purple/20"} transition-all duration-300`}
                />
              ))}
            </div>
            <button 
              onClick={handleNext}
              disabled={
                (step === 1 && !skinType)
              }
              className="flex items-center gap-2 px-6 py-3 bg-brand-purple text-brand-deep rounded-full font-bold hover:bg-brand-accent disabled:opacity-30 disabled:cursor-not-allowed transition-colors shadow-[0_0_15px_rgba(138,126,196,0.3)]"
            >
              {step === 3 ? "Tamamla" : "Devam Et"} 
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
