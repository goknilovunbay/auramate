import json
import os
import urllib.parse
import re

def normalize_name(name):
    # Basit bir metin temizleme
    name = name.lower()
    name = re.sub(r'[^a-z0-9ğüşöçi ]', '', name)
    words = name.split()
    # Sadece anlamlı kelimeleri al
    key_words = [w for w in words if len(w) > 2 and w not in ["icin", "ml", "spf"]]
    return " ".join(key_words[:4]) # İlk 4 kelime benzersizliği sağlar

def run():
    db_file = os.path.join(os.path.dirname(__file__), "data", "products.json")
    if not os.path.exists(db_file):
        print("DB bulunamadı.")
        return
        
    with open(db_file, "r", encoding="utf-8") as f:
        products = json.load(f)

    print(f"Başlangıç ürün sayısı: {len(products)}")
    unique_products = {}
    
    for p in products:
        key = normalize_name(p.get("name", ""))
        if not key:
            key = str(p.get("id"))
            
        if key not in unique_products:
            unique_products[key] = p
        else:
            existing = unique_products[key]
            # Eğer yeni üründe resim varsa ve eskisinde yoksa, yenisini ana ürün yap
            if p.get("image_url") and not existing.get("image_url"):
                p["user_insights"] = existing.get("user_insights", "") + "\n" + p.get("user_insights", "")
                unique_products[key] = p
            else:
                # Eskisinde resim varsa, sadece yorumları birleştir
                if p.get("user_insights") and p["user_insights"] not in existing.get("user_insights", ""):
                    existing["user_insights"] = existing.get("user_insights", "") + "\n" + p.get("user_insights", "")

    final_products = list(unique_products.values())
    
    # Eksik resimlere zarif bir placeholder ata
    for i, p in enumerate(final_products):
        p["id"] = i + 1 # ID'leri düzelt
        if not p.get("image_url") or len(p["image_url"]) < 10:
            brand = p.get("brand", "Kozmetik")
            encoded_brand = urllib.parse.quote(brand)
            p["image_url"] = f"https://placehold.co/400x500/fdfbf7/4a3b5c?text={encoded_brand}&font=playfair-display"

    with open(db_file, "w", encoding="utf-8") as f:
        json.dump(final_products, f, indent=2, ensure_ascii=False)
        
    print(f"Birleştirme tamamlandı! Tekil ürün sayısı: {len(final_products)}")

if __name__ == "__main__":
    run()
