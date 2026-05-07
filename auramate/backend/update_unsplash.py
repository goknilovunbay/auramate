import sqlite3
import os
import requests

def fix_images():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    unsplash_urls = [
        "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?q=80&w=400",
        "https://images.unsplash.com/photo-1615397323758-0e78c89b257c?q=80&w=400",
        "https://images.unsplash.com/photo-1601049541289-9b1b7ceb44ed?q=80&w=400",
        "https://images.unsplash.com/photo-1556228720-1c2a01f40d04?q=80&w=400",
        "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?q=80&w=400",
        "https://images.unsplash.com/photo-1598440947619-2ce59fbee243?q=80&w=400",
        "https://images.unsplash.com/photo-1617897903246-719242758050?q=80&w=400"
    ]
    
    cursor.execute("SELECT id, image_url FROM products")
    products = cursor.fetchall()
    
    updated = 0
    for i, p in enumerate(products):
        url = p[1]
        if url and "amazon.com" in url:
            # Replace broken amazon links with rotating unsplash images
            new_url = unsplash_urls[i % len(unsplash_urls)]
            cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (new_url, p[0]))
            updated += 1
            
    conn.commit()
    conn.close()
    print(f"Updated {updated} broken Amazon links to Unsplash cosmetics images.")

if __name__ == "__main__":
    fix_images()
