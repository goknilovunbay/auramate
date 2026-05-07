import os
import sqlite3
import docx

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def link_images():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    docx_folder = "/Users/zeynepersoz/Desktop/auramate_yorum"
    public_products_folder = "/Users/zeynepersoz/PycharmProjects/auramate/auramate/frontend/web/public/products"
    
    # Get all products
    cursor.execute("SELECT id, brand, name FROM products")
    all_products = cursor.fetchall()
    
    # Iterate over images in public/products
    for img_filename in os.listdir(public_products_folder):
        if img_filename.endswith((".jpg", ".png", ".jpeg")):
            # Find corresponding docx
            base_name = os.path.splitext(img_filename)[0]
            # It could be .docx
            docx_path = os.path.join(docx_folder, base_name + ".docx")
            
            # Since some filenames have spaces or parenthesis, let's try to match docx exactly
            if not os.path.exists(docx_path):
                # Try finding a docx that matches the base name case-insensitively or loosely
                found_docx = None
                for d in os.listdir(docx_folder):
                    if d.lower().startswith(base_name.lower()) and d.endswith(".docx"):
                        found_docx = os.path.join(docx_folder, d)
                        break
                if found_docx:
                    docx_path = found_docx
                else:
                    print(f"Could not find docx for image {img_filename}")
                    continue
            
            try:
                doc = docx.Document(docx_path)
                full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
                if not full_text:
                    continue
                    
                product_name_header = full_text[0]
                
                matched_product = None
                for p in all_products:
                    brand_name = f"{p['brand']} {p['name']}".lower().replace("  ", " ")
                    header_lower = product_name_header.lower()
                    if p['name'].lower() in header_lower or header_lower in brand_name or p['brand'].lower() in header_lower:
                        matched_product = p
                        break
                
                if matched_product:
                    product_id = matched_product['id']
                    image_path = f"/products/{img_filename}"
                    cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (image_path, product_id))
                    conn.commit()
                    print(f"Linked {image_path} to product: {matched_product['brand']} {matched_product['name']}")
                else:
                    print(f"Product not found in DB for docx header: {product_name_header}")
            
            except Exception as e:
                print(f"Error processing {img_filename}: {e}")
                
    conn.close()

if __name__ == "__main__":
    print("Resim eşleştirme başlıyor...")
    link_images()
    print("İşlem tamamlandı!")
