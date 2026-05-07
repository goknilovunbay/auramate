import os
import sqlite3
import docx

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "data", "auramate.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def extract_and_link():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    docx_folder = "/Users/zeynepersoz/Desktop/auramate_yorum"
    output_dir = "/Users/zeynepersoz/PycharmProjects/auramate/auramate/frontend/web/public/products"
    os.makedirs(output_dir, exist_ok=True)
    
    cursor.execute("SELECT id, brand, name FROM products")
    products = cursor.fetchall()
    
    success_count = 0
    
    for filename in os.listdir(docx_folder):
        if not filename.endswith(".docx"):
            continue
            
        file_path = os.path.join(docx_folder, filename)
        file_base = os.path.splitext(filename)[0]
        # Clean file_base for URL use
        safe_base = "".join(c if c.isalnum() else "_" for c in file_base).lower()
        
        try:
            doc = docx.Document(file_path)
            
            # Find image
            img_path = None
            for i, rel in enumerate(doc.part.rels.values()):
                if "image" in rel.target_ref:
                    img_bytes = rel.target_part.blob
                    ext = rel.target_part.content_type.split('/')[-1]
                    if ext == "jpeg": ext = "jpg"
                    
                    out_filename = f"{safe_base}.{ext}"
                    out_path = os.path.join(output_dir, out_filename)
                    with open(out_path, "wb") as f:
                        f.write(img_bytes)
                        
                    img_path = f"/products/{out_filename}"
                    break # just take the first image
                    
            if not img_path:
                print(f"No image found in {filename}")
                continue
                
            # Find the text header to match the product
            full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
            if not full_text:
                continue
                
            header = full_text[0].lower()
            
            # Smart matching
            best_match = None
            best_score = 0
            
            for p in products:
                brand = p['brand'].lower() if p['brand'] else ""
                name = p['name'].lower() if p['name'] else ""
                
                if not name and not brand:
                    continue
                    
                score = 0
                if name and name in header:
                    score += len(name)
                elif header in name:
                    score += len(header)
                if brand and brand in header:
                    score += 5
                    
                if score > best_score:
                    best_score = score
                    best_match = p
                    
            if best_match and best_score > 0:
                cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (img_path, best_match['id']))
                conn.commit()
                print(f"Linked image for {best_match['brand']} {best_match['name']} from {filename}")
                success_count += 1
            else:
                print(f"Could not find DB match for docx header: {full_text[0]}")
                
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            
    conn.close()
    print(f"\nSuccessfully extracted and linked {success_count} images from DOCX!")

if __name__ == "__main__":
    extract_and_link()
