import os
import json
from openai import OpenAI
from models.scoring import ABSA_PROMPT

# OPENAI_BASE_URL (Eğer OpenRouter/LocalAI kullanılacaksa .env'ye eklenecek)
custom_base_url = os.environ.get("OPENAI_BASE_URL")
api_key = os.environ.get("OPENAI_API_KEY", "dummy_key_to_allow_ui_render")

client = OpenAI(
    api_key=api_key,
    base_url=custom_base_url if custom_base_url else None
)

# Groq yerine istenen OpenAI uyumlu / OpenRouter modeli
DEFAULT_MODEL = "openai/gpt-oss-120b"


def _openai_json_call(system: str, user: str, model: str = DEFAULT_MODEL, max_tokens: int = 512) -> dict:
    """
    OpenAI (veya uyumlu API) çağrısı yapar, JSON parse eder.
    """
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.1,
        max_tokens=max_tokens,
    )
    raw = response.choices[0].message.content.strip()
    # Markdown code block varsa temizle
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def analyze_review_batch(reviews: list[str], product_name: str) -> dict:
    """
    Toplu yorum analizi — tek API çağrısında özetleme + sentiment.
    """
    combined = "\\n---\\n".join(reviews[:20])

    return _openai_json_call(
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
}}"""
    )


def analyze_single_review_absa(review_text: str) -> dict:
    """
    Tek yorumdan ABSA metrikleri çıkarır.
    """
    few_shot = """
Örnekler (oksitlenme):
- "Taktıktan 2 saat sonra turuncu oldu" → oxidation_risk: high
- "Renk hiç değişmedi, sabah-akşam aynı" → oxidation_risk: none
- "Fotoğrafta farklı görünüyor" → oxidation_risk: medium
"""
    return _openai_json_call(
        system=f"Sen bir kozmetik analist asistanısın. SADECE JSON döndür.\\n{few_shot}",
        user=ABSA_PROMPT.format(review_text=review_text),
    )


def compare_claim_vs_reality(marketing_claim: str, reviews_analysis: dict) -> dict:
    """
    Pazarlama iddiasını kullanıcı verisiyle karşılaştırır.
    """
    return _openai_json_call(
        system="Sen bir tüketici hakları analistissin. SADECE JSON döndür.",
        user=f"""Pazarlama iddiası: '{marketing_claim}'
Kullanıcı analizi: {json.dumps(reviews_analysis, ensure_ascii=False)}

Bu iddia kullanıcı yorumlarıyla destekleniyor mu?
Yanıt: {{"verdict": "confirmed|misleading|partial", "confidence": 0, "explanation": "kısa Türkçe açıklama"}}"""
    )


def generate_honest_summary(product_name: str, profile_summary: str, score: int, pros: list, cons: list) -> str:
    """
    Kullanıcıya özel, dürüst ve kişiselleştirilmiş özet üretir.
    """
    response = client.chat.completions.create(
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
                    f"Ürün: {product_name}\\n"
                    f"Kullanıcı Profili: {profile_summary}\\n"
                    f"Uyum Skoru: {score}/100\\n"
                    f"Artılar: {pros}\\n"
                    f"Eksiler: {cons}\\n"
                    "Bu ürün hakkında kısa, dürüst bir değerlendirme yaz."
                ),
            },
        ],
        temperature=0.4,
        max_tokens=400,
    )
    return response.choices[0].message.content


def general_chat_response(profile_summary: str, prompt: str) -> str:
    """Genel sohbet edebilmek için."""
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Sen AuraMate'in Dürüst Asistan'ısın. Kozmetik uzmanısın. Kullanıcı profilini dikkate alarak soruları samimi ve dürüst bir şekilde cevapla.\\n"
                    f"Kullanıcı Profili: {profile_summary}"
                ),
            },
            {
                "role": "user",
                "content": prompt
            },
        ],
        temperature=0.5,
        max_tokens=600,
    )
    return response.choices[0].message.content
