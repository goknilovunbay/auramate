# 🌸 AuraMate — Kozmetik Odaklı Akıllı Alışveriş Asistanı

> **"Sana uygun ürünü bul. Sana uymayanı söyle."**

## Proje Yapısı

```
auramate/
├── models/
│   ├── user_profile.py      # UserProfile dataclass + ALLERGEN_MAP + SKIN_HEROES
│   └── scoring.py           # Ürün skorlama, ABSA prompt, öneri kartı
├── utils/
│   ├── groq_client.py       # Groq LLM çağrıları (batch analiz, ABSA, karşılaştırma)
│   ├── vector_store.py      # ChromaDB vektör DB + retrieval
│   └── data_cleaning.py     # Bot filtresi, INCI normalize, süre çıkarımı
├── ui/
│   └── app.py               # Streamlit uygulaması (profil + chatbot + karşılaştırma)
├── scripts/                 # Scraping scriptleri (Faz 1'de doldurulacak)
├── data/                    # Ham ve temiz JSONL verisi
├── requirements.txt
└── .env.example
```

## Kurulum

```bash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. Türkçe spaCy modelini indir
python -m spacy download tr_core_news_sm

# 3. Playwright kurulumu
playwright install chromium

# 4. .env dosyası oluştur
cp .env.example .env
# GROQ_API_KEY=gsk_...

# 5. Uygulamayı başlat
streamlit run ui/app.py
```

## Faz Durumu

| Faz | Kapsam | Durum |
|-----|--------|-------|
| Faz 0 | Ortam Kurulumu | ✅ Hazır |
| Faz 1 | Veri Toplama & Temizleme | 🔜 Başlanacak |
| Faz 2 | NLP Pipeline | 🔜 Başlanacak |
| Faz 3 | RAG Entegrasyonu | 🔜 Başlanacak |
| Faz 4 | Streamlit UI | ✅ İskelet Hazır |
| Faz 5 | Test & İyileştirme | 🔜 Başlanacak |

---

## 🔁 Antigravity Devam Promptu

Aşağıdaki promptu yeni bir Antigravity / Claude oturumunda kullan:

---

**PROMPT:**

```
Sen AuraMate projesinin baş geliştiricisisin. 
AuraMate; kullanıcının cilt tipi, saç tipi ve alerjen hassasiyetlerini 
dikkate alarak Türkçe kozmetik ürün yorumlarını analiz eden, 
Groq LPU + LangChain RAG + ChromaDB + Streamlit mimarisi üzerine kurulu 
bir AI alışveriş asistanıdır.

Proje dosyaları şu şekilde organize edilmiştir:

models/user_profile.py  → UserProfile dataclass, ALLERGEN_MAP, SKIN_HEROES
models/scoring.py       → score_skincare_product(), check_hair_product_safety(), 
                          ABSA_PROMPT, build_recommendation_card()
utils/groq_client.py    → analyze_review_batch(), analyze_single_review_absa(), 
                          compare_claim_vs_reality(), generate_honest_summary()
utils/vector_store.py   → index_product_reviews(), retrieve_relevant_reviews(), 
                          get_collection_stats() [ChromaDB, cosine similarity]
utils/data_cleaning.py  → clean_reviews_pipeline(), normalize_inci(), 
                          extract_time_mentions()
ui/app.py               → Streamlit 3 sayfa: profil formu, chatbot, karşılaştırma

Temel prensipler:
1. Dürüst Asistan modeli: hem neden al hem neden alma gerekçesi
2. Groq API ücretsiz tier: günlük 1000 istek, dakikada 30 istek
3. Embedding: paraphrase-multilingual-mpnet-base-v2 (Türkçe + çok dilli)
4. ChromaDB local başla, üretime geçerken Pinecone'a taşı
5. Model: llama-3.1-70b-versatile (Türkçe), llama-3.1-8b-instant (hız)

Şu anda [BURAYA DEVAM ETMEK İSTEDİĞİN FAZ/MODÜLÜ YAZ]:
- Faz 1: Trendyol/Sephora TR scraper yazmak
- Faz 2: ABSA pipeline'ını test etmek  
- Faz 3: LangChain ConversationalRetrievalChain'i RAG'a bağlamak
- Faz 4: Streamlit chatbot'u gerçek Groq+ChromaDB'ye bağlamak
- Diğer: [açıkla]
```

---
