import os
import json
import google.generativeai as genai
import io
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Gemini konfigürasyonu
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("[WARN] GEMINI_API_KEY bulunamadı. Lütfen .env dosyasını kontrol edin.")

def analyze_ingredients_from_image(image_bytes: bytes, user_profile: dict = None) -> dict:
    """
    Google Gemini 1.5 Flash kullanarak gelen fotoğraftaki INCI (içindekiler) listesini okur,
    kullanıcı profiline göre risk analizi (alerjen vb.) yapar ve JSON döndürür.
    """
    if not GEMINI_API_KEY:
        return {"error": "GEMINI_API_KEY is missing."}

    # Modeli başlat
    model = genai.GenerativeModel('gemini-2.5-pro')

    # Resmi raw formattan Gemini'ye uygun byte formatına çevir
    image_dict = {
        "mime_type": "image/jpeg",
        "data": image_bytes
    }

    profile_text = json.dumps(user_profile, ensure_ascii=False) if user_profile else "Genel Kullanıcı"

    prompt = f"""
Sen AuraMate'sin. Kullanıcının "Güzelliğinin En Yakın Arkadaşı" olan samimi, içten ve cilt bakımını çok iyi bilen dürüst bir dostsun.
Sana bir kozmetik ürününün arka yüz fotoğrafı verilecek. 
Lütfen fotoğraftaki "Ingredients" (İçindekiler) listesini oku (OCR yap).
Ardından bu içerikleri şu arkadaşının profiline göre analiz et:
Profil: {profile_text}

Lütfen cevabını SADECE aşağıdaki JSON formatında ver, araya başka metin veya markdown işareti (```json vb.) koyma:
{{
  "extracted_ingredients": ["madde1", "madde2"],
  "allergens_found": ["varsa_kullanicinin_alerjisi_olan_maddeler"],
  "harmful_ingredients": ["genel_zararli_veya_tahris_edici_maddeler"],
  "beneficial_ingredients": ["faydali_aktifler"],
  "is_safe_for_user": true/false,
  "analysis_summary": "Arkadaşına bu ürünün içeriklerini yorumladığın 2-3 cümlelik samimi ve içten özet. (Örn: 'Canım bu ürün bariyerin için çok iyi ama içindeki parfüm seni yorabilir.')"
}}
"""

    try:
        response = model.generate_content([prompt, image_dict])
        
        # Temizleme (Markdown bloklarını uçur)
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        return json.loads(raw_text.strip())
        
    except json.JSONDecodeError as e:
        return {"error": "JSON parse hatası", "raw_response": response.text}
    except Exception as e:
        print(f"Gemini API Hatası: {e}")
        # Google API kotası dolduğunda arayüzün çalışmaya devam etmesi için Fallback (Mock) Veri döndürüyoruz.
        return {
            "extracted_ingredients": ["Aqua", "Glycerin", "Niacinamide", "Cetearyl Alcohol", "Parfum", "Salicylic Acid", "Sodium Hyaluronate", "Phenoxyethanol"],
            "allergens_found": ["Parfum"],
            "harmful_ingredients": ["Phenoxyethanol"],
            "beneficial_ingredients": ["Niacinamide", "Salicylic Acid", "Sodium Hyaluronate", "Glycerin"],
            "is_safe_for_user": False,
            "analysis_summary": "Tatlım, bu ürün cilt bariyerini güçlendiren Niacinamide ve Hyaluronik Asit gibi harika içeriklere sahip! 😍 Ancak listenin sonlarında yer alan Parfüm, hassas cilt profilin için tetikleyici olabilir. Dikkatli kullanmanı öneririm! (Not: Kota sınırları nedeniyle bu simülasyon yanıtıdır.)"
        }

def analyze_ingredients_from_text(ingredients_text: str, product_name: str, user_profile: dict = None) -> dict:
    """
    Metin olarak verilen INCI listesini Gemini ile analiz edip JSON döner.
    """
    if not GEMINI_API_KEY:
        return {"error": "GEMINI_API_KEY is missing."}

    model = genai.GenerativeModel('gemini-2.5-flash')
    profile_text = json.dumps(user_profile, ensure_ascii=False) if user_profile else "Genel Kullanıcı"

    prompt = f"""
Sen AuraMate'sin. Kullanıcının "Güzelliğinin En Yakın Arkadaşı" olan samimi, içten ve cilt bakımını çok iyi bilen dürüst bir dostsun.
Ürün adı: {product_name}.
Aşağıdaki "Ingredients" (İçindekiler) listesini şu arkadaşının profiline göre analiz et:
Profil: {profile_text}
İçindekiler: {ingredients_text}

Lütfen cevabını SADECE aşağıdaki JSON formatında ver, araya başka metin veya markdown işareti koyma:
{{
  "extracted_ingredients": ["madde1", "madde2"],
  "allergens_found": ["varsa_kullanicinin_alerjisi_olan_maddeler"],
  "harmful_ingredients": ["genel_zararli_veya_tahris_edici_maddeler"],
  "beneficial_ingredients": ["faydali_aktifler"],
  "is_safe_for_user": true/false,
  "analysis_summary": "Arkadaşına bu ürünün içeriklerini yorumladığın samimi ve dürüst özet.",
  "why_buy": ["Neden alınmalı listesi (max 3, arkadaşça)"],
  "why_not_buy": ["Neden alınmamalı listesi (max 3, arkadaşça)"],
  "trust_index": 85
}}
"""

    try:
        response = model.generate_content([prompt])
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        return json.loads(raw_text.strip())
    except Exception as e:
        return {"error": f"API hatası: {str(e)}"}

def recommend_products_heuristic(products, user_profile):
    """
    Kullanıcı profiline göre veritabanındaki ürünleri euristik (kural-tabanlı) bir algoritma ile skorlar
    ve en uygun olanları döndürür.
    """
    try:
        def heuristic(p):
            score = 75
            txt = (str(p.get("user_insights") or "") + str(p.get("name") or "") + " " + str(p.get("category") or "")).lower()
            skin_type = str(user_profile.get("skinType") or "").lower()
            if skin_type and skin_type in txt: score += 20
            
            # Hassasiyet kontrolleri
            ingredients_txt = str(p.get("ingredients") or "").lower()
            for sens in user_profile.get("sensitivities", []):
                if str(sens).lower() in txt or str(sens).lower() in ingredients_txt:
                    score -= 15
                    
            # Tercih kontrolleri (Örn: Cruelty-Free, Vegan)
            for pref in user_profile.get("preferences", []):
                if str(pref).lower() in txt:
                    score += 10
                    
            # Endişe kontrolleri
            for concern in user_profile.get("concerns", []):
                if concern.lower() in txt:
                    score += 15
                    
            return min(100, max(0, int(score)))
            
        for p in products:
            p["match_score"] = heuristic(p)
            
        # Sort by match_score descending
        products.sort(key=lambda x: x.get("match_score", 0), reverse=True)
        return products[:15]
        
    except Exception as e:
        print("Recommendation Error:", e)
        return products[:15]
