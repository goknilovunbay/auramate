#!/bin/bash

# Çalıştırılan dosyanın bulunduğu klasöre git (Finder'dan çift tıklandığında doğru dizinde olmak için)
cd "$(dirname "$0")"

echo "====================================="
echo "💄 AuraMate AI Başlatılıyor..."
echo "====================================="

echo "📦 1/2: Backend (FastAPI) Başlatılıyor..."
cd backend
source venv/bin/activate 2>/dev/null || echo "Uyarı: venv bulunamadı, sistem Python'u kullanılıyor."
python3 -m uvicorn main:app --host 0.0.0.0 --port 8005 --reload &
BACKEND_PID=$!
cd ..

echo "🎨 2/2: Frontend (Next.js) Başlatılıyor..."
cd frontend/web
npm run dev &
FRONTEND_PID=$!
cd ../..

echo "====================================="
echo "✅ AuraMate başarıyla başlatıldı!"
echo "📍 Frontend: http://localhost:3005"
echo "⚙️  Backend:  http://localhost:8005/docs"
echo "====================================="
echo "Çıkış yapmak ve sunucuları kapatmak için bu terminal penceresinde CTRL+C'ye basın."

# CTRL+C yakalayıcı (Temiz kapanış için)
trap "echo '\nKapatılıyor...'; kill $BACKEND_PID; kill $FRONTEND_PID; exit 0" SIGINT SIGTERM

# Scriptin kapanmasını engellemek için bekle
wait
