import time
import json
import os
from playwright.sync_api import sync_playwright

def run_gratis_scraper():
    print("AuraMate Gratis Kozmetik Scraper başlatılıyor...")
    
    arama_terimi = input("\n🔎 Gratis'te hangi ürünleri çekmek istersiniz? (Örn: Göz Kremi): ")
    # Gratis arama URL'i genelde /arama?q= şeklinde veya /search?text= şeklindedir
    arama_url = f"https://www.gratis.com/search?text={arama_terimi.replace(' ', '+')}"
    
    products = []
    output_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(output_dir, f"gratis_scraped_{arama_terimi.replace(' ', '_')}.json")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        print(f"\n🚀 Gratis '{arama_terimi}' sayfasına gidiliyor...")
        page.goto(arama_url, timeout=60000)
        
        print("\n⏳ Sayfanın tam yüklenmesi için 15 saniye bekleniyor...")
        time.sleep(15)
        
        print("Sayfa aşağı kaydırılıyor...")
        for i in range(8):
            page.mouse.wheel(0, 1000)
            time.sleep(1.5)
            print(f"Kaydırma {i+1}/8 tamamlandı.")
            
        print("Sayfadaki ürünler taranıyor...")
        
        # Gratis için genel kart sınıfları
        cards = page.query_selector_all(".product-item, .product-card, .product-list-item, product-item")
        
        # Eğer özel class bulamazsa <a> etiketleri üzerinden gidebiliriz
        if len(cards) == 0:
            cards = page.query_selector_all("a[href*='/ürün/'], a[href*='/urun/']")
            
        print(f"Ekranda {len(cards)} adet kart bulundu. İşleniyor...")
        
        for idx, card in enumerate(cards[:40]):
            try:
                card_text = card.inner_text().strip().split('\n')
                lines = [line.strip() for line in card_text if line.strip()]
                
                brand = "Bilinmeyen Marka"
                name = ""
                price_text = "0 TL"
                
                if len(lines) >= 2:
                    brand = lines[0]
                    name = lines[1]
                
                for line in lines:
                    if "TL" in line.upper() or "₺" in line:
                        price_text = line
                        break
                
                price = 0.0
                clean_price = price_text.upper().replace("TL", "").replace("₺", "").replace(".", "").replace(",", ".").strip()
                try:
                    price = float(clean_price)
                except:
                    pass
                
                img_elem = card.query_selector("img")
                img_url = ""
                if img_elem:
                    img_url = img_elem.get_attribute("src") or img_elem.get_attribute("data-src") or ""
                
                link_elem = card.query_selector("a")
                product_url = ""
                if link_elem:
                    product_url = link_elem.get_attribute("href") or ""
                    if product_url.startswith("/"):
                        product_url = "https://www.gratis.com" + product_url

                # Gratis linki ise düzelt
                if not product_url and card.get_attribute("href"):
                    product_url = card.get_attribute("href")
                    if product_url.startswith("/"):
                        product_url = "https://www.gratis.com" + product_url

                if price > 0 and len(name) > 3:
                    products.append({
                        "brand": brand,
                        "name": name,
                        "price": price,
                        "image_url": img_url,
                        "product_url": product_url,
                        "category": arama_terimi
                    })
                    print(f"[{idx+1}] BAŞARILI: Marka: {brand} | Fiyat: {price_text}")
                
            except Exception as e:
                print(f"[{idx+1}] HATA: Kart işlenirken hata oluştu: {str(e)}")
                
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=4)
            
        print(f"\n✅ {len(products)} adet ürün '{os.path.basename(output_file)}' dosyasına kaydedildi.")

if __name__ == "__main__":
    run_gratis_scraper()
