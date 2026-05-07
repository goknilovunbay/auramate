import os
import json
import sqlite3
import docx
import sys
import time

# To use gemini_service
sys.path.append(os.path.dirname(__file__))
from gemini_service import genai, GEMINI_API_KEY

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT,
            name TEXT,
            category TEXT,
            price REAL,
            image_url TEXT,
            ingredients TEXT,
            match_score INTEGER,
            user_insights TEXT,
            allergens_found TEXT,
            pros TEXT,
            cons TEXT,
            ai_summary TEXT
        )
    ''')
    
    # Create raw_reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            raw_text TEXT,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    conn.commit()
    
    # Import products from JSON if the table is empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        json_path = os.path.join(os.path.dirname(__file__), "data", "products.json")
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                products = json.load(f)
                for p in products:
                    allergens = json.dumps(p.get('allergens_found', []))
                    pros = json.dumps(p.get('pros', []))
                    cons = json.dumps(p.get('cons', []))
                    
                    cursor.execute('''
                        INSERT INTO products (brand, name, category, price, image_url, ingredients, match_score, user_insights, allergens_found, pros, cons, ai_summary)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        p.get('brand'), p.get('name'), p.get('category'), p.get('price'), 
                        p.get('image_url'), p.get('ingredients'), p.get('match_score'), p.get('user_insights'),
                        allergens, pros, cons, p.get('ai_summary')
                    ))
            conn.commit()
            print(f"Imported {len(products)} products from JSON.")
    
    conn.close()

def analyze_reviews(text, product_name):
    if not GEMINI_API_KEY:
        return "Yapay zeka anahtarı eksik."
        
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = f"""
Sen AuraMate'sin. Kullanıcının Güzelliğinin En Yakın Arkadaşısın.
Aşağıda "{product_name}" ürünü için toplanmış kullanıcı değerlendirmeleri (yorumlar) var.
Lütfen bu yorumları analiz et ve bu ürün hakkında 2-3 cümlelik, samimi ve dürüst bir "Kullanıcı Deneyimleri" özeti çıkar.
Çıktı sadece senin özet metnin olmalı.

Yorumlar:
{text[:4000]}
"""
    try:
        response = model.generate_content([prompt])
        return response.text.strip()
    except Exception as e:
        print(f"AI Error: {e}")
        return None

def process_docx_files():
    folder_path = "/Users/zeynepersoz/Desktop/auramate_yorum"
    if not os.path.exists(folder_path):
        print("Yorum klasörü bulunamadı.")
        return

    conn = get_db_connection()
    cursor = conn.cursor()
    
    for filename in os.listdir(folder_path):
        if filename.endswith(".docx"):
            file_path = os.path.join(folder_path, filename)
            try:
                doc = docx.Document(file_path)
                full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
                
                if not full_text:
                    continue
                
                # Assume first line is the product name (or close to it)
                product_name_header = full_text[0]
                
                # Fetch all products to do a soft match
                cursor.execute("SELECT id, brand, name, user_insights FROM products")
                all_products = cursor.fetchall()
                
                matched_product = None
                for p in all_products:
                    brand_name = f"{p['brand']} {p['name']}".lower().replace("  ", " ")
                    header_lower = product_name_header.lower()
                    if p['name'].lower() in header_lower or header_lower in brand_name or p['brand'].lower() in header_lower:
                        # Quick heuristic: if it matches brand and name somewhat
                        matched_product = p
                        break
                
                if matched_product:
                    product_id = matched_product['id']
                    db_name = f"{matched_product['brand']} {matched_product['name']}"
                    existing_insights = matched_product['user_insights']
                    
                    print(f"Found product in DB: {db_name} (from docx: {product_name_header})")
                    
                    raw_reviews_text = "\\n".join(full_text)
                    
                    # Save raw reviews if not already there
                    cursor.execute("SELECT COUNT(*) FROM product_reviews WHERE product_id = ?", (product_id,))
                    if cursor.fetchone()[0] == 0:
                        cursor.execute("INSERT INTO product_reviews (product_id, raw_text) VALUES (?, ?)", (product_id, raw_reviews_text))
                        conn.commit()
                    
                    # Analyze if insights missing or empty
                    if not existing_insights or "Yapay zeka analizi" in existing_insights or "Henüz" in existing_insights:
                        print(f"Analyzing reviews for {db_name}...")
                        summary = analyze_reviews(raw_reviews_text, db_name)
                        if summary:
                            cursor.execute("UPDATE products SET user_insights = ? WHERE id = ?", (summary, product_id))
                            conn.commit()
                            print(f"Saved AI insights for {db_name}.")
                        time.sleep(2) # Prevent rate limits
                else:
                    print(f"Product not found in DB for docx header: {product_name_header}")
            
            except Exception as e:
                print(f"Error processing {filename}: {e}")
                
    conn.close()

if __name__ == "__main__":
    print("Veritabanı başlatılıyor...")
    init_db()
    print("Yorum dosyaları işleniyor ve analiz ediliyor...")
    process_docx_files()
    print("İşlem tamamlandı!")
