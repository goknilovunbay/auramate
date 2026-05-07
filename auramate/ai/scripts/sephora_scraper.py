import json
import os
from time import sleep
from typing import Dict, Any
from playwright.sync_api import sync_playwright

def scrape_sephora_product(url: str, max_reviews: int = 50) -> Dict[str, Any]:
    """
    Sephora TR ürün sayfasından ürün bilgilerini, içerik listesini (INCI) 
    ve kısmi yorumları scrape eder.
    """
    print(f"[{url}] Sephora Scraping başlatılıyor...")
    product_data: Dict[str, Any] = {
        "url": url,
        "name": "",
        "brand": "",
        "price": 0.0,
        "ingredients": "",
        "image_url": "",
        "reviews": []
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            sleep(3)

            # Çerez (Cookie) Pop-Up varsa kapat
            try:
                accept_btn = page.locator("button#onetrust-accept-btn-handler")
                if accept_btn.count() > 0:
                    accept_btn.click()
                    sleep(1)
            except Exception:
                pass

            # Marka ve İsim
            brand_elem = page.locator("a.product-brand")
            name_elem = page.locator("h1.product-name")
            
            if brand_elem.count() > 0:
                product_data["brand"] = brand_elem.first.text_content().strip()
            if name_elem.count() > 0:
                product_data["name"] = name_elem.first.text_content().strip()

            # Fiyat
            price_elem = page.locator("span.price-sales")
            if price_elem.count() > 0:
                price_text = price_elem.first.text_content().replace("TL", "").replace(".", "").replace(",", ".").strip()
                try:
                    product_data["price"] = float(price_text)
                except ValueError:
                    pass

            # Resim Linki
            img_elem = page.locator("img.product-image")
            if img_elem.count() > 0:
                product_data["image_url"] = img_elem.first.get_attribute("src")

            # İçerikler (INCI Listesi)
            ing_tab = page.locator("button[aria-controls='pdp-ingredients']")
            if ing_tab.count() > 0:
                ing_tab.click()
                sleep(1)
            
            ing_text = page.locator("div#pdp-ingredients")
            if ing_text.count() > 0:
                product_data["ingredients"] = ing_text.first.text_content().strip()
                
            # Yorumlar (Reviews)
            # Yorum tab'ı varsa aç
            try:
                review_btn = page.locator("button[aria-controls='pdp-reviews']")
                if review_btn.count() > 0:
                    review_btn.click()
                    sleep(2)
                
                # Sık kullanılan yorum widget class'ları
                review_cards = page.locator(".review-item, [itemprop='review']")
                count = review_cards.count()
                for i in range(min(count, max_reviews)):
                    card = review_cards.nth(i)
                    
                    # Rating (yıldız)
                    rating_elem = card.locator("[itemprop='ratingValue'], .rating-value")
                    rating = 0
                    if rating_elem.count() > 0:
                        try:
                            rating = int(rating_elem.first.text_content().strip())
                        except ValueError:
                            pass
                            
                    # Yorum metni
                    text_elem = card.locator("[itemprop='description'], .review-text")
                    text = text_elem.text_content().strip() if text_elem.count() > 0 else ""
                    
                    if text:
                        product_data["reviews"].append({
                            "text": text,
                            "rating": rating,
                            "skin_type": "unknown" 
                        })
            except Exception as rev_e:
                print(f"[WARN] Yorumlar çekilirken hata: {rev_e}")
                
            print("[INFO] Sephora ürün verileri başarıyla çekildi.")

        except Exception as e:
            print(f"Hata oluştu: {e}")
        finally:
            browser.close()

    return product_data

if __name__ == "__main__":
    test_url = "https://www.sephora.com.tr/p/the-ordinary-niacinamide-10-zinc-1-p3814002"
    data = scrape_sephora_product(test_url)
    
    os.makedirs("../data", exist_ok=True)
    with open("../data/raw_sephora.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("Test kaydı ../data/raw_sephora.json dosyasına yazıldı.")
