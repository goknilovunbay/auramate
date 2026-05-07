import json
import os
from time import sleep
from typing import Dict
from playwright.sync_api import sync_playwright
import re

def scrape_watsons_product(url: str, max_reviews: int = 50) -> Dict:
    """
    Watsons TR ürün sayfasından ürün bilgilerini ve içerik listesini (INCI) scrape eder.
    """
    print(f"[{url}] Watsons Scraping başlatılıyor...")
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
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        try:
            page.goto(url, wait_until="domcontentloaded")
            sleep(3)

            # Çerez (Cookie) varsa kapat
            try:
                accept_btn = page.locator("button#onetrust-accept-btn-handler, .cm-btn-accept")
                if accept_btn.count() > 0:
                    accept_btn.first.click()
                    sleep(1)
            except Exception:
                pass

            # Marka & İsim
            brand_elem = page.locator(".product-brand-name, .brand-name")
            name_elem = page.locator(".product-name, h1.title")

            if brand_elem.count() > 0:
                product_data["brand"] = brand_elem.first.text_content().strip()
            
            if name_elem.count() > 0:
                product_data["name"] = name_elem.first.text_content().strip()
            else:
                product_data["name"] = page.title()

            # Fiyat
            price_elem = page.locator(".price, .current-price")
            if price_elem.count() > 0:
                price_text = price_elem.first.text_content()
                price_match = re.search(r'(\d+[.,]\d+)', price_text.replace(".", "").replace(",", "."))
                if price_match:
                    try:
                        product_data["price"] = float(price_match.group(1))
                    except ValueError:
                        pass

            # Resim Linki
            img_elem = page.locator(".product-image img, .gallery-item img")
            if img_elem.count() > 0:
                product_data["image_url"] = img_elem.first.get_attribute("src")

            # İçerikler / Ürün Detayı Tab'i
            content_tabs = page.locator("xpath=//*[contains(text(), 'İçerik') or contains(text(), 'Ingredients')]")
            if content_tabs.count() > 0:
                content_tabs.first.click()
                sleep(1)
            
            ing_text = page.locator(".tab-pane.active, .ingredients-content")
            if ing_text.count() > 0:
                product_data["ingredients"] = ing_text.first.text_content().strip()
                
            print("[INFO] Watsons ürün verileri çekimi tamamlandı. (Yorumlar hariç)")

        except Exception as e:
            print(f"Hata oluştu: {e}")
        finally:
            browser.close()

    return product_data

if __name__ == "__main__":
    test_url = "https://www.watsons.com.tr/loreal-paris-revitalift-klinik-12-saf-c-vitamini-aydinlatici-serum-30-ml/p/BP_104443"
    data = scrape_watsons_product(test_url)
    
    os.makedirs("../data", exist_ok=True)
    with open("../data/raw_watsons.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("Test kaydı ../data/raw_watsons.json dosyasına yazıldı.")
