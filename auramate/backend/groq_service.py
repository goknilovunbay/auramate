import os
import json
import random
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# API Keys
GROQ_API_KEY_CHATBOT = os.environ.get("GROQ_API_KEY_CHATBOT")
GROQ_API_KEY_POOL = [
    os.environ.get("GROQ_API_KEY_POOL_1"),
    os.environ.get("GROQ_API_KEY_POOL_2")
]
GROQ_API_KEY_POOL = [k for k in GROQ_API_KEY_POOL if k]

def get_pool_client():
    if not GROQ_API_KEY_POOL:
        return None
    key = random.choice(GROQ_API_KEY_POOL)
    return Groq(api_key=key)

def get_chatbot_client():
    if not GROQ_API_KEY_CHATBOT:
        return None
    return Groq(api_key=GROQ_API_KEY_CHATBOT)

def generate_expert_consultation(user_profile: dict, specific_concern: str, context_products: list = None) -> dict:
    """
    Groq kullanarak detaylı, tablolu ve samimi bir analiz üretir.
    Özel Chatbot API Key'i ve openai/gpt-oss-120b modelini kullanır.
    """
    client = get_chatbot_client()
    if not client:
        return {"error": "GROQ_API_KEY_CHATBOT is missing."}
    
    profile_text = json.dumps(user_profile, ensure_ascii=False)
    
    context_text = ""
    if context_products:
        context_text = "\n\nVERİTABANINDAKİ EN İYİ EŞLEŞEN ÜRÜNLER (Bu ürünleri öner veya karşılaştır):\n"
        for p in context_products:
            context_text += f"- {p.get('name')} ({p.get('brand')}): {p.get('price')} TL, İçerik: {p.get('ingredients', 'Bilinmiyor')}\n"

    prompt = f"""
Sen AuraMate'sin. Senin temel vizyonun kullanıcının "Güzelliğinin En Yakın Arkadaşı" olmaktır.
Asla soğuk, klinik veya sadece "uzman dermatolog" gibi konuşmazsın. Aksine, cilt bakımını çok iyi bilen, bilimsel detaylara (içerik, formülasyon) hakim ama bunu bir kanka, en yakın arkadaş sıcaklığında ve samimiyetinde anlatan birisin.

Sana gelen arkadaşının (kullanıcının) profili:
{profile_text}
{context_text}

Arkadaşının sana sorduğu soru veya karşılaştırmasını istediği ürünler:
{specific_concern}

Özelliklerin ve Kuralların:
- Hitabın her zaman içten, samimi ve destekleyicidir (Örn: "Harika bir seçim", "Canım, bu ürün senin cildini yorabilir", "Aşkım bu sana çok iyi gelecek" gibi ifadeler kullanabilirsin).
- Bilimsel doğruları (hangi içeriğin ne işe yaradığını) arkadaşına açıklar gibi, anlaşılır ve tatlı bir dille anlatırsın. Kullanıcının bilmesi gereken her şeyi (içerik analizi, etkiler) eksiksiz yazmalısın.
- Asla sahte umut satmazsın ve evde yapılacak "doğal" tarifler (DIY) VERMEZSİN.
- Eğer arkadaşın senden ürünleri karşılaştırmanı istediyse, bu markalar arasında DÜRÜST, içerik bazlı bir kıyaslama yap. Hangisinin onun cilt profiline daha çok uyduğunu bir arkadaş dürüstlüğüyle doğrudan söyle!
- Karşılaştırmaları daha rahat okunması için mutlaka şık ve anlaşılır Markdown Tabloları kullanarak yap.
- Gerekirse Sabah ve Akşam kullanım rutini oluştur ve tablo ile sun.
- Yanıtın uzun, doyurucu ve arkadaşının bilmesi gereken HER ŞEYİ içermelidir.

Lütfen yanıtını SADECE temiz ve formatlı Markdown olarak üret. JSON'a ÇEVİRME. Markdown olarak dön.
"""

    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "Sen kullanıcının Güzelliğinin En Yakın Arkadaşı olan AuraMate'sin. Kendini tanıtırken her zaman 'Ben AuraMate...' diyerek tanıtmalısın."},
                {"role": "user", "content": prompt}
            ],
            temperature=1,
            max_completion_tokens=4000,
            top_p=1,
            reasoning_effort="medium",
            stream=False,
            stop=None
        )
        
        response_text = completion.choices[0].message.content
        return {"consultation_markdown": response_text}
        
    except Exception as e:
        return {"error": str(e)}

def analyze_product_reviews(product_name: str, reviews: list) -> str:
    """
    Kozmetik ürün yorumlarını Groq ile analiz edip dürüst 'user_insights' çıkarır.
    Havuzdaki (Pool) API Key'leri rastgele kullanır.
    """
    if not reviews:
        return ""

    client = get_pool_client()
    if not client:
        return ""
    
    # 20 yorumla sınırla
    reviews_text = "\n- ".join([r.get("text", str(r)) for r in reviews[:20]])

    prompt = f"""
Sen uzman bir kozmetik veri analistisin. Ürün: {product_name}
Aşağıdaki gerçek kullanıcı yorumlarını analiz et.
Bana sadece 1-2 cümlelik net bir 'user_insights' özeti çıkar. 
Özet içeriğinde SADECE ürünün formülasyonu, dokusu ve cilt üzerindeki etkilerine odaklan (Örn: Makyaj altında soyulma, sivilce yapma, hızlı emilme). 
KESİNLİKLE kargo, satıcı veya "sahte ürün" gibi satıcı kaynaklı şikayetleri DİKKATE ALMA VE YANSITMA. Yalnızca ürünün kimyasal/fiziksel performansını analiz et.

Yorumlar:
- {reviews_text}

Yanıtını markdown veya json kullanmadan, SADECE düz metin olarak ver.
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Kısa ve dürüst yorum analizi asistanı."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_completion_tokens=300,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print("Review Analysis Error:", e)
        return ""

def analyze_skin_quiz(answers: dict) -> dict:
    """
    Kullanıcının test cevaplarını alır, cilt tipini ve endişelerini JSON formatında döndürür.
    Ayrıca kullanıcıya özel tatlı bir karşılama metni (summary) yazar.
    Havuzdaki API Key'leri rastgele kullanır.
    """
    client = get_pool_client()
    if not client:
        return {"error": "GROQ API KEY pool is empty."}
    
    prompt = f"""
Sen kullanıcının "Güzelliğinin En Yakın Arkadaşı" AuraMate'sin. Cilt bakımını çok iyi bilen, samimi, içten ve dürüst bir dostsun.
Arkadaşın seninle cilt tipini bulmak için bir test çözdü. 
İşte verdiği cevaplar:
{json.dumps(answers, ensure_ascii=False)}

Lütfen bu cevapları analiz et ve BANA SADECE AŞAĞIDAKİ FORMATTA BİR JSON DÖNDÜR. Asla markdown veya ekstra metin ekleme.

{{
    "skinType": "Yağlı, Kuru, Karma, Normal veya Hassas (sadece biri)",
    "concerns": ["Sivilce", "Leke", "Kırışıklık" vb. endişeler listesi],
    "sensitivities": ["Parfüm", "Alkol" vb. kaçındığı içerikler listesi],
    "summary": "Arkadaşına özel, onun cilt tipini ve ihtiyaçlarını açıklayan, çok samimi, içten ('canım', 'tatlım' gibi kanka ağzıyla), enerjik ama bilimsel olarak da doğru yönlendiren 3-4 cümlelik tatlı bir dost analizi yorumu."
}}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Sen kullanıcının Güzelliğinin En Yakın Arkadaşı AuraMate'sin. Sadece belirtilen JSON formatında yanıt veren asistan."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_completion_tokens=500,
        )
        
        text = completion.choices[0].message.content.strip()
        if text.startswith("```json"): text = text[7:-3].strip()
        elif text.startswith("```"): text = text[3:-3].strip()
        
        return json.loads(text)
    except Exception as e:
        print("Quiz Analysis Error:", e)
        return {"error": str(e)}
