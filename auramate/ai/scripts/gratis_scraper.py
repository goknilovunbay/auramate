import json
import os
from time import sleep
from typing import Dict
from playwright.sync_api import sync_playwright
import re

def scrape_gratis_product(url: str, max_reviews: int = 50) -> Dict:
    """
    Gratis TR ürün sayfasından ürün bilgilerini ve içerik listesini (INCI) scrape eder.
    Yorum çekme desteği (varsa) veya genel bilgiler.
    """
    print(f"[{url}] Gratis Scraping başlatılıyor...")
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
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            sleep(3)

            # Çerez (Cookie) varsa kapat
            try:
                accept_btn = page.locator("button#onetrust-accept-btn-handler, button.cookieseal-accept-all")
                if accept_btn.count() > 0:
                    accept_btn.first.click()
                    sleep(1)
            except Exception:
                pass

            # Başlık ve marka (genellikle h1 veya title içindedir)
            name_elem = page.locator("h1")
            if name_elem.count() > 0:
                product_data["name"] = name_elem.first.text_content().strip()
            else:
                product_data["name"] = page.title()

            # Marka çekmek için h1 veya meta kullanılabilir. Geliştirilebilir.
            brand_elem = page.locator(".brand-name, .product-brand, [itemprop='brand']")
            if brand_elem.count() > 0:
                product_data["brand"] = brand_elem.first.text_content().strip()

            # Fiyat (meta'dan daha güvenilir olabilir)
            price_elem = page.locator(".product-price .value, .sale-price, [itemprop='price'], .price")
            if price_elem.count() > 0:
                price_text = price_elem.first.text_content()
                price_match = re.search(r'(\d+[.,]\d+)', price_text)
                if price_match:
                    try:
                        product_data["price"] = float(price_match.group(1).replace(",", "."))
                    except ValueError:
                        pass

            # Resim Linki
            img_elem = page.locator(".product-image img, .galleria-image img")
            if img_elem.count() > 0:
                product_data["image_url"] = img_elem.first.get_attribute("src")

            # İçerikler / Ürün Detayı Tab'i (Gratis spesifik classlar bulunabilir, genel olarak "İçerik", "Ingredients")
            # Akıllı metin araması:
            content_tabs = page.locator("xpath=//*[text()='İçindekiler' or text()='İçerik']")
            if content_tabs.count() > 0:
                content_tabs.first.click()
                sleep(1)
            
            # İçerik bilgisi olabilecek alan
            ing_text = page.locator(".product-detail-content, .ingredients, #tab-ingredients")
            if ing_text.count() > 0:
                product_data["ingredients"] = ing_text.first.text_content().strip()
                
            print("[INFO] Gratis ürün verileri çekimi tamamlandı. (Varsa Yorumlar hariç)")

        except Exception as e:
            print(f"Hata oluştu: {e}")
        finally:
            browser.close()

    return product_data

if __name__ == "__main__":
    test_url = "https://www.gratis.com/garnier-saf-temiz-3-u-1-arada-peeling-maske-150-ml-10023419"
    data = scrape_gratis_product(test_url)
    
    os.makedirs("../data", exist_ok=True)
    with open("../data/raw_gratis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("Test kaydı ../data/raw_gratis.json dosyasına yazıldı.")
