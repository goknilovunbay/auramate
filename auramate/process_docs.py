import json
import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))
from backend.groq_service import analyze_product_reviews

def load_products():
    db_path = os.path.join(os.path.dirname(__file__), "backend", "data", "products.json")
    if os.path.exists(db_path):
        with open(db_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_products(products):
    db_path = os.path.join(os.path.dirname(__file__), "backend", "data", "products.json")
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

def main():
    if len(sys.argv) < 2:
        print("Provide text files as arguments.")
        return
        
    products_db = load_products()
    new_products_processed = 0

    for file_path in sys.argv[1:]:
        print(f"Reading file {file_path}...")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        blocks = content.split("Tüm Değerlendirmeler")
        
        # The first block's last line is the product name
        # Each subsequent block (except last) ends with the next product name.
        
        # This parsing might be tricky for messy texts. A simpler heuristic:
        # A line before "Tüm Değerlendirmeler" is usually the product name.
        lines = content.split("\n")
        
        current_product = None
        current_reviews = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line == "Tüm Değerlendirmeler":
                # Process previous product if exists
                if current_product and len(current_reviews) > 0:
                    print(f"Processing: {current_product} ({len(current_reviews)} reviews)")
                    insights = analyze_product_reviews(current_product, current_reviews)
                    print("INSIGHTS:", insights)
                    print("-" * 50)
                    
                    exists = next((p for p in products_db if current_product.lower() in p.get("name", "").lower()), None)
                    if not exists:
                        new_id = max([p.get("id", 0) for p in products_db] + [0]) + 1
                        products_db.append({
                            "id": new_id,
                            "name": current_product,
                            "brand": current_product.split()[0],
                            "price": 500,
                            "image_url": "",
                            "ingredients": "Aqua, Glycerin, SPF_Mock",
                            "user_insights": insights,
                            "category": "Güneş Kremi"
                        })
                        new_products_processed += 1
                    else:
                        exists["user_insights"] = insights
                
                # new product name is the line before this
                if i > 0:
                    current_product = lines[i-1].strip()
                    current_reviews = []
            elif current_product:
                if len(line) > 15 and not line.endswith("K.") and not line.endswith("satıcısından alındı") and not line.startswith("("):
                    current_reviews.append({"text": line})
        
        # Process the last one
        if current_product and len(current_reviews) > 0:
            print(f"Processing: {current_product} ({len(current_reviews)} reviews)")
            insights = analyze_product_reviews(current_product, current_reviews)
            print("INSIGHTS:", insights)
            print("-" * 50)
            
            exists = next((p for p in products_db if current_product.lower() in p.get("name", "").lower()), None)
            if not exists:
                new_id = max([p.get("id", 0) for p in products_db] + [0]) + 1
                products_db.append({
                    "id": new_id,
                    "name": current_product,
                    "brand": current_product.split()[0],
                    "price": 500,
                    "image_url": "",
                    "ingredients": "Aqua, Glycerin, SPF_Mock",
                    "user_insights": insights,
                    "category": "Güneş Kremi"
                })
                new_products_processed += 1
            else:
                exists["user_insights"] = insights

    save_products(products_db)
    print(f"Done. Processed/Updated {new_products_processed} new products.")

if __name__ == "__main__":
    main()
