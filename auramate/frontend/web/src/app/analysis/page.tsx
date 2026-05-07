"use client";

import { useState } from "react";
import { Sparkles, ArrowRight, Loader2, CheckCircle2 } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";

const QUIZ_QUESTIONS = [
  {
    id: "q1",
    section: "Bölüm 1: Hidrasyon ve Sebum Dengesi",
    question: "Sabah uyandığınızda cildinizde en çok hangisini hissediyorsunuz?",
    options: [
      { text: "Gerginlik, donukluk ve bazen beyaz deri döküntüleri.", value: "Kuru ve nemsiz" },
      { text: "Burnum ve alnım yağlı bir tabaka ile kaplı ama yanaklarım kuru.", value: "T-bölgesi yağlı (Karma)" },
      { text: "Tüm yüzümde belirgin bir yağlılık ve parmakla hissedilir sebum.", value: "Tamamen yağlı" },
      { text: "Yumuşak, esnek ve dengeli bir his.", value: "Dengeli" }
    ]
  },
  {
    id: "q2",
    section: "Bölüm 1: Hidrasyon ve Sebum Dengesi",
    question: "Gün ortasında (saat 14:00 civarı) makyajınızın veya güneş kreminizin durumu nedir?",
    options: [
      { text: "Cildim ürünü tamamen emmiş, çizgilerde birikme ve pullanma yapmış.", value: "Çok kuru, emiyor" },
      { text: "T bölgemde (alın, burun) makyajım akmış ama yanaklarımda hala yerinde.", value: "Sadece T bölgesinde sebum fazlası" },
      { text: "Yüzümdeki parlama nedeniyle makyajım tamamen bozulmuş veya akmış.", value: "Aşırı sebum üretimi" },
      { text: "Hala sabah sürdüğüm gibi taze ve yerinde duruyor.", value: "Dengeli tutulum" }
    ]
  },
  {
    id: "q3",
    section: "Bölüm 2: Bariyer Sağlığı ve Hassasiyet",
    question: "Yeni bir ürün denediğinizde cildiniz genelde nasıl tepki verir?",
    options: [
      { text: "Hemen bir yanma veya batma hissi oluşur.", value: "Çok hassas, bozuk bariyer" },
      { text: "Bazen kızarır ama 1-2 saate geçer.", value: "Hafif reaktif" },
      { text: "Genelde bir sorun yaşamam, sadece çok yoğun içeriklerde kaşınır.", value: "Normal dayanıklılık" },
      { text: "Cildim çok dayanıklıdır, ne sürsem kabul eder.", value: "Çok dayanıklı" }
    ]
  },
  {
    id: "q4",
    section: "Bölüm 2: Bariyer Sağlığı ve Hassasiyet",
    question: "Güneşe çıktıktan veya sıcak bir duştan sonra cildinizin rengi ne olur?",
    options: [
      { text: "Anında domates gibi kızarır ve saatlerce geçmez.", value: "Rozasea / Yüksek kızarıklık eğilimi" },
      { text: "Hafif pembeleşir, biraz gerilir.", value: "Hafif hassasiyet" },
      { text: "Çok hafif bir renk değişimi olur ama rahatsız etmez.", value: "Normal tepki" },
      { text: "Hiçbir hassasiyet hissetmem.", value: "Dirençli" }
    ]
  },
  {
    id: "q5",
    section: "Bölüm 3: Gözenek ve Akne Eğilimi",
    question: "Siyah noktalarınız ve gözenekleriniz en çok nerelerde yoğunlaşıyor?",
    options: [
      { text: "Gözeneklerim neredeyse görünmeyecek kadar küçük, siyah noktam yok.", value: "Sıkı gözenekli" },
      { text: "Sadece burun üzerinde yoğun siyah noktalarım ve geniş gözeneklerim var.", value: "Lokal gözenek problemi" },
      { text: "Tüm yüzümde (yanaklar dahil) gözeneklerim açık ve sık sık beyaz uçlu sivilceler çıkıyor.", value: "Geniş gözenek, akneye meyilli" },
      { text: "Gözeneklerim fark ediliyor ama rahatsız edici boyutta değiller.", value: "Normal gözenek görünümü" }
    ]
  },
  {
    id: "q6",
    section: "Bölüm 3: Gözenek ve Akne Eğilimi",
    question: "Stresli anlarda cildiniz nasıl değişir?",
    options: [
      { text: "Daha çok kurur ve cansızlaşır.", value: "Streste kuruma" },
      { text: "Çenemde veya alnımda 1-2 tane ağrılı sivilce çıkar.", value: "Hormonal/Stres kaynaklı lokal akne" },
      { text: "Büyük patlamalar yaşarım, cildim kontrolsüzce yağlanır.", value: "Streste aşırı sebum ve kistik akne" },
      { text: "Pek bir değişim gözlemlemem.", value: "Dirençli" }
    ]
  },
  {
    id: "q7",
    section: "Bölüm 4: Yaşam Tarzı ve Çevresel Faktörler",
    question: "Gün içinde ne kadar su tüketiyorsunuz ve beslenme alışkanlığınız nasıl?",
    options: [
      { text: "Az su içerim, cildim içten nemsiz hissediyor.", value: "Dehidrate ve yetersiz beslenme" },
      { text: "Standart su tüketimi, paketli gıdaları bazen tüketirim.", value: "Ortalama alışkanlıklar" },
      { text: "Yağlı ve şekerli gıdalarla aram iyidir, cildim hemen kusar.", value: "Yüksek glisemik indeks, toksik atılım" },
      { text: "Sağlıklı beslenirim ve bol su içerim.", value: "Sağlıklı yaşam tarzı" }
    ]
  },
  {
    id: "q8",
    section: "Bölüm 4: Yaşam Tarzı ve Çevresel Faktörler",
    question: "Yaşadığınız şehrin havası ve gün içindeki maruziyetiniz nedir?",
    options: [
      { text: "Çok kuru ve klimalı ofis ortamındayım.", value: "Kuru ve klimalı ortam" },
      { text: "Şehir kirliliği yoğun bir yerde yaşıyorum.", value: "Yüksek çevre kirliliği" },
      { text: "Nemli ve sıcak bir iklimdeyim.", value: "Nemli ve sıcak ortam" },
      { text: "Temiz havalı, dengeli bir ortamdayım.", value: "Temiz ve dengeli ortam" }
    ]
  },
  {
    id: "skinTone",
    section: "Son Adımlar: Estetik Tercihler",
    question: "Cilt tonunuz hangisine daha yakın?",
    options: [
      { text: "Çok Açık / Porselen (Fair)", value: "Çok Açık" },
      { text: "Açık / Buğday (Light)", value: "Açık" },
      { text: "Orta / Esmer (Medium)", value: "Orta" },
      { text: "Bronz (Tan)", value: "Bronz" },
      { text: "Koyu (Deep)", value: "Koyu" },
      { text: "Çok Koyu (Rich)", value: "Çok Koyu" }
    ]
  },
  {
    id: "preferences",
    section: "Son Adımlar: Estetik Tercihler",
    question: "Özel ürün tercihleriniz var mı? (Birden fazla seçebilirsiniz)",
    multi: true,
    options: [
      { text: "Vegan", value: "Vegan" },
      { text: "Hayvan Dostu (Cruelty-Free)", value: "Cruelty-Free" },
      { text: "Çevre Dostu (Eco-Friendly)", value: "Çevre Dostu" },
      { text: "Glütensiz (Gluten-Free)", value: "Gluten-Free" },
      { text: "Farketmez, temiz içerikli olsun yeter", value: "Yok" }
    ]
  }
];

export default function AnalysisPage() {
  const router = useRouter();
  const [currentStep, setCurrentStep] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string | string[]>>({});
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleSelect = (qId: string, value: string, isMulti: boolean) => {
    if (isMulti) {
      setAnswers(prev => {
        const current = (prev[qId] as string[]) || [];
        if (value === "Yok") return { ...prev, [qId]: ["Yok"] }; // Clear others, check Yok
        
        if (current.includes(value)) {
          const newArr = current.filter(v => v !== value);
          if (newArr.length === 0) return { ...prev, [qId]: [] };
          return { ...prev, [qId]: newArr };
        } else {
          return { ...prev, [qId]: [...current.filter(v => v !== "Yok"), value] };
        }
      });
    } else {
      setAnswers(prev => ({ ...prev, [qId]: value }));
    }
  };

  const handleNext = async () => {
    if (currentStep < QUIZ_QUESTIONS.length - 1) {
      setCurrentStep(curr => curr + 1);
    } else {
      // Finish quiz
      setLoading(true);
      try {
        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";
        const response = await fetch(`${API_URL}/analyze/profile`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ answers })
        });
        const data = await response.json();
        setResult(data);
        
        // Save to LocalStorage to sync with Dashboard
        const savedProfile = JSON.parse(localStorage.getItem("auramate_profile") || "{}");
        const updatedProfile = {
          ...savedProfile,
          skinType: data.skinType,
          skinTone: answers["skinTone"],
          concerns: data.concerns || [],
          sensitivities: data.sensitivities || [],
          preferences: answers["preferences"] || []
        };
        localStorage.setItem("auramate_profile", JSON.stringify(updatedProfile));
        
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
  };

  const question = QUIZ_QUESTIONS[currentStep];
  const canProceed = answers[question.id] && (Array.isArray(answers[question.id]) ? (answers[question.id] as string[]).length > 0 : true);

  if (result) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[80vh] animate-in fade-in zoom-in duration-500">
        <div className="absolute top-[20%] left-[20%] w-[40%] h-[40%] rounded-full bg-brand-accent opacity-20 blur-[100px] pointer-events-none" />
        
        <div className="glass-panel max-w-2xl w-full p-10 rounded-3xl text-center relative z-10 border border-brand-purple/30">
          <div className="w-20 h-20 bg-brand-purple/20 rounded-full flex items-center justify-center mx-auto mb-6">
            <Sparkles className="w-10 h-10 text-brand-accent" />
          </div>
          <h1 className="text-3xl font-bold text-brand-light mb-2">Analiz Tamamlandı!</h1>
          <p className="text-brand-purple font-medium text-lg mb-8">Senin Cilt Profilin: {result.skinType}</p>
          
          <div className="bg-brand-dark/50 p-6 rounded-2xl text-left border border-brand-purple/20 mb-8">
            <p className="text-brand-light/90 leading-relaxed italic text-lg">"{result.summary}"</p>
          </div>
          
          <div className="flex flex-wrap justify-center gap-2 mb-8">
            {result.concerns?.map((c: string) => (
              <span key={c} className="px-4 py-2 bg-red-500/10 text-red-300 border border-red-500/20 rounded-full text-sm font-semibold">{c}</span>
            ))}
            {result.sensitivities?.map((s: string) => (
              <span key={s} className="px-4 py-2 bg-yellow-500/10 text-yellow-300 border border-yellow-500/20 rounded-full text-sm font-semibold">{s} Yok</span>
            ))}
          </div>

          <button 
            onClick={() => router.push("/")}
            className="bg-brand-purple text-brand-deep px-8 py-4 rounded-xl font-bold hover:bg-brand-accent transition-colors shadow-lg hover:shadow-brand-purple/20 flex items-center gap-2 mx-auto"
          >
            Önerilerimi Gör <ArrowRight className="w-5 h-5" />
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[80vh] relative">
      <div className="absolute top-[10%] right-[10%] w-[30%] h-[30%] rounded-full bg-brand-purple opacity-20 blur-[120px] pointer-events-none" />
      
      <div className="w-full max-w-3xl">
        <div className="flex items-center gap-4 mb-8">
          {QUIZ_QUESTIONS.map((_, idx) => (
            <div key={idx} className="flex-1 h-2 rounded-full bg-brand-dark/50 overflow-hidden relative">
              <div 
                className="absolute top-0 left-0 h-full bg-brand-purple transition-all duration-500 ease-out"
                style={{ width: idx <= currentStep ? "100%" : "0%" }}
              />
            </div>
          ))}
        </div>

        <div className="glass-panel p-10 rounded-3xl border border-brand-purple/20 relative z-10 animate-in slide-in-from-right-8 fade-in duration-300" key={currentStep}>
          <div className="flex flex-col mb-6 border-b border-brand-purple/20 pb-4">
            <span className="text-brand-purple font-semibold text-xs tracking-wider uppercase">{question.section}</span>
            <span className="text-brand-accent font-bold text-sm mt-1">Soru {currentStep + 1} / {QUIZ_QUESTIONS.length}</span>
          </div>
          <h2 className="text-2xl md:text-3xl font-bold text-brand-light mb-8 leading-tight">{question.question}</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-10">
            {question.options.map(opt => {
              const isSelected = question.multi 
                ? (answers[question.id] as string[])?.includes(opt.value)
                : answers[question.id] === opt.value;
                
              return (
                <button
                  key={opt.value}
                  onClick={() => handleSelect(question.id, opt.value, question.multi || false)}
                  className={`p-6 rounded-2xl border text-left transition-all duration-200 flex items-start gap-4 group ${
                    isSelected 
                      ? "bg-brand-purple/10 border-brand-purple shadow-[0_0_15px_rgba(138,126,196,0.2)]" 
                      : "bg-brand-dark/30 border-brand-purple/10 hover:border-brand-purple/50 hover:bg-brand-dark/60"
                  }`}
                >
                  <div className={`w-6 h-6 mt-0.5 rounded-full border flex-shrink-0 flex items-center justify-center transition-colors ${
                    isSelected ? "bg-brand-purple border-brand-purple" : "border-brand-purple/30 group-hover:border-brand-purple/50"
                  }`}>
                    {isSelected && <CheckCircle2 className="w-4 h-4 text-brand-deep" />}
                  </div>
                  <span className={`text-lg font-medium ${isSelected ? "text-brand-light" : "text-brand-light/70 group-hover:text-brand-light/90"}`}>
                    {opt.text}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="flex justify-between items-center mt-8 pt-6 border-t border-brand-purple/20">
            <button 
              onClick={() => setCurrentStep(c => c - 1)}
              disabled={currentStep === 0 || loading}
              className="px-6 py-3 text-brand-light/60 hover:text-brand-light font-medium disabled:opacity-0 transition-colors"
            >
              Geri
            </button>
            <button 
              onClick={handleNext}
              disabled={!canProceed || loading}
              className="bg-brand-purple text-brand-deep px-8 py-3.5 rounded-xl font-bold flex items-center gap-2 hover:bg-brand-accent transition-all disabled:opacity-50 disabled:hover:scale-100 hover:scale-105"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : (
                <>
                  {currentStep === QUIZ_QUESTIONS.length - 1 ? "Analizi Tamamla" : "Sonraki Adım"} 
                  <ArrowRight className="w-5 h-5" />
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
