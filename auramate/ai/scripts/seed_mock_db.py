import os
import sys

# Proje dizinini (PycharmProjects/auramate/auramate/) path'e ekliyoruz ki import'lar çalışsın.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.vector_store import collection, get_embedder

def seed_mock_data():
    if collection.count() > 0:
        print("Koleksiyonda zaten veri var. Mock veriler eklenmiyor.")
        return

    products = [
        # =========================
        # CİLT BAKIMI
        # =========================
        {
            "id": "cerave_oily_cleanser_mock",
            "doc": (
                "CeraVe Köpüren Temizleyici yağlı ciltler için uygundur. "
                "Sebum dengeleyici etkisi vardır ve niasinamid içerir. "
                "Günlük kullanım için güvenilirdir. Hassas ciltlerde fazla arındırıcı olabilir."
            ),
            "meta": {"domain": "cilt", "skin_type": "oily", "category": "temizleyici", "brand": "CeraVe", "rating": 4.8}
        },
        {
            "id": "effaclar_mat_mock",
            "doc": (
                "La Roche-Posay Effaclar Mat yağlı ciltler için "
                "parlamayı azaltan mat bitişli bir nemlendiricidir. "
                "Gün boyu yağ kontrolü sağlar. Kuru bölgelerde pul pul durabilir."
            ),
            "meta": {"domain": "cilt", "skin_type": "oily", "category": "nemlendirici", "brand": "La Roche-Posay", "rating": 4.6}
        },
        {
            "id": "cerave_dry_cleanser_mock",
            "doc": (
                "CeraVe Nemlendirici Temizleyici kuru ciltler için "
                "bariyer dostu ve nazik temizlik sunar. Nem kaybını önler. "
                "Yağlı ciltlerde temizleme hissi zayıf olabilir."
            ),
            "meta": {"domain": "cilt", "skin_type": "dry", "category": "temizleyici", "brand": "CeraVe", "rating": 4.7}
        },
        {
            "id": "cicaplast_b5_mock",
            "doc": (
                "Cicaplast Baume B5 hassas ve tahriş olmuş ciltler için "
                "bariyer onarıcı yoğun bir kremdir. Cildi yatıştırır. "
                "Yağlı ciltlerde ağır hissedilebilir."
            ),
            "meta": {"domain": "cilt", "skin_type": "sensitive", "category": "nemlendirici", "brand": "La Roche-Posay", "rating": 4.9}
        },

        # =========================
        # MAKYAJ
        # =========================
        {
            "id": "fenty_pro_filtr_mock",
            "doc": (
                "Fenty Beauty Pro Filt'r Foundation yağlı ciltler için "
                "uzun süre kalıcı ve mat bitişli bir fondötendir. Gözenek görünümünü azaltır. "
                "Kuru ciltlerde cakey görünebilir."
            ),
            "meta": {"domain": "makyaj", "skin_type": "oily", "category": "fondöten", "brand": "Fenty Beauty", "rating": 4.5}
        },
        {
            "id": "nars_sheer_glow_mock",
            "doc": (
                "NARS Sheer Glow Foundation kuru ciltler için "
                "doğal ve ışıltılı bitiş sunar. Sağlıklı görünüm sağlar. "
                "Yağlı ciltlerde parlama yapabilir."
            ),
            "meta": {"domain": "makyaj", "skin_type": "dry", "category": "fondöten", "brand": "NARS", "rating": 4.6}
        },
        {
            "id": "maybelline_fit_me_mock",
            "doc": (
                "Maybelline Fit Me Matte fondöten yağlı ve karma ciltler için "
                "mat bitişli günlük kullanım ürünüdür. Fiyat performans ürünü. "
                "Hassas ciltlerde kuruluk yapabilir."
            ),
            "meta": {"domain": "makyaj", "skin_type": "combination", "category": "fondöten", "brand": "Maybelline", "rating": 4.4}
        },

        # =========================
        # SAÇ BAKIMI
        # =========================
        {
            "id": "olaplex_no3_mock",
            "doc": (
                "Olaplex No.3 yıpranmış ve işlem görmüş saçlar için "
                "bağ onarıcı bakım ürünüdür. Kimyasal hasarı onarır. "
                "Nem vermez, kremle desteklenmelidir."
            ),
            "meta": {"domain": "sac", "skin_type": "yıpranmış", "category": "bakım", "brand": "Olaplex", "rating": 4.6}
        },
        {
            "id": "ogx_coconut_curls_mock",
            "doc": (
                "OGX Coconut Curls Cream kıvırcık saçlar için "
                "bukle belirginliği sağlar. Elektriklenmeyi azaltır. "
                "Fazla kullanımda ağırlaştırabilir."
            ),
            "meta": {"domain": "sac", "skin_type": "kıvırcık", "category": "krem", "brand": "OGX", "rating": 4.4}
        },
        {
            "id": "elseve_dream_long_mock",
            "doc": (
                "Elseve Dream Long düz ve uzun saçlar için "
                "besleyici bakım sunar. Parlaklık kazandırır. "
                "İnce telli saçlarda ağır olabilir."
            ),
            "meta": {"domain": "sac", "skin_type": "düz", "category": "şampuan", "brand": "L'Oréal Elseve", "rating": 4.3}
        }
    ]

    print("Mock Veriler Embed Ediliyor ve ChromaDB'ye Yazılıyor...")
    
    docs = [p["doc"] for p in products]
    embeddings = get_embedder().encode(docs).tolist()

    collection.add(
        documents=docs,
        embeddings=embeddings,
        metadatas=[p["meta"] for p in products],
        ids=[p["id"] for p in products]
    )
    print("Veritabanı beslendi!")

if __name__ == "__main__":
    seed_mock_data()
