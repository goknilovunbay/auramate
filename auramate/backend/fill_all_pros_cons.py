import os
import sqlite3
import json
import sys
import time
sys.path.append(os.path.dirname(__file__))

from groq_service import get_pool_client

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def generate_pros_cons(product):
    client = get_pool_client()
    if not client: return None
    
    prompt = f"""
Ürün: {product['brand']} {product['name']}
Kategori: {product['category']}
İçerik: {product['ingredients'] or 'Bilinmiyor'}

Lütfen yukarıdaki ürün verisine ve içeriğine dayanarak ürün için kozmetik/cilt bakımı odaklı:
1. "pros": En az 3 adet olumlu ve detaylı özellik (artılar). (Örn: Niasinamid içerdiği için leke karşıtıdır ve cildi aydınlatır)
2. "cons": En az 2 adet olumsuz olabilecek potansiyel özellik veya dikkat edilmesi gereken detay. (Örn: Parfüm içerir, hassas ciltler dikkat etmelidir)

Yanıtın sadece geçerli bir JSON olmalıdır. Markdown veya başka metin ekleme:
{{
  "pros": ["Artı 1", "Artı 2", "Artı 3"],
  "cons": ["Eksi 1", "Eksi 2"]
}}
"""
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_completion_tokens=300
        )
        text = completion.choices[0].message.content.strip()
        if text.startswith("```json"): text = text[7:-3]
        elif text.startswith("```"): text = text[3:-3]
        return json.loads(text.strip())
    except Exception as e:
        print(f"Error for {product['name']}: {e}")
        return None

def run():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Boş liste olanları veya NULL olanları çek
    cursor.execute("SELECT id, brand, name, category, ingredients FROM products WHERE pros='[]' OR pros IS NULL OR pros=''")
    products = cursor.fetchall()
    
    count = 0
    print(f"{len(products)} ürün için pros/cons üretilecek...")
    
    for p in products:
        print(f"Üretiliyor: {p['brand']} {p['name']}")
        res = generate_pros_cons(p)
        if res and "pros" in res and "cons" in res:
            try:
                pros_str = json.dumps(res['pros'], ensure_ascii=False)
                cons_str = json.dumps(res['cons'], ensure_ascii=False)
                cursor.execute("UPDATE products SET pros=?, cons=? WHERE id=?", (pros_str, cons_str, p['id']))
                conn.commit()
                count += 1
            except Exception as e:
                print("DB Update Error:", e)
        time.sleep(0.5) # rate limit için
        
    print(f"\nToplam {count} ürün başarıyla güncellendi!")

if __name__ == "__main__":
    run()
