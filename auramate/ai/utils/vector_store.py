import chromadb
from sentence_transformers import SentenceTransformer
from models.user_profile import UserProfile
from typing import Optional

# -----------------------------------------------------------
# Embedding modeli seçimi:
#   paraphrase-multilingual-MiniLM-L12-v2   → hafif & hızlı
#   paraphrase-multilingual-mpnet-base-v2   → yüksek kalite (önerilir)
# -----------------------------------------------------------
EMBEDDING_MODEL = "paraphrase-multilingual-mpnet-base-v2"

_embedder: Optional[SentenceTransformer] = None

def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBEDDING_MODEL)
    return _embedder

chroma_client = chromadb.PersistentClient(path="./auramate_db")

collection = chroma_client.get_or_create_collection(
    name="product_reviews",
    metadata={"hnsw:space": "cosine"},  # Kozmetik yorumlar için cosine mesafesi
)


def index_product_reviews(product_id: str, reviews: list[dict]) -> int:
    """
    Ürün yorumlarını metadata ile birlikte vektör DB'ye ekler.
    Her yorum: {'text': str, 'skin_type': str, 'sentiment': str, 'rating': int, 'date': str}
    Mevcut kayıtlar güncellenir (upsert).
    """
    if not reviews:
        return 0

    texts = [r["text"] for r in reviews]
    embeddings = get_embedder().encode(texts).tolist()

    collection.upsert(
        ids=[f"{product_id}_{i}" for i in range(len(reviews))],
        embeddings=embeddings,
        documents=texts,
        metadatas=[
            {
                "product_id": product_id,
                "skin_type":  r.get("skin_type", "unknown"),
                "sentiment":  r.get("sentiment", "neutral"),
                "rating":     r.get("rating", 3),
                "date":       r.get("date", ""),
            }
            for r in reviews
        ],
    )
    return len(reviews)


def retrieve_relevant_reviews(
    user_query: str,
    profile: UserProfile,
    product_id: str,
    n_results: int = 10,
    filter_by_skin_type: bool = True,
) -> list[str]:
    """
    Kullanıcı profilini sorguya entegre ederek kişiselleştirilmiş retrieval yapar.
    Context-Aware Query: profil bilgisi sorguya eklenerek alakalı yorumlar önce gelir.
    """
    enriched_query = (
        f"{user_query} "
        f"cilt tipi:{profile.skin_type} "
        f"{' '.join(profile.skin_concerns)}"
    )
    query_embedding = get_embedder().encode([enriched_query]).tolist()

    where_filter: dict = {"product_id": product_id}
    if filter_by_skin_type and profile.skin_type != "unknown":
        where_filter = {
            "$and": [
                {"product_id": product_id},
                {"$or": [{"skin_type": profile.skin_type}, {"skin_type": "all"}]},
            ]
        }

    try:
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where=where_filter,
        )
        return results["documents"][0] if results["documents"] else []
    except Exception:
        # Filtre sonuç döndürmezse filtresiz dene
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=n_results,
            where={"product_id": product_id},
        )
        return results["documents"][0] if results["documents"] else []


def get_collection_stats() -> dict:
    """Vektör DB'deki toplam kayıt ve koleksiyon bilgisi."""
    return {
        "total_reviews": collection.count(),
        "collection_name": collection.name,
        "embedding_model": EMBEDDING_MODEL,
    }
