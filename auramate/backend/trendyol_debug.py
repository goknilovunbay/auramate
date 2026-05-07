import time
from playwright.sync_api import sync_playwright

def debug():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://www.trendyol.com/sr?q=yuz+temizleme+jeli", timeout=60000)
        time.sleep(5)
        card = page.query_selector(".p-card-wrppr")
        if card:
            with open("card_html.txt", "w", encoding="utf-8") as f:
                f.write(card.inner_html())
        browser.close()

if __name__ == "__main__":
    debug()
