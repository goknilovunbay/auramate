# AuraMate - AI Service Documentation

## Genel Bakış
AuraMate AI Servis katmanı, kullanıcıların girdiği cilt profili ve arama sorgularına göre en iyi ürünleri getirmek ve analiz etmekten sorumludur. `gemini_service.py` ve `groq_service.py` olmak üzere iki temel motordan oluşur.

## 1. Gemini Service (`gemini_service.py`)
Google'ın Gemini 1.5 Pro modeli ile entegre çalışır. Temel görevleri:
- **Görsel Analizi:** Kullanıcının yüklediği ürün arka yüzündeki "Ingredients" (İçindekiler) listesini OCR ile okur ve risk analizi yapar.
- **Heuristic Tavsiye Motoru:** (`recommend_products_heuristic`) Veritabanından gelen ürünleri, kullanıcı profiline göre (kuru/yağlı cilt, alerjen eşleşmeleri vb.) belirli kurallar çerçevesinde skorlar (% Uyum Skoru) ve en iyi eşleşenleri öne çıkarır.

## 2. Groq Service (`groq_service.py`)
Groq'un ultra hızlı LLaMA 3 modelleri ile entegredir. Temel görevleri:
- **Uzman Chatbot:** Kullanıcıların cilt sorularına ve spesifik sorunlarına (akne, leke) dermatolog titizliğinde yanıt verir. Markdown formatında (tablolar, listeler) geri dönüş yapar.
- **Kullanıcı Yorumu Analizi:** E-ticaret sitelerinden çekilen kullanıcı yorumlarını okuyarak ürünün gerçek dünyadaki hissiyatını (örn: "Hızlı emiliyor", "Sivilce yaptı") özetler.
- **İçerik Eksileri ve Artıları (Pros/Cons):** Ürünlerin içerik listesini inceleyip, kullanıcının faydasına olanları "Artı", riskli olanları "Eksi" olarak tespit eder.
