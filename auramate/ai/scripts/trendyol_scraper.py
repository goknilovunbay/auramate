import json
import os
from time import sleep
from typing import List, Dict
from playwright.sync_api import sync_playwright

def scrape_trendyol_product(url: str, max_reviews: int = 50) -> Dict:
    """
    Trendyol ürün sayfasından ürün bilgilerini ve yorumları scrape eder.
    """
    print(f"[{url}] Scraping başlatılıyor...")
    product_data = {
        "url": url,
        "name": "",
        "brand": "",
        "price": 0.0,
        "ingredients": "",
        "image_url": "",
        "reviews": []
    }

    with sync_playwright() as p:
        # Headless=True veya False olarak ayarlanabilir (Kullanıcı onayı sonrası headless=True kullanıyoruz)
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            sleep(2) # Sayfanın oturması için hafif gecikme

            # Ürün Başlığı & Marka
            brand_elem = page.locator("a.product-brand-name-with-link")
            name_elem = page.locator("div.pr-new-br > span:nth-child(2)")

            if brand_elem.count() > 0:
                product_data["brand"] = brand_elem.first.text_content().strip()
            if name_elem.count() > 0:
                product_data["name"] = name_elem.first.text_content().strip()
            else:
                product_data["name"] = page.title()

            # Fiyat
            price_elem = page.locator("span.prc-dsc")
            if price_elem.count() > 0:
                price_text = price_elem.first.text_content().replace("TL", "").replace(".", "").replace(",", ".").strip()
                try:
                    product_data["price"] = float(price_text)
                except ValueError:
                    pass

            # Resim Linki
            img_elem = page.locator("div.product-image-container img")
            if img_elem.count() > 0:
                product_data["image_url"] = img_elem.first.get_attribute("src")

            # Yorumlar Sekmesini Tıklama ve Çekme
            reviews_tab = page.locator("a", has_text="Değerlendirmeler")
            if reviews_tab.count() > 0:
                reviews_tab.first.click()
                sleep(2)

                reviews = []
                while len(reviews) < max_reviews:
                    # Yorum kartlarını al
                    review_cards = page.locator("div.rnr-com-w")
                    count = review_cards.count()

                    for i in range(count):
                        if len(reviews) >= max_reviews:
                            break
                        
                        card = review_cards.nth(i)
                        
                        # Yıldız Sayısı
                        stars = card.locator("div.star-w > div.full")
                        rating = stars.count()
                        
                        # Yorum Metni
                        text_elem = card.locator("p.rnr-com-tx")
                        text = text_elem.text_content().strip() if text_elem.count() > 0 else ""
                        
                        # Tarih
                        date_elem = card.locator("span.rnr-com-d")
                        date = date_elem.text_content().strip() if date_elem.count() > 0 else ""

                        if text:
                            reviews.append({
                                "text": text,
                                "rating": rating,
                                "date": date,
                                "skin_type": "unknown" # Metin içinden NLP veya basit filtre ile bulunacak
                            })

                    # Scroll down for lazy loading
                    page.evaluate("window.scrollBy(0, 1000);")
                    sleep(1.5)
                    
                    new_count = page.locator("div.rnr-com-w").count()
                    if new_count == count: # Yeni yorum yüklenmediyse kır
                        break
                
                product_data["reviews"] = reviews

        except Exception as e:
            print(f"Hata oluştu: {e}")
        
        finally:
            browser.close()

    return product_data

if __name__ == "__main__":
    # Test linki (CeraVe Temizleyici vb.)
    test_url = "https://www.trendyol.com/cerave/kopuren-temizleyici-236-ml-normal-ve-yagliya-donuk-ciltler-icin-p-41130616"
    data = scrape_trendyol_product(test_url, max_reviews=10)
    
    os.makedirs("../data", exist_ok=True)
    with open("../data/raw_trendyol.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("Test kaydı ../data/raw_trendyol.json dosyasına yazıldı.")
