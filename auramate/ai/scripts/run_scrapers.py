import sys
import json
import os
import re

from trendyol_scraper import scrape_trendyol_product
from sephora_scraper import scrape_sephora_product
from gratis_scraper import scrape_gratis_product
from watsons_scraper import scrape_watsons_product
from rossmann_scraper import scrape_rossmann_product

def get_platform_name(url: str) -> str:
    if "trendyol.com" in url: return "trendyol"
    if "sephora.com.tr" in url: return "sephora"
    if "gratis.com" in url: return "gratis"
    if "watsons.com.tr" in url: return "watsons"
    if "rossmann.com.tr" in url: return "rossmann"
    return "unknown"

def main():
    if len(sys.argv) < 2:
        print("Kullanım: python run_scrapers.py [URUN_URL]")
        return
    
    url = sys.argv[1]
    platform = get_platform_name(url)
    
    if platform == "unknown":
        print("HATA: Desteklenmeyen veya geçersiz URL. (Trendyol, Sephora, Gratis, Watsons, Rossmann desteklenir)")
        return
        
    print(f"{platform.capitalize()} Scraper Çalıştırılıyor: {url}")
    
    if platform == "trendyol":
        res = scrape_trendyol_product(url)
    elif platform == "sephora":
        res = scrape_sephora_product(url)
    elif platform == "gratis":
        res = scrape_gratis_product(url)
    elif platform == "watsons":
        res = scrape_watsons_product(url)
    elif platform == "rossmann":
        res = scrape_rossmann_product(url)

    print(f"-> Çekilen yorum sayısı: {len(res.get('reviews', []))}")
    
    save_file = f"../data/latest_{platform}_scrape.json"

    os.makedirs("../data", exist_ok=True)
    with open(save_file, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=4)
    print(f"Sonuçlar {save_file} dosyasına kaydedildi!")

if __name__ == "__main__":
    main()
