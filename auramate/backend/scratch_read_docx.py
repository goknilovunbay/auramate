import os
import docx

folder_path = "/Users/zeynepersoz/Desktop/auramate_yorum"
for filename in os.listdir(folder_path):
    if filename.endswith(".docx"):
        file_path = os.path.join(folder_path, filename)
        try:
            doc = docx.Document(file_path)
            full_text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text.strip())
            
            print(f"--- File: {filename} ---")
            print("\\n".join(full_text[:5]))
            print("... (truncated)")
            print("-" * 30)
        except Exception as e:
            print(f"Error reading {filename}: {e}")
