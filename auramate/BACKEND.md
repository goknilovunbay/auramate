# AuraMate - Backend Documentation

## Genel Bakış
Backend servisi Python FastAPI kullanılarak geliştirilmiştir. Amacı veritabanı yönetimi, veri kazıma (scraping) ve AI servisleri ile frontend arasında güvenli bir köprü oluşturmaktır.

## Temel Bileşenler
- **`main.py`:** API endpointlerinin tanımlandığı ana dosyadır.
  - `/api/v1/recommend`: Profil verilerine göre veritabanından ürün filtreler ve Heuristic algoritma ile skorlar.
  - `/api/v1/consultation`: Kullanıcının Chatbot üzerinden sorduğu sorulara yanıt verir.
  - `/api/v1/analyze/profile`: Cilt testi tamamlandığında genel bir değerlendirme döndürür.
- **Scrapers (`/scrapers`):** `trendyol_scraper.py` gibi betikler kullanılarak E-ticaret platformlarından kozmetik verileri, ürün fiyatları ve yorumları Playwright vasıtasıyla toplanır.
- **Veritabanı (`auramate.db`):** Hızlı, yerel ve ilişkisel veri depolama için SQLite kullanılmıştır. `products` tablosu ürünün temizlenmiş metin verilerini, AI özetlerini, içerik listesini ve geçmiş yorum analizlerini saklar.

## Kurulum
```bash
python -m venv venv
source venv/bin/activate  # Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
