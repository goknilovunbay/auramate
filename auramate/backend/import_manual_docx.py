import os
import json
import docx
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

def extract_text_from_docx(file_path):
    try:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text.strip())
        return "\n".join(full_text)
    except Exception as e:
        print(f"Hata ({file_path}): {e}")
        return ""

def extract_image_from_docx(file_path, output_dir, file_name):
    try:
        doc = docx.Document(file_path)
        for i, rel in enumerate(doc.part.rels.values()):
            if "image" in rel.target_ref:
                img_bytes = rel.target_part.blob
                ext = rel.target_part.content_type.split('/')[-1]
                if ext == "jpeg": ext = "jpg"
                out_path = os.path.join(output_dir, f"{file_name}.{ext}")
                with open(out_path, "wb") as f:
                    f.write(img_bytes)
                return f"/products/{file_name}.{ext}"
    except Exception as e:
        print(f"Görsel çekilemedi ({file_path}): {e}")
    return None

def process_reviews_with_ai(text_content):
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    
    # Daha fazla yorum analizi için metni 3500 karaktere çıkarıyoruz, rate limiti sleep ile çözeceğiz.
    if len(text_content) > 3500:
        text_content = text_content[:3500] + "..."
        
    prompt = f"""
    Aşağıda bir e-ticaret sitesinden alınmış kullanıcı yorumları var.
    Lütfen bu metni derinlemesine analiz et ve SADECE aşağıdaki formatta saf bir JSON nesnesi döndür.
    
    Format:
    {{
      "product_name": "Ürünün tam adı",
      "brand": "Markası",
      "category": "Yüz Temizleme Jeli, Güneş Kremi, Serum, Nemlendirici veya Kozmetik",
      "user_insights": "Yorumların objektif bir özeti.",
      "common_phrases": ["Yorumlarda en çok tekrar eden kelime/cümle grupları. Örn: 'çabuk emiliyor', 'sivilce yaptı', 'kokusu ağır' vb. En az 3 tane bul"]
    }}
    
    Metin:
    {text_content}
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant", # Daha hızlı ve limit sorunu daha az
            messages=[
                {"role": "system", "content": "Sen sadece JSON döndüren bir analiz botusun."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=1000,
        )
        
        result_text = completion.choices[0].message.content.strip()
        
        # Sadece JSON kısmını çek
        match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(result_text)
    except Exception as e:
        print(f"AI Analiz Hatası: {e}")
        return None

def normalize_name(name):
    name = name.lower()
    name = re.sub(r'[^a-z0-9ğüşöçi ]', '', name)
    words = name.split()
    key_words = [w for w in words if len(w) > 2 and w not in ["icin", "ml", "spf"]]
    return " ".join(key_words[:4])

def main():
    folder_path = "/Users/zeynepersoz/Desktop/auramate_yorum"
    db_file = os.path.join(os.path.dirname(__file__), "data", "products.json")
    
    if not os.path.exists(db_file):
        print("Veritabanı bulunamadı.")
        return
        
    with open(db_file, "r", encoding="utf-8") as f:
        products = json.load(f)
        
    files = [f for f in os.listdir(folder_path) if f.endswith(".docx")]
    print(f"Toplam {len(files)} adet DOCX dosyası bulundu.")
    
    processed_count = 0
    for file in files:
        file_path = os.path.join(folder_path, file)
        print(f"\nİşleniyor: {file}")
        
        text = extract_text_from_docx(file_path)
        if not text or len(text) < 50:
            print("Metin çok kısa veya okunamadı, atlanıyor.")
            continue
            
        data = process_reviews_with_ai(text)
        import time
        time.sleep(5) # API Rate limitinden kaçınmak için 5 saniye bekle
        
        if not data:
            continue
            
        print(f"AI Analizi Başarılı: {data.get('product_name')} ({data.get('brand')})")
        
        phrases_text = "\n\n💡 **Sık Tekrar Eden Yorumlar:**\n"
        for phrase in data.get("common_phrases", []):
            phrases_text += f"- {phrase}\n"
            
        final_insights = data.get("user_insights", "") + phrases_text + "\n*(Manuel Dosya Analizi)*"
        
        # Çakışma kontrolü ve merge
        key = normalize_name(data.get("product_name", ""))
        found = False
        
        for p in products:
            p_key = normalize_name(p.get("name", ""))
            if key and (key in p_key or p_key in key):
                print("Eşleşme bulundu, ürün güncelleniyor...")
                p["user_insights"] = final_insights
                found = True
                break
                
        if not found:
            print("Yeni ürün olarak ekleniyor...")
            import urllib.parse
            encoded_brand = urllib.parse.quote(data.get("brand", "AuraMate"))
            new_id = max([p.get("id", 0) for p in products] + [0]) + 1
            products.append({
                "id": new_id,
                "name": data.get("product_name"),
                "brand": data.get("brand"),
                "price": 400,
                "image_url": f"https://placehold.co/400x500/fdfbf7/4a3b5c?text={encoded_brand}&font=playfair-display",
                "product_url": "",
                "category": data.get("category", "Kozmetik"),
                "user_insights": final_insights
            })
            
        processed_count += 1
        
    with open(db_file, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
        
    print(f"\nİşlem tamamlandı! {processed_count} dosya analiz edildi ve veritabanına eklendi/güncellendi.")

if __name__ == "__main__":
    main()
