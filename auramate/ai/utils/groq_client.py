import os
import json
from groq import Groq
from models.scoring import ABSA_PROMPT
from dotenv import load_dotenv

load_dotenv()

client = Groq()

DEFAULT_MODEL = "openai/gpt-oss-120b"


def _groq_json_call(system: str, user: str, model: str = DEFAULT_MODEL) -> dict:
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=1,
        max_completion_tokens=2048,
        top_p=1,
        reasoning_effort="medium",
        stream=True,
        stop=None
    )
    
    # Chunk accumulation
    raw = ""
    for chunk in completion:
        raw += chunk.choices[0].delta.content or ""
        
    raw = raw.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def analyze_review_batch(reviews: list[str], product_name: str) -> dict:
    """
    Groq ile toplu yorum analizi — tek API çağrısında özetleme + sentiment.
    Ücretsiz tier: Günlük 1000 istek / dakikada 30 istek.
    """
    combined = "\n---\n".join(reviews[:20])  # Token limiti için max 20 yorum

    return _groq_json_call(
        system="Sen bir kozmetik ürün analisti asistanısın. Yanıtlarını SADECE JSON formatında ver.",
        user=f"""Ürün: {product_name}
Yorumlar: {combined}

Döndür:
{{
  "overall_sentiment": "positive|neutral|negative",
  "pros_summary": "max 3 madde Türkçe",
  "cons_summary": "max 3 madde Türkçe",
  "skin_type_mentioned": [],
  "repurchase_rate": 0
}}""",
    )


def analyze_single_review_absa(review_text: str) -> dict:
    """
    Tek yorumdan ABSA metrikleri çıkarır.
    Oksitlenme tespiti için few-shot örnekler içerir.
    """
    few_shot = """
Örnekler (oksitlenme):
- "Taktıktan 2 saat sonra turuncu oldu" → oxidation_risk: high
- "Renk hiç değişmedi, sabah-akşam aynı" → oxidation_risk: none
- "Fotoğrafta farklı görünüyor" → oxidation_risk: medium
"""
    return _groq_json_call(
        system=f"Sen bir kozmetik analist asistanısın. SADECE JSON döndür.\n{few_shot}",
        user=ABSA_PROMPT.format(review_text=review_text),
    )


def compare_claim_vs_reality(marketing_claim: str, reviews_analysis: dict) -> dict:
    """
    Pazarlama iddiasını kullanıcı verisiyle karşılaştırır.
    Dürüst Asistan modeli için temel fonksiyon.
    """
    return _groq_json_call(
        system="Sen bir tüketici hakları analistissin. SADECE JSON döndür.",
        user=f"""Pazarlama iddiası: '{marketing_claim}'
Kullanıcı analizi: {json.dumps(reviews_analysis, ensure_ascii=False)}

Bu iddia kullanıcı yorumlarıyla destekleniyor mu?
Yanıt: {{"verdict": "confirmed|misleading|partial", "confidence": 0, "explanation": "kısa Türkçe açıklama"}}""",
    )


def generate_honest_summary(product_name: str, profile_summary: str, score: int, pros: list, cons: list) -> str:
    completion = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Sen AuraMate'in Dürüst Asistan'ısın. "
                    "Kullanıcıya hem neden alması hem de almaması gerektiğini net ve samimi anlat. "
                    "Türkçe yaz, maksimum 3 paragraf."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Ürün: {product_name}\n"
                    f"Kullanıcı Profili: {profile_summary}\n"
                    f"Uyum Skoru: {score}/100\n"
                    f"Artılar: {pros}\n"
                    f"Eksiler: {cons}\n"
                    "Bu ürün hakkında kısa, dürüst bir değerlendirme yaz."
                ),
            },
        ],
        temperature=1,
        max_completion_tokens=2048,
        top_p=1,
        reasoning_effort="medium",
        stream=True,
        stop=None
    )
    raw = ""
    for chunk in completion:
        raw += chunk.choices[0].delta.content or ""
    return raw

def general_chat_response(profile_summary: str, prompt: str) -> str:
    completion = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Sen AuraMate'in Dürüst Asistan'ısın. Kozmetik uzmanısın. Kullanıcı profilini dikkate alarak soruları samimi ve dürüst bir şekilde cevapla.\n"
                    f"Kullanıcı Profili: {profile_summary}"
                ),
            },
            {
                "role": "user",
                "content": prompt
            },
        ],
        temperature=1,
        max_completion_tokens=2048,
        top_p=1,
        reasoning_effort="medium",
        stream=True,
        stop=None
    )
    raw = ""
    for chunk in completion:
        raw += chunk.choices[0].delta.content or ""
    return raw
