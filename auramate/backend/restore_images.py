import os
import sqlite3
import json

def restore_images():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    json_path = os.path.join(os.path.dirname(__file__), "data", "products.json")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    with open(json_path, 'r', encoding='utf-8') as f:
        products = json.load(f)
        for p in products:
            cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (p.get("image_url"), p.get("id")))
            
    conn.commit()
    conn.close()

if __name__ == "__main__":
    restore_images()
    print("Images restored from products.json!")
