from models.user_profile import UserProfile, ALLERGEN_MAP, ALLERGEN_RISK, SKIN_HEROES
from typing import Optional
import json


def score_skincare_product(product_inci: list[str], profile: UserProfile) -> dict:
    """
    Kullanıcı profiline göre cilt bakımı ürününü skorlar.
    Pozitif içerikler +2, alerjenler -5 puan alır.
    """
    score = 0
    reasons_good, reasons_bad = [], []

    # Pozitif Etkileşimler
    for hero in SKIN_HEROES.get(profile.skin_type, []):
        if any(hero.lower() in ing.lower() for ing in product_inci):
            score += 2
            reasons_good.append(f"{hero} — {profile.skin_type} cilt için ideal")

    # Negatif Etkileşimler (Alerjenler)
    for allergen in profile.allergens:
        mapped = ALLERGEN_MAP.get(allergen, [])
        found = [m for m in mapped if any(m.lower() in ing.lower() for ing in product_inci)]
        if found:
            risk = ALLERGEN_RISK.get(allergen, "MEDIUM")
            penalty = -5 if risk == "HIGH" else -3 if risk == "MEDIUM" else -1
            score += penalty
            reasons_bad.append(f"⚠️ {allergen} alerjeni tespit edildi: {', '.join(found)}")

    # Kullanıcının kaçındığı içerikler
    for avoid in profile.avoid_ingredients:
        if any(avoid.lower() in ing.lower() for ing in product_inci):
            score -= 3
            reasons_bad.append(f"🚫 Kaçınılan içerik bulundu: {avoid}")

    # Skor 0-100 aralığına normalize et
    normalized = min(100, max(0, 50 + score * 5))

    return {
        "score": normalized,
        "pros": reasons_good,
        "cons": reasons_bad,
        "raw_score": score,
    }


def check_hair_product_safety(product_inci: list[str], profile: UserProfile) -> dict:
    """
    Saç bakımı ürününü CG Metodu ve saç tipine göre denetler.
    """
    warnings = []
    positives = []
    cg_compatible = True

    HAIR_UNSAFE = {
        "harsh_sulfates": ["Sodium Lauryl Sulfate", "Ammonium Lauryl Sulfate"],
        "non_water_soluble_silicones": ["Dimethicone", "Amodimethicone", "Cyclopentasiloxane"],
    }
    HAIR_SAFE = ["Cetyl Alcohol", "Cetearyl Alcohol", "Glycerin", "Panthenol", "Aloe Vera", "Aloe Barbadensis"]

    # Sert sülfat kontrolü
    if profile.hair_type in ["3b-curly", "4c-coily"]:
        for sulfate in HAIR_UNSAFE["harsh_sulfates"]:
            if any(sulfate.lower() in ing.lower() for ing in product_inci):
                warnings.append(f"🔴 Sert sülfat ({sulfate}) — kıvırcık saçta CG uyumsuz")
                cg_compatible = False

    # Su çözünmez silikon
    for silicone in HAIR_UNSAFE["non_water_soluble_silicones"]:
        if any(silicone.lower() in ing.lower() for ing in product_inci):
            warnings.append(f"🟡 Su çözünmez silikon ({silicone}) — birikim yapabilir")
            cg_compatible = False

    # Güvenli bileşenler
    for safe in HAIR_SAFE:
        if any(safe.lower() in ing.lower() for ing in product_inci):
            positives.append(f"✅ {safe} — nemlendiricI/yapılandırıcı")

    return {
        "cg_compatible": cg_compatible,
        "warnings": warnings,
        "positives": positives,
    }


ABSA_PROMPT = """
Aşağıdaki kozmetik ürün yorumunu analiz et.
Şu metrikleri JSON formatında döndür:

{{
  "longevity_score": 0-10,
  "oxidation_risk": "none|low|medium|high",
  "pigmentation_score": 0-10,
  "transfer_proof": true|false,
  "skin_type_match": ["oily","dry","combination","all"],
  "sentiment": "positive|neutral|negative",
  "key_phrases": ["fiyatına değer", "renk güzel ama..."]
}}

Sadece JSON döndür, açıklama ekleme.
Yorum: {review_text}
"""


def build_recommendation_card(product: dict, score_result: dict, ai_summary: dict) -> str:
    """
    Dürüst Asistan formatında öneri kartı oluşturur.
    """
    lines = [
        f"━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"🧴 ÖNERI KARTI — {product.get('name', 'Bilinmeyen Ürün')}",
        f"━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"Profil Uyum Skoru: {score_result['score']}/100\n",
        "✅ NEDEN ALMALSIN:",
    ]
    for pro in score_result.get("pros", []):
        lines.append(f"  • {pro}")
    if ai_summary.get("pros_summary"):
        lines.append(f"  • Kullanıcı özeti: {ai_summary['pros_summary']}")

    lines.append("\n⚠️ DİKKAT EDİLECEKLER:")
    for con in score_result.get("cons", []):
        lines.append(f"  • {con}")
    if ai_summary.get("cons_summary"):
        lines.append(f"  • Kullanıcı şikâyeti: {ai_summary['cons_summary']}")

    repurchase = ai_summary.get("repurchase_rate")
    if repurchase is not None:
        lines.append(f"\n📊 Tekrar satın alma oranı: %{repurchase}")

    lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━")
    return "\n".join(lines)
