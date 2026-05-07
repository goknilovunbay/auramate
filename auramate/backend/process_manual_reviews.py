import json
import os
import sys

# Add backend to sys.path to import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from groq_service import analyze_product_reviews

def load_products():
    db_path = os.path.join(os.path.dirname(__file__), "data", "products.json")
    if os.path.exists(db_path):
        with open(db_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_products(products):
    db_path = os.path.join(os.path.dirname(__file__), "data", "products.json")
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

def main():
    with open("data/raw_reviews.txt", "r", encoding="utf-8") as f:
        content = f.read()

    blocks = content.split("\n\n")
    products_db = load_products()
    
    new_products_processed = 0

    for block in blocks:
        lines = block.strip().split("\n")
        if not lines or len(lines) < 2:
            continue
            
        product_name = lines[0].strip()
        reviews = [{"text": line.strip()} for line in lines[1:] if len(line.strip()) > 10 and not line.strip().endswith("K.")]
        
        print(f"Processing: {product_name} ({len(reviews)} reviews)")
        
        # Call AI
        insights = analyze_product_reviews(product_name, reviews)
        print("INSIGHTS:", insights)
        print("-" * 50)
        
        # Add to DB
        exists = next((p for p in products_db if product_name.lower() in p.get("name", "").lower()), None)
        if not exists:
            new_id = max([p.get("id", 0) for p in products_db] + [0]) + 1
            new_product = {
                "id": new_id,
                "name": product_name,
                "brand": product_name.split()[0],
                "price": 500 if "NIVEA" in product_name else (2000 if "Shiseido" in product_name else 400),
                "image_url": "",
                "ingredients": "Aqua, Glycerin, SPF_Mock",
                "user_insights": insights,
                "category": "Güneş Kremi"
            }
            products_db.append(new_product)
            new_products_processed += 1
        else:
            exists["user_insights"] = insights

    save_products(products_db)
    print(f"Done. Processed/Updated {new_products_processed} new products.")

if __name__ == "__main__":
    main()
