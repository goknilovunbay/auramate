import time
import os
import sys
import sqlite3

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

def analyze_scraped_details(product_name, details_text=""):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    
    if details_text:
        prompt = f"""
        Sen AuraMate isimli yapay zeka destekli dermatolojik asistan uygulamasının uzman analiz motorusun.
        Aşağıda Trendyol'dan çekilmiş bir kozmetik ürününün sayfa açıklamaları bulunuyor.
        
        Ürün Adı: {product_name}
        Ürün Detayları:
        {details_text[:3000]}
        
        Lütfen bu bilgileri klinik bir gözle analiz et. Ürünün hangi cilt tipine uygun olduğunu ve öne çıkan içeriklerini çok kısa, tek paragraflık net bir özet halinde yaz.
        """
    else:
        prompt = f"""
        Sen AuraMate isimli yapay zeka destekli dermatolojik asistan uygulamasının uzman analiz motorusun.
        Lütfen aşağıdaki kozmetik ürününü klinik bilgi birikimine dayanarak analiz et:
        
        Ürün Adı: {product_name}
        
        Lütfen bu ürünün hangi cilt tipine uygun olduğunu, formülasyonundaki bilinen öne çıkan içeriklerini ve dermatolojik etkilerini çok kısa, tek paragraflık net bir klinik özet halinde yaz. Kargo veya satıcı gibi konulardan bahsetme.
        """
        
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"AI Analiz Hatası: {e}")
        return "Yapay zeka analizi şu an yapılamadı."

def run_enricher():
    print("AuraMate Detay Zenginleştirici Bot (Enricher) başlatılıyor...")
    
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name, user_insights FROM products WHERE user_insights LIKE '%Otomatik kazınan ürün%'")
    to_process = cursor.fetchall()
    
    if not to_process:
        print("Zenginleştirilecek yeni ürün bulunamadı!")
        conn.close()
        return
        
    print(f"Zenginleştirilecek {len(to_process)} adet ürün bulundu. Analiz başlatılıyor...")
    
    for idx, product in enumerate(to_process):
        p_id = product["id"]
        p_name = product["name"]
        print(f"\n[{idx+1}/{len(to_process)}] Analiz ediliyor: {p_name[:50]}...")
        
        try:
            print("✅ Groq AI motoruna gönderiliyor...")
            ai_insight = analyze_scraped_details(p_name, "")
            print(f"🧠 AI Sonucu: {ai_insight[:120]}...")
            
            cursor.execute("UPDATE products SET user_insights = ? WHERE id = ?", (ai_insight, p_id))
            conn.commit()
                
        except Exception as e:
            print(f"Hata oluştu: {e}")
            
        time.sleep(1)
        
    conn.close()
    print("\n✅ TÜM ÜRÜNLER BAŞARIYLA ZENGİNLEŞTİRİLDİ VE AI İLE ANALİZ EDİLDİ!")

if __name__ == "__main__":
    run_enricher()
