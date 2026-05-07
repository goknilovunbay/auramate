import json
import os
import glob
import sqlite3
import re

def clean_data():
    db_file = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    scrapers_dir = os.path.join(os.path.dirname(__file__), "scrapers")
    
    if not os.path.exists(db_file):
        print("Veritabanı bulunamadı.")
        return
        
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    badges = ["Flaş Ürün", "Birlikte Al Kazan", "En Çok Favorilenen", "Sponsorlu", "Kargo Bedava", "Tükendi", "Avantajlı", "Yeni"]
    brands_to_check = ["CeraVe", "La Roche Posay", "Garnier", "Bioderma", "L'Oreal", "The Purest Solutions", "Simple", "Neutrogena", "Vichy", "Avene", "Nivea", "Diadermine", "Clinique", "Cosmed", "Maruderm", "Licape", "Glow Recipe", "The Ordinary", "Sinoz", "Dermoskin", "Bepanthol", "Isana", "Balea"]
    
    scraped_files = glob.glob(os.path.join(scrapers_dir, "scraped_*.json"))
    
    if not scraped_files:
        print("İçeri aktarılacak yeni scraped_*.json dosyası bulunamadı.")
        return
        
    total_new_products = 0
    
    for scraped_file in scraped_files:
        print(f"\nİşleniyor: {os.path.basename(scraped_file)}")
        with open(scraped_file, "r", encoding="utf-8") as f:
            scraped = json.load(f)
            
        new_products = 0
        for item in scraped:
            raw_name = item.get("name", "")
            
            real_brand = "Bilinmeyen Marka"
            for b in brands_to_check:
                if b.lower() in raw_name.lower() or b.lower() in item.get("brand", "").lower() or b.lower() in str(item.get("price", "")).lower():
                    real_brand = b
                    break
                    
            if real_brand == "Bilinmeyen Marka":
                words = raw_name.split()
                if len(words) > 2:
                    if words[0] in ["Flaş", "Birlikte", "En", "Sponsorlu", "Hızlı"]:
                        real_brand = " ".join(words[2:4])
                    else:
                        real_brand = " ".join(words[0:2])
                        
            price_text = str(item.get("price", "350"))
            nums = re.findall(r"\d+", price_text.replace(".", "").split(",")[0])
            price = int(nums[0]) if nums else 350
            
            clean_title = raw_name
            for badge in badges:
                clean_title = clean_title.replace(badge, "").replace("00", "")
            clean_title = clean_title.strip()
            
            # Check if exists in DB
            cursor.execute("SELECT id, image_url FROM products WHERE brand LIKE ? AND name LIKE ?", (f"%{real_brand}%", f"%{raw_name.split()[-1]}%"))
            exists = cursor.fetchone()
            
            scraped_img = item.get("image_url", "")
            
            if not exists:
                cursor.execute('''
                    INSERT INTO products (brand, name, price, image_url, product_url, category, user_insights, allergens_found, pros, cons)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    real_brand, clean_title, price, scraped_img, item.get("product_url", ""),
                    item.get("category", "Kozmetik"), "Otomatik kazınan ürün.", '[]', '[]', '[]'
                ))
                new_products += 1
                total_new_products += 1
            else:
                existing_id = exists[0]
                existing_img = exists[1]
                
                # Priority: Trendyol scraped images over Unsplash/Placeholders
                if scraped_img and ("dsmcdn.com" in scraped_img or "trendyol" in scraped_img):
                    if not existing_img or "unsplash" in existing_img or "placehold" in existing_img or "amazon" in existing_img:
                        cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (scraped_img, existing_id))
                
        conn.commit()
        print(f"-> Bu dosyadan {new_products} yeni ürün eklendi.")
        
        os.remove(scraped_file)
        
    conn.close()
    print(f"\n✅ TOPLAM {total_new_products} ürün temizlenip ana veritabanına eklendi!")

if __name__ == "__main__":
    clean_data()
