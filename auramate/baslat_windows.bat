@echo off
title AuraMate AI Starter
echo =====================================
echo 💄 AuraMate AI Baslatiliyor...
echo =====================================

echo 📦 1/2: Backend (FastAPI) Baslatiliyor...
cd backend
start cmd /k "title AuraMate Backend && (if exist venv\Scripts\activate call venv\Scripts\activate) && python -m uvicorn main:app --host 0.0.0.0 --port 8005 --reload"
cd ..

echo 🎨 2/2: Frontend (Next.js) Baslatiliyor...
cd frontend\web
start cmd /k "title AuraMate Frontend && npm run dev"
cd ..\..

echo =====================================
echo ✅ AuraMate basariyla baslatildi!
echo 📍 Frontend: http://localhost:3005
echo ⚙️  Backend:  http://localhost:8005/docs
echo =====================================
echo (Backend ve Frontend ayri pencerelerde acilmistir.)
pause
