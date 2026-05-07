import os
import sqlite3
import json
import sys
import time

sys.path.append(os.path.dirname(__file__))
from gemini_service import genai, GEMINI_API_KEY

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def analyze_pros_cons(text, product_name):
    if not GEMINI_API_KEY:
        return None
        
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""
Sen AuraMate'sin. Aşağıda "{product_name}" ürünü için toplanmış kullanıcı değerlendirmeleri (yorumlar) var.
Senden isteğim, bu yorumları analiz edip şu iki listeyi çıkarman:
1. "pros": En sık tekrar eden olumlu yorumlar (ürünle ilgili en çok beğenilen özellikler, 2-3 madde).
2. "cons": En sık tekrar eden kötü yorumlar, ürünün dokusu/etkisiyle ilgili kronik şikayetler ve özellikle üründe istenmeyen bir içerik/alerjen vurgulanmışsa bunu belirten uyarılar (2-3 madde).

LÜTFEN SADECE AŞAĞIDAKİ GİBİ GEÇERLİ BİR JSON FORMATINDA YANIT VER. Başka hiçbir açıklama yazma:
{{
    "pros": ["Madde 1", "Madde 2"],
    "cons": ["Madde 1", "Madde 2"]
}}

Yorumlar:
{text[:4000]}
"""
    try:
        response = model.generate_content([prompt])
        text_resp = response.text.strip()
        # Remove markdown code blocks if any
        if text_resp.startswith("```json"):
            text_resp = text_resp[7:-3].strip()
        elif text_resp.startswith("```"):
            text_resp = text_resp[3:-3].strip()
            
        data = json.loads(text_resp)
        return data
    except Exception as e:
        print(f"AI Error for {product_name}: {e}\nRaw Response: {response.text if 'response' in locals() else 'None'}")
        return None

def update_reviews_pros_cons():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all products that have raw reviews
    cursor.execute('''
        SELECT p.id, p.name, r.raw_text 
        FROM products p 
        JOIN product_reviews r ON p.id = r.product_id
    ''')
    reviews = cursor.fetchall()
    
    for row in reviews:
        product_id = row['id']
        name = row['name']
        raw_text = row['raw_text']
        
        print(f"Analyzing pros/cons for {name}...")
        result = analyze_pros_cons(raw_text, name)
        
        if result and 'pros' in result and 'cons' in result:
            pros_json = json.dumps(result['pros'])
            cons_json = json.dumps(result['cons'])
            
            cursor.execute("UPDATE products SET pros = ?, cons = ? WHERE id = ?", (pros_json, cons_json, product_id))
            conn.commit()
            print(f"Updated pros/cons for {name}")
        else:
            print(f"Failed to extract pros/cons for {name}")
            
        time.sleep(2) # rate limit
        
    conn.close()

if __name__ == "__main__":
    print("Pros/Cons analizi başlıyor...")
    update_reviews_pros_cons()
    print("İşlem tamamlandı!")
