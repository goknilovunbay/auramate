import json
import os
from time import sleep
from typing import Dict
from playwright.sync_api import sync_playwright
import re

def scrape_rossmann_product(url: str, max_reviews: int = 50) -> Dict:
    """
    Rossmann TR ürün sayfasından ürün bilgilerini ve içerik listesini (INCI) scrape eder.
    """
    print(f"[{url}] Rossmann Scraping başlatılıyor...")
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
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            sleep(3)

            # Çerez kapa (Varsa)
            try:
                accept_btn = page.locator("button#onetrust-accept-btn-handler")
                if accept_btn.count() > 0:
                    accept_btn.first.click()
                    sleep(1)
            except Exception:
                pass

            # Marka & İsim
            brand_elem = page.locator(".product-brand, a[itemprop='brand']")
            name_elem = page.locator("h1.product-title, h1[itemprop='name']")

            if brand_elem.count() > 0:
                product_data["brand"] = brand_elem.first.text_content().strip()
            
            if name_elem.count() > 0:
                product_data["name"] = name_elem.first.text_content().strip()
            else:
                product_data["name"] = page.title()

            # Fiyat
            price_elem = page.locator(".product-price .price, span[itemprop='price'], .price-sales")
            if price_elem.count() > 0:
                price_text = price_elem.first.text_content()
                price_match = re.search(r'(\d+[.,]\d+)', price_text.replace(".", "").replace(",", "."))
                if price_match:
                    try:
                        product_data["price"] = float(price_match.group(1))
                    except ValueError:
                        pass

            # Resim Linki
            img_elem = page.locator(".product-image img, img[itemprop='image']")
            if img_elem.count() > 0:
                product_data["image_url"] = img_elem.first.get_attribute("src")

            # İçerikler (INCI) 
            # Rossmann'da genellikle tablar olur
            ing_tab = page.locator("xpath=//*[contains(text(), 'İçerik') or contains(text(), 'İçindekiler')]")
            if ing_tab.count() > 0:
                ing_tab.first.click()
                sleep(1)

            ing_text = page.locator(".product-detail-content, .tab-content, #ingredients")
            if ing_text.count() > 0:
                # Daha detaylı parse eklenebilir, şimdilik metni alıp data cleaning asistanlarına bırakacağız.
                product_data["ingredients"] = ing_text.first.text_content().strip()
                
            print("[INFO] Rossmann ürün verileri çekimi tamamlandı. (Yorumlar hariç)")

        except Exception as e:
            print(f"Hata oluştu: {e}")
        finally:
            browser.close()

    return product_data

if __name__ == "__main__":
    test_url = "https://www.rossmann.com.tr/isana-yuz-yikama-kopugu-hassas-ciltler-icin-150-ml-p-sr19040333"
    data = scrape_rossmann_product(test_url)
    
    os.makedirs("../data", exist_ok=True)
    with open("../data/raw_rossmann.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("Test kaydı ../data/raw_rossmann.json dosyasına yazıldı.")
