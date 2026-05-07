from fastapi import FastAPI, File, UploadFile, Form, Query
from fastapi.middleware.cors import CORSMiddleware
import json
import os
import subprocess
from gemini_service import analyze_ingredients_from_image, analyze_ingredients_from_text, recommend_products_heuristic
from groq_service import generate_expert_consultation, analyze_product_reviews, analyze_skin_quiz
from pydantic import BaseModel

app = FastAPI(title="AuraMate Backend Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3005"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProductRequest(BaseModel):
    product_name: str
    user_profile: dict | None = None

class RecommendRequest(BaseModel):
    user_profile: dict

class ConsultationRequest(BaseModel):
    user_profile: dict
    concern: str

class QuizRequest(BaseModel):
    answers: dict

import sqlite3

# Database configuration
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), "data", "auramate.db")

def get_db_connection():
    conn = sqlite3.connect(SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def load_products():
    if not os.path.exists(SQLITE_DB_PATH):
        # Fallback to JSON if DB doesn't exist
        fallback_json = os.path.join(os.path.dirname(__file__), "data", "products.json")
        if os.path.exists(fallback_json):
            with open(fallback_json, "r", encoding="utf-8") as f:
                return json.load(f)
        return []
        
    conn = get_db_connection()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    
    result = []
    for p in products:
        p_dict = dict(p)
        for field in ['allergens_found', 'pros', 'cons']:
            if p_dict.get(field):
                try:
                    p_dict[field] = json.loads(p_dict[field])
                except Exception:
                    p_dict[field] = []
            else:
                p_dict[field] = []
        result.append(p_dict)
        
    return result

@app.get("/")
def read_root():
    return {"status": "ok", "message": "AuraMate Backend is running."}

@app.get("/api/v1/products")
def get_products(max_price: int = Query(None)):
    products = load_products()
    if max_price is not None:
        products = [p for p in products if (p.get("price") or 0) <= max_price]
    return products

@app.post("/api/v1/analyze/image")
async def analyze_image_endpoint(
    image: UploadFile = File(...),
    user_profile: str = Form(None)
):
    """
    Görsel kabul edip Gemini üzerinden INCI analizi yapar.
    user_profile parametresi JSON string olarak beklenir.
    """
    try:
        contents = await image.read()
        
        profile_dict = None
        if user_profile:
            try:
                profile_dict = json.loads(user_profile)
            except json.JSONDecodeError:
                pass
                
        result = analyze_ingredients_from_image(contents, profile_dict)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/analyze/product")
async def analyze_product_endpoint(request: ProductRequest):
    """
    Kullanıcıdan gelen ürün ismini arar veya URL verilmişse scraping botlarını çalıştırır.
    """
    try:
        query = request.product_name.strip()
        
        # URL Kontrolü (Scraping tetikleme)
        if query.startswith("http://") or query.startswith("https://"):
            # Örn: https://www.trendyol.com/...
            platform = "unknown"
            if "trendyol.com" in query: platform = "trendyol"
            elif "sephora.com.tr" in query: platform = "sephora"
            elif "gratis.com" in query: platform = "gratis"
            elif "watsons.com.tr" in query: platform = "watsons"
            elif "rossmann.com.tr" in query: platform = "rossmann"
            
            if platform == "unknown":
                return {"error": "Desteklenmeyen URL. Sadece Trendyol, Sephora, Gratis, Watsons, Rossmann."}
                
            # Scraper script'ini çağır
            script_dir = os.path.join(os.path.dirname(__file__), "..", "ai", "scripts")
            script_path = os.path.join(script_dir, "run_scrapers.py")
            subprocess.run(["python3", script_path, query], cwd=script_dir, check=True)
            
            # Scraped veriyi oku
            scrape_file = os.path.join(os.path.dirname(__file__), "..", "ai", "data", f"latest_{platform}_scrape.json")
            with open(scrape_file, "r", encoding="utf-8") as f:
                scraped_data = json.load(f)
                
            if not scraped_data.get("ingredients"):
                return {"error": "Siteden içerik listesi çekilemedi."}
                
            inci = scraped_data["ingredients"]
            prod_name = scraped_data.get("name", "Bilinmeyen Ürün")
            
            # Save product to DB if it doesn't exist
            products = load_products()
            exists = next((p for p in products if prod_name.lower() in p.get("name", "").lower()), None)
            
            if not exists:
                new_id = max([p.get("id", 0) for p in products] + [0]) + 1
                
                # If there are reviews, analyze them
                reviews = scraped_data.get("reviews", [])
                user_insights = ""
                if reviews:
                    user_insights = analyze_product_reviews(prod_name, reviews)
                
                new_product = {
                    "id": new_id,
                    "name": prod_name,
                    "brand": scraped_data.get("brand", "Bilinmeyen"),
                    "price": scraped_data.get("price", 0),
                    "image_url": scraped_data.get("image_url", ""),
                    "ingredients": inci,
                    "user_insights": user_insights,
                    "category": "Cilt Bakımı"
                }
                conn = sqlite3.connect(SQLITE_DB_PATH)
                c = conn.cursor()
                c.execute("""
                    INSERT INTO products (name, brand, price, image_url, category, ingredients, user_insights)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    new_product["name"],
                    new_product["brand"],
                    new_product["price"],
                    new_product["image_url"],
                    new_product["category"],
                    new_product["ingredients"],
                    new_product["user_insights"]
                ))
                new_product["id"] = c.lastrowid
                conn.commit()
                conn.close()
                products.append(new_product)
                scraped_data = new_product

            result = analyze_ingredients_from_text(inci, prod_name, request.user_profile)
            result["product"] = scraped_data
            result["product"]["match_score"] = 90 # Default score if AI doesn't return one
            return result
            
        else:
            # DB Arama Modu
            products = load_products()
            query = query.lower()
            
            found_product = next(
                (p for p in products if query in p["name"].lower() or query in p["brand"].lower()), 
                None
            )
            
            if not found_product:
                return {"error": f"'{request.product_name}' veritabanında bulunamadı. Lütfen tam adını girin veya bir URL yapıştırın."}
                
            inci = found_product["ingredients"]
            result = analyze_ingredients_from_text(inci, found_product["name"], request.user_profile)
            result["product"] = found_product
            return result
            
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/recommend")
async def recommend_endpoint(request: RecommendRequest):
    """
    Tüm veritabanını tarar, kullanıcı profiline (Cilt tipi, Bütçe vb.) göre AI'dan tavsiyeler ve uyum skorları alır.
    """
    try:
        products = load_products()
        # Profil bütçesine göre ön filtreleme
        budget_max = request.user_profile.get("budgetMax", 2000)
        filtered_products = [p for p in products if (p.get("price") or 0) <= budget_max]
        
        # Kategori filtresi
        category = request.user_profile.get("category", "Tümü")
        if category and category != "Tümü":
            filtered_products = [p for p in filtered_products if p.get("category", "") == category]
            
        if not filtered_products:
            return []
            
        # AI (Heuristic) recommendation engine
        recommendations = recommend_products_heuristic(filtered_products, request.user_profile)
        return recommendations
        
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/consultation")
async def consultation_endpoint(request: ConsultationRequest):
    """
    Groq kullanarak detaylı uzman tavsiyesi üretir.
    """
    try:
        products = load_products()
        best_products = recommend_products_heuristic(products, request.user_profile)[:5]
        
        response = generate_expert_consultation(request.user_profile, request.concern, best_products)
        return response
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/v1/analyze/profile")
async def analyze_profile_endpoint(request: QuizRequest):
    """
    Kullanıcının quiz cevaplarını alıp AI ile profil/cilt analizini oluşturur.
    """
    try:
        result = analyze_skin_quiz(request.answers)
        return result
    except Exception as e:
        return {"error": str(e)}
