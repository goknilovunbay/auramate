import time
import json
import os
from playwright.sync_api import sync_playwright

def run_scraper():
    print("AuraMate Trendyol Kozmetik Scraper başlatılıyor...")
    
    arama_terimi = input("\n🔎 Hangi ürünleri çekmek istersiniz? (Örn: Cilt Bakım Ürünleri): ")
    arama_url = f"https://www.trendyol.com/sr?q={arama_terimi.replace(' ', '+')}"
    
    products = []
    output_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(output_dir, f"scraped_{arama_terimi.replace(' ', '_')}.json")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        print(f"\n🚀 Trendyol '{arama_terimi}' sayfasına gidiliyor...")
        page.goto(arama_url, timeout=60000)
        
        print("\n⏳ Sayfanın tam yüklenmesi için 15 saniye bekleniyor...")
        # Katı bir şekilde belli bir HTML parçasını (selector) beklemek yerine 15 saniye düz bekliyoruz.
        time.sleep(15) 
        
        print("Sayfa aşağı kaydırılıyor...")
        for i in range(8):
            page.mouse.wheel(0, 1000)
            time.sleep(1.5)
            print(f"Kaydırma {i+1}/8 tamamlandı.")
            
        print("Sayfadaki ürünler taranıyor...")
        
        # Trendyol tasarım güncellemiş olabilir, o yüzden tüm muhtemel ürün kartlarını çekiyoruz
        cards = page.query_selector_all(".p-card-wrppr, .product-card, div[data-id]")
        
        print(f"Ekranda {len(cards)} adet kart bulundu. İşleniyor...")
        
        for idx, card in enumerate(cards[:40]):
            try:
                # Tüm kartın metnini al (Satır satır bölersek HTML class'larına bağımlı kalmayız)
                card_text = card.inner_text().strip().split('\n')
                # Boş satırları temizle
                lines = [line.strip() for line in card_text if line.strip()]
                
                brand = "Bilinmeyen Marka"
                name = ""
                price_text = "0 TL"
                
                if len(lines) >= 2:
                    # Genellikle ilk satır Marka, ikinci satır Ürün İsmidir.
                    brand = lines[0]
                    name = lines[1]
                
                # İçinde 'TL' geçen satırı Fiyat olarak kabul edelim
                for line in lines:
                    if "TL" in line.upper():
                        price_text = line
                        break
                        
                full_name = f"{brand} {name}".strip()
                
                # Resim ve Link (Bunların HTML'si nadiren değişir)
                img_el = card.query_selector("img")
                img_url = img_el.get_attribute("src") if img_el else ""
                
                link_el = card.query_selector("a")
                link = "https://www.trendyol.com" + link_el.get_attribute("href") if link_el else ""
                
                if len(full_name) > 3 and "http" in img_url:
                    products.append({
                        "id": idx + 9000,
                        "name": full_name,
                        "brand": brand,
                        "price": price_text,
                        "image_url": img_url,
                        "product_url": link,
                        "category": arama_terimi,
                        "user_insights": "Otomatik kazınan ürün."
                    })
                    print(f"[{idx+1}] BAŞARILI: Marka: {brand} | Fiyat: {price_text}")
            except Exception as e:
                pass
                
        if len(products) > 0:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(products, f, indent=2, ensure_ascii=False)
            print(f"\n✅ {len(products)} adet ürün '{os.path.basename(output_file)}' dosyasına kaydedildi.")
        else:
            print("\n❌ HATA: Ekranda hiç ürün bulunamadı. (Trendyol HTML tasarımını değiştirmiş olabilir)")
            
        time.sleep(3)
        browser.close()

if __name__ == "__main__":
    run_scraper()
