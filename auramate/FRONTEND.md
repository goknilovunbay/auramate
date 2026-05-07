# AuraMate - Frontend Documentation

## Genel Bakış
Frontend projesi Next.js 14+ (App Router) ile React tabanlı modern bir web uygulaması olarak tasarlanmıştır. Estetik olarak "Kozmik Leylak / Glassmorphism" teması benimsenmiştir.

## Mimari & Teknolojiler
- **Framework:** Next.js
- **Stil:** Tailwind CSS v4
- **State Yönetimi:** Local React State (`useState`, `useEffect`) ve tarayıcı belleği (`localStorage`) kullanılmıştır. Kullanıcı giriş sistemi (Auth) olmadığı için Favoriler, Geçmiş ve Profil testleri tarayıcıya özgüdür.
- **İkonlar:** `lucide-react`
- **Markdown Desteği:** `react-markdown` ve `remark-gfm` paketleri ile chatbot mesajlarında gelişmiş tablolar ve kalın yazılar render edilir.

## Temel Sayfalar
- `/` (Ana Sayfa): Ürün filtreleme ve Heuristic eşleşme skoruyla öneri listesini gösterir.
- `/analysis`: Çok adımlı, dinamik "Cilt Analizi" anketidir. 
- `/favorites`: Kullanıcının sağ alt köşeden kalp ikonuna basarak eklediği favori ürünleri saklar.
- `/history`: Kullanıcının tıkladığı, incelediği ürünlerin izini sürer.

## Kurulum
```bash
cd frontend/web
npm install
npm run dev
```
