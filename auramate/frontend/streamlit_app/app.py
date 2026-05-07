import streamlit as st
import json
from dotenv import load_dotenv
load_dotenv()
import sys
import os
# AI dizinini path'e al ki importlar çökmesin
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../ai')))

from models.user_profile import UserProfile
from models.scoring import score_skincare_product, build_recommendation_card
from utils.groq_client import analyze_review_batch, generate_honest_summary, general_chat_response
from utils.vector_store import retrieve_relevant_reviews, get_collection_stats

# ── Sayfa Ayarları ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AuraMate AI",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Oturum Durumu Başlatma ──────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user_profile" not in st.session_state:
    st.session_state.user_profile = None
if "page" not in st.session_state:
    st.session_state.page = "profile"


# ═══════════════════════════════════════════════════════════════════════════
# 1. PROFİL OLUŞTURMA SAYFASI
# ═══════════════════════════════════════════════════════════════════════════
def profile_page():
    st.title("🌸 AuraMate — Kozmetik Alışveriş Asistanın")
    st.subheader("Sana özel öneriler için profilini oluştur")

    if "quiz_step" not in st.session_state:
        st.session_state.quiz_step = 1
    if "profile_data" not in st.session_state:
        st.session_state.profile_data = {}

    pd = st.session_state.profile_data

    steps = ["Cilt Bilgileri", "Saç Bilgileri", "Güvenlik & Bütçe"]
    st.progress(st.session_state.quiz_step / len(steps))
    st.caption(f"Adım {st.session_state.quiz_step} / {len(steps)}: {steps[st.session_state.quiz_step - 1]}")

    if st.session_state.quiz_step == 1:
        st.markdown("### 🧴 Cilt Bilgilerin")
        pd["skin_type"] = st.selectbox(
            "Cilt Tipiniz",
            ["oily", "dry", "combination", "normal", "sensitive"],
            format_func=lambda x: {
                "oily": "Yağlı", "dry": "Kuru", "combination": "Karma",
                "normal": "Normal", "sensitive": "Hassas"
            }[x]
        )
        pd["skin_concerns"] = st.multiselect(
            "Cilt Endişeleri",
            ["acne", "hyperpigmentation", "aging", "dehydration", "redness", "pores"],
            format_func=lambda x: {
                "acne": "Akne/Sivilce", "hyperpigmentation": "Leke",
                "aging": "Yaşlanma", "dehydration": "Nem Kaybı",
                "redness": "Kızarıklık", "pores": "Gözenekler",
            }[x]
        )
        pd["skin_tone"] = st.selectbox("Ten Rengi", ["fair", "medium", "olive", "deep"])

        if st.button("Sonraki Adım ➡️", type="primary"):
            st.session_state.quiz_step = 2
            st.rerun()

    elif st.session_state.quiz_step == 2:
        st.markdown("### 💆 Saç Bilgilerin")
        pd["hair_type"] = st.selectbox(
            "Saç Tipiniz",
            ["1a-straight", "2c-wavy", "3b-curly", "4c-coily", "unknown"],
            format_func=lambda x: {
                "1a-straight": "Düz", "2c-wavy": "Dalgalı",
                "3b-curly": "Kıvırcık", "4c-coily": "Afro", "unknown": "Bilmiyorum",
            }[x]
        )
        pd["hair_concerns"] = st.multiselect(
            "Saç Endişeleri",
            ["frizz", "damage", "oily_scalp", "hair_loss", "dryness"],
            format_func=lambda x: {
                "frizz": "Kabarma", "damage": "Hasar/Kırık Uçlar",
                "oily_scalp": "Yağlı Saç Derisi", "hair_loss": "Dökülme",
                "dryness": "Kuruluk",
            }[x]
        )

        col1, col2 = st.columns(2)
        if col1.button("⬅️ Önceki Adım"):
            st.session_state.quiz_step = 1
            st.rerun()
        if col2.button("Sonraki Adım ➡️", type="primary"):
            st.session_state.quiz_step = 3
            st.rerun()

    elif st.session_state.quiz_step == 3:
        st.markdown("### 🚨 Güvenlik, Tercihler ve Bütçe")
        pd["allergens"] = st.multiselect(
            "Alerjenler / Kaçındığınız Maddeler",
            ["fragrance", "parabens", "sulfates", "silicones", "alcohol", "nuts", "gluten"],
            format_func=lambda x: {
                "fragrance": "Parfüm/Koku", "parabens": "Parabenler",
                "sulfates": "Sülfatlar", "silicones": "Silikonlar",
                "alcohol": "Alkol", "nuts": "Kuruyemiş türevleri", "gluten": "Gluten",
            }[x]
        )

        col_a, col_b = st.columns(2)
        with col_a:
            pd["prefer_vegan"] = st.checkbox("🌱 Vegan ürünleri tercih ederim")
            pd["gluten_free"] = st.checkbox("🌾 Gluten-free tercih ederim")
        with col_b:
            pd["prefer_cruelty_free"] = st.checkbox("🐰 Cruelty-free tercih ederim")
            pd["eco_friendly"] = st.checkbox("♻️ Çevre Dostu içerikler")

        st.markdown("**Bütçe Aralığı (₺)**")
        pd["budget_range"] = st.slider(
            "Fiyat Aralığı Seçiniz",
            min_value=0, max_value=5000, value=(200, 1500), step=50
        )

        col1, col2 = st.columns(2)
        if col1.button("⬅️ Önceki Adım"):
            st.session_state.quiz_step = 2
            st.rerun()
        if col2.button("Profilimi Kaydet ve Başla 🚀", type="primary"):
            st.session_state.user_profile = UserProfile(
                skin_type=pd.get("skin_type", "normal"),
                skin_concerns=pd.get("skin_concerns", []),
                skin_tone=pd.get("skin_tone", "medium"),
                hair_type=pd.get("hair_type", "unknown"),
                hair_concerns=pd.get("hair_concerns", []),
                allergens=pd.get("allergens", []),
                prefer_vegan=pd.get("prefer_vegan", False),
                prefer_cruelty_free=pd.get("prefer_cruelty_free", False),
                eco_friendly=pd.get("eco_friendly", False),
                gluten_free=pd.get("gluten_free", False),
                budget_min=pd.get("budget_range", (200, 1500))[0],
                budget_max=pd.get("budget_range", (200, 1500))[1],
            )
            st.session_state.page = "chat"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════
# 2. CHATBOT SAYFASI
# ═══════════════════════════════════════════════════════════════════════════
def chat_page():
    profile: UserProfile = st.session_state.user_profile

    st.title("🌸 AuraMate — Dürüst Kozmetik Asistanın")

    # Sidebar — Profil Özeti
    with st.sidebar:
        st.markdown("### 👤 Profil Özetin")
        st.write(f"**Cilt:** {profile.skin_type}")
        if profile.skin_concerns:
            st.write(f"**Endişeler:** {', '.join(profile.skin_concerns)}")
        if profile.allergens:
            st.write(f"**Alerjenler:** {', '.join(profile.allergens)}")
        st.write(f"**Bütçe:** {profile.budget_min}₺ - {profile.budget_max}₺")
        st.divider()
        if st.button("🔄 Profili Sıfırla"):
            st.session_state.user_profile = None
            st.session_state.page = "profile"
            st.session_state.messages = []
            st.rerun()
        if st.button("📊 Ürün Karşılaştırma Modu"):
            st.session_state.page = "compare"
            st.rerun()

        # DB istatistikleri
        try:
            stats = get_collection_stats()
            st.divider()
            st.caption(f"🗄️ DB: {stats['total_reviews']} yorum indeksli")
        except Exception:
            pass

    # Geçmiş mesajları göster
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Yeni mesaj girişi
    if prompt := st.chat_input("Ürün sorunuzu sorun... (örn: 'Cerave yağlı cilde uygun mu?')"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Yapay zeka analiz yapıyor..."):
                profile_summary = f"Cilt: {profile.skin_type}, Endişe: {','.join(profile.skin_concerns)}, Alerjen: {','.join(profile.allergens)}"
                
                try:
                    response = general_chat_response(profile_summary=profile_summary, prompt=prompt)
                except Exception as e:
                    response = f"**Hata:** API çağrısında bir sorun oluştu. Daha fazla detay: {e}"
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})


# ═══════════════════════════════════════════════════════════════════════════
# 3. ÜRÜN KARŞILAŞTIRMA SAYFASI
# ═══════════════════════════════════════════════════════════════════════════
def compare_page():
    st.title("📊 Ürün Karşılaştırma Modu")
    st.caption("2-3 ürünü yan yana karşılaştır")

    if st.button("← Sohbete Dön"):
        st.session_state.page = "chat"
        st.rerun()

    # Demo ürünler — gerçek veriyle replace edilecek (image_url'ler mock api ile test edilebilir)
    demo_products = [
        {"name": "Cerave Nemlendirici", "match_score": 87, "image_url": "https://via.placeholder.com/150", "pros": ["Ceramide içerir", "Parfümsüz", "Çevre Dostu"], "cons": ["Phenoxyethanol var"], "ai_summary": "Gözenek tıkamayan, kuru ciltler için güçlü bariyer."},
        {"name": "Neutrogena Hydro Boost", "match_score": 74, "image_url": "https://via.placeholder.com/150", "pros": ["Hyaluronic acid", "Hafif tekstür", "Vegan"], "cons": ["Koku içerebilir"], "ai_summary": "Akneli ciltler için hafif, su bazlı yapısıyla öne çıkıyor."},
        {"name": "La Roche-Posay Toleriane", "match_score": 91, "image_url": "https://via.placeholder.com/150", "pros": ["Niacinamide", "Cruelty-Free"], "cons": ["Yüksek fiyat"], "ai_summary": "Hassas ve kombinasyonlu cilt için formüle edilmiş mükemmel tercih."},
    ]

    cols = st.columns(len(demo_products))
    for col, product in zip(cols, demo_products):
        with col:
            st.subheader(product["name"])
            if product.get("image_url"):
                st.image(product["image_url"], width=150)
            
            st.metric("Uyum Skoru", f"{product['match_score']}/100")
            st.progress(product["match_score"] / 100)
            with st.expander("Detaylar"):
                for pro in product["pros"]:
                    st.success(f"✅ {pro}")
                for con in product["cons"]:
                    st.warning(f"⚠️ {con}")
                st.info(f"🤖 {product['ai_summary']}")


# ═══════════════════════════════════════════════════════════════════════════
# YÖNLENDIRICI
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.page == "profile" or st.session_state.user_profile is None:
    profile_page()
elif st.session_state.page == "compare":
    compare_page()
else:
    chat_page()
