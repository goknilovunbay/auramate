import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_reviews_pipeline(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """
    Çok katmanlı bot ve spam filtreleme pipeline'ı.
    Ortalama ham verinin %15-30'unu temizler.
    """
    original_count = len(df)

    # ── Katman 1: Kural Tabanlı Filtreler ──────────────────────────────────
    # 1. Çok kısa/uzun yorumları at
    df = df[df[text_col].str.len().between(20, 2000)].copy()

    # 2. Emoji-sadece yorumları filtrele (en az 1 harf olmalı)
    df = df[df[text_col].str.contains(r"[a-zA-ZğüşıöçĞÜŞİÖÇ]", regex=True)]

    # 3. URL veya telefon numarası içerenleri at (reklam/spam riski)
    df = df[~df[text_col].str.contains(r"http|www\.|\b0[0-9]{10}\b", regex=True)]

    # 4. Sadece büyük harf / klavye çöpü yorumları at
    df = df[~df[text_col].str.match(r"^[A-ZĞÜŞİÖÇ\s!.]{10,}$")]

    after_rules = len(df)

    # ── Katman 2: Duplikasyon Tespiti (Bot Yorumlar) ───────────────────────
    if len(df) > 1:
        tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), max_features=5000)
        matrix = tfidf.fit_transform(df[text_col])
        sim = cosine_similarity(matrix)

        to_drop: set[int] = set()
        for i in range(len(sim)):
            if i in to_drop:
                continue
            for j in range(i + 1, len(sim)):
                if sim[i][j] > 0.90:   # %90 üzeri benzerlik = muhtemelen bot
                    to_drop.add(j)

        df = df.drop(df.index[list(to_drop)]).reset_index(drop=True)

    # ── Özet ───────────────────────────────────────────────────────────────
    stats = {
        "original": original_count,
        "after_rules": after_rules,
        "after_dedup": len(df),
        "removed_total": original_count - len(df),
        "removal_rate": f"{(1 - len(df)/original_count) * 100:.1f}%",
    }
    print(f"[Temizleme] {stats}")
    return df


def extract_time_mentions(text: str) -> list[str]:
    """
    Yorumdan süre ifadelerini çıkarır.
    Kalıcılık metriği için: '8 saat', 'tüm gün', 'öğleden sonra solar' vb.
    """
    patterns = [
        r"\d+\s*saat",
        r"tüm\s*gün",
        r"sabahtan\s*akşama",
        r"öğleden\s*sonra\s*\w+",
        r"gün\s*boyu",
        r"\d+\s*dakika",
    ]
    found = []
    for pattern in patterns:
        found.extend(re.findall(pattern, text.lower()))
    return found


def normalize_inci(raw_inci_string: str) -> list[str]:
    """
    Ürün sayfasından çekilen ham INCI string'ini temizlenmiş listeye çevirir.
    Virgül/slash/newline ile ayrılmış girişleri işler.
    """
    raw = re.sub(r"\(.*?\)", "", raw_inci_string)           # Parantez içini kaldır
    raw = re.sub(r"\[.*?\]", "", raw)                        # Köşeli parantez kaldır
    ingredients = re.split(r"[,/\n;]+", raw)
    cleaned = [ing.strip().title() for ing in ingredients if len(ing.strip()) > 2]
    return list(dict.fromkeys(cleaned))                      # Sırayı koruyarak tekilleştir
