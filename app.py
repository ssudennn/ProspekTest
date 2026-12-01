import os
import json
import streamlit as st
from groq import Groq

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="ProspekTest | Akıllı İlaç Prospektüs Denetçisi",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- SUNUCU DİZİNİ ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ILAC_KLASORU = os.path.join(BASE_DIR, "ilaclar")

# --- ESTETİK, YÜKSEK KONTRASTLI & MODERN KLİNİK CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #F0F4F8 !important;
        color: #0F172A !important;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Tüm Form Elemanları İçin Kesin Kontrast */
    div[data-testid="stRadio"] label, div[data-testid="stRadio"] p,
    div[data-testid="stSelectbox"] label, div[data-testid="stTextArea"] label,
    div[data-testid="stExpander"] summary p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    div[data-baseweb="select"] > div, textarea {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 12px !important;
    }
    div[data-baseweb="select"] span {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    /* Üst Başlık (Hero) Kartı */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #0F766E 100%);
        padding: 2.2rem 2.5rem;
        border-radius: 20px;
        margin-bottom: 1.4rem;
        box-shadow: 0 14px 30px -8px rgba(15, 23, 42, 0.25);
        position: relative;
        overflow: hidden;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.16);
        color: #FFFFFF !important;
        padding: 0.35rem 0.95rem;
        border-radius: 999px;
        font-size: 0.83rem;
        font-weight: 600;
        margin-bottom: 0.75rem;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }
    .hero-title {
        font-size: 2.3rem !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
        margin: 0 0 0.45rem 0 !important;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.03rem !important;
        color: #F1F5F9 !important;
        margin: 0 !important;
        line-height: 1.6 !important;
    }
    .hero-subtitle b {
        color: #5EEAD4 !important;
    }

    /* TİTCK & TEB Görünür Üst Rehber Şeridi */
    .titck-banner {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 4px solid #0D9488;
        border-radius: 16px;
        padding: 1.3rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }
    .titck-banner-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A !important;
        margin-bottom: 0.85rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .titck-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 0.85rem;
    }
    .titck-item {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.9rem 1rem;
    }
    .titck-item-head {
        font-size: 0.92rem;
        font-weight: 700;
        color: #0F766E !important;
        margin-bottom: 0.3rem;
        display: block;
    }
    .titck-item-text {
        font-size: 0.84rem;
        color: #334155 !important;
        line-height: 1.45;
    }

    /* Özel KPI Metrik Kartları (Görünmeme Sorunu Kesin Çözüldü) */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
        gap: 1rem;
        margin: 1.2rem 0 1.5rem 0;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748B !important;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        margin-bottom: 0.35rem;
        display: block;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 800;
        color: #0F172A !important;
        line-height: 1.2;
        display: block;
    }
    .kpi-badge-red {
        display: inline-block;
        margin-top: 0.45rem;
        background-color: #FEE2E2;
        color: #991B1B !important;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
    }
    .kpi-badge-teal {
        display: inline-block;
        margin-top: 0.45rem;
        background-color: #CCFBF1;
        color: #115E59 !important;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
    }

    /* Altın Kural Şeridi */
    .life-strip {
        background: linear-gradient(90deg, #ECFDF5 0%, #F0FDFA 100%);
        border: 1px solid #99F6E4;
        border-left: 6px solid #0D9488;
        padding: 1.15rem 1.4rem;
        border-radius: 14px;
        margin-bottom: 1rem;
    }
    .life-strip-title {
        font-weight: 700;
        font-size: 1rem;
        color: #0F766E !important;
        display: block;
        margin-bottom: 0.3rem;
    }
    .life-strip-body {
        font-size: 0.96rem;
        color: #134E4A !important;
        line-height: 1.55;
    }

    /* Sol Panel: Standart AI Özeti Kartı */
    .summary-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 5px solid #64748B;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }
    .summary-item {
        background-color: #F8FAFC;
        border-left: 3px solid #94A3B8;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.65rem;
        font-size: 0.94rem;
        color: #1E293B !important;
        line-height: 1.5;
    }
    .auditor-note {
        background-color: #F1F5F9;
        padding: 0.9rem 1rem;
        border-radius: 10px;
        margin-top: 1rem;
        font-size: 0.9rem;
        color: #334155 !important;
        line-height: 1.5;
    }

    /* Sağ Panel: Denetim Uyarı Kartları */
    .audit-wrapper {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 5px solid #DC2626;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }
    .alert-danger {
        background-color: #FEF2F2;
        border: 1px solid #FECACA;
        border-left: 6px solid #DC2626;
        padding: 1.15rem 1.35rem;
        border-radius: 12px;
        margin-bottom: 0.95rem;
    }
    .alert-danger .card-head { color: #991B1B !important; font-size: 1.02rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-danger .card-body { color: #7F1D1D !important; font-size: 0.94rem; line-height: 1.55; }

    .alert-warning {
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 6px solid #D97706;
        padding: 1.15rem 1.35rem;
        border-radius: 12px;
        margin-bottom: 0.95rem;
    }
    .alert-warning .card-head { color: #92400E !important; font-size: 1.02rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-warning .card-body { color: #78350F !important; font-size: 0.94rem; line-height: 1.55; }

    .alert-info {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 6px solid #2563EB;
        padding: 1.15rem 1.35rem;
        border-radius: 12px;
        margin-bottom: 0.95rem;
    }
    .alert-info .card-head { color: #1E40AF !important; font-size: 1.02rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-info .card-body { color: #1E3A8A !important; font-size: 0.94rem; line-height: 1.55; }

    .quote-box {
        background-color: #FFFFFF;
        padding: 0.7rem 0.95rem;
        border-radius: 8px;
        font-size: 0.85rem;
        font-style: italic;
        margin-top: 0.7rem;
        border: 1px dashed #94A3B8;
        color: #334155 !important;
    }
    .quote-box b { color: #0F172A !important; }

    /* Ana Buton */
    .stButton > button {
        background: linear-gradient(90deg, #0D9488 0%, #0284C7 100%) !important;
        border: none !important;
        padding: 0.85rem 1.5rem !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 16px rgba(13, 148, 136, 0.25) !important;
    }
    .stButton > button p {
        color: #FFFFFF !important;
        font-size: 1.06rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- API ANAHTARI ---
api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))

# --- 1. ÜST BANNER ---
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">🇹🇷 TİTCK & Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Platformu</div>
    <div class="hero-title">⚕️ ProspekTest</div>
    <p class="hero-subtitle">
        Standart yapay zekâ özetlerinin <b>sessizce atladığı hayati kuralları</b> yakalayan, 
        ilacı kullanırken <b>günlük hayatınızda dikkat etmeniz gerekenleri</b> sade ve anlaşılır bir dille gösteren klinik doğrulama aracı.
    </p>
</div>
""", unsafe_allow_html=True)

# --- 2. GÖRÜNÜR TİTCK & TEB AKILCI İLAÇ UYARI REHBERİ ---
st.markdown("""
<div class="titck-banner">
    <div class="titck-banner-title">🏛️ TİTCK ve Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Temel Uyarıları</div>
    <div class="titck-grid">
        <div class="titck-item">
            <span class="titck-item-head">🥤 İlaçları Sadece Su ile İçin (TEB)</span>
            <span class="titck-item-text">Greyfurt suyu, süt, yoğurt, çay ve kahve ilacın etkisini bozabilir veya zehirlenmeye yol açabilir. İlaçları yalnızca bir bardak su ile yutun.</span>
        </div>
        <div class="titck-item">
            <span class="titck-item-head">💊 Hapları Kırmayın ve Ezmeyin (TEB)</span>
            <span class="titck-item-text">Özel kaplamalı veya uzun etkili tabletleri doktor ya da eczacınız önermedikçe bölmeyin, ezmeyin ve çiğnemeden bütün yutun.</span>
        </div>
        <div class="titck-item">
            <span class="titck-item-head">⏱️ Tedaviyi Yarıda Bırakmayın (TİTCK)</span>
            <span class="titck-item-text">Özellikle antibiyotiklerde şikayetleriniz geçse bile doktorun belirttiği kutu ve süre tamamlanmadan ilacı kendi başınıza kesmeyin.</span>
        </div>
        <div class="titck-item">
            <span class="titck-item-head">📢 Beklenmeyen Etkileri Bildirin (TÜFAM)</span>
            <span class="titck-item-text">İlacı kullanırken beklenmeyen bir yan etki hissederseniz vakit kaybetmeden doktorunuza başvurun ve TİTCK TÜFAM'a bildirin.</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

if not api_key:
    st.error("Sistem yapılandırma hatası: GROQ_API_KEY bulunamadı.")
    st.stop()

client = Groq(api_key=api_key)

@st.cache_data(ttl=600)
def aktif_groq_modeli_bul(_client):
    try:
        modeller = [m.id for m in _client.models.list().data]
        oncelik = [
            "llama-3.3-70b-versatile",
            "openai/gpt-oss-120b",
            "qwen/qwen3-32b",
            "llama3-70b-8192",
            "mixtral-8x7b-32768"
        ]
        for aday in oncelik:
            if aday in modeller:
                return aday
        for m in modeller:
            if "whisper" not in m and "guard" not in m and "tts" not in m:
                return m
    except Exception:
        pass
    return "llama-3.3-70b-versatile"

secili_model = aktif_groq_modeli_bul(client)

# --- 3. İLAÇ SEÇİM ALANI ---
with st.container(border=True):
    col_sel1, col_sel2 = st.columns([1, 2], gap="large")

    with col_sel1:
        veri_modu = st.radio(
            "İnceleme Yöntemini Seçin:",
            ["TİTCK Veri Setinden Seç (20 İlaç)", "Kendi Prospektüs Metnini Yapıştır"]
        )

    prospektus_metni = ""
    secilen_ilac = "Özel Metin"

    with col_sel2:
        if veri_modu == "TİTCK Veri Setinden Seç (20 İlaç)":
            if os.path.exists(ILAC_KLASORU):
                dosyalar = sorted([
                    f for f in os.listdir(ILAC_KLASORU)
                    if f.endswith(".txt") and f != "bilgi.txt"
                ])
                if dosyalar:
                    secilen_dosya = st.selectbox(
                        "Resmi TİTCK Kullanma Talimatı Seçin:",
                        dosyalar,
                        format_func=lambda x: f"💊 {x.replace('.txt', '').replace('_', ' ').upper()}"
                    )
                    secilen_ilac = secilen_dosya.replace(".txt", "").replace("_", " ").upper()
                    with open(os.path.join(ILAC_KLASORU, secilen_dosya), "r", encoding="utf-8") as f:
                        prospektus_metni = f.read()
                else:
                    st.warning("Veri seti bulunamadı.")
            else:
                st.warning("'ilaclar' klasörü sunucuda bulunamadı.")
        else:
            prospektus_metni = st.text_area(
                "TİTCK Kullanma Talimatı (KT) metnini buraya yapıştırın:",
                height=140,
                placeholder="İlacın resmi kullanma talimatı metnini buraya yapıştırın..."
            )

    with st.expander("📄 Resmi TİTCK Kaynak Metnini İncele"):
        st.text(prospektus_metni if prospektus_metni else "Metin bekleniyor...")

    analiz_baslat = st.button("🔍 Yapay Zekâ Özetini Oluştur ve Atlanan Kritik Kuralları Yakala", use_container_width=True)

# --- 4. ANALİZ VE DENETİM SÜRECİ ---
if analiz_baslat:
    if not prospektus_metni.strip():
        st.warning("Lütfen önce bir ilaç seçin veya prospektüs metni yapıştırın.")
    else:
        with st.spinner(f"🔍 {secilen_ilac} prospektüsü satır satır taranıyor, günlük yaşam kuralları ve atlanan riskler çıkarılıyor..."):
            sistem_promptu = """
            Sen Türkiye İlaç ve Tıbbi Cihaz Kurumu (TİTCK) ve Türk Eczacıları Birliği (TEB) standartlarına göre çalışan, hastalarla çok sade, net ve tamamen günlük bir Türkçe ile konuşan bir ilaç güvenlik denetçisisin.

            DİL VE KISALIK KURALI (KESİN ZORUNLULUK):
            - Asla ağır tıbbi terimler (örneğin 'miyopati', 'rabdomiyoliz', 'kontrendike', 'enterik kaplı formülasyon', 'hiperkalemi', 'gastrointestinal', 'laktik asidoz') KULLANMA.
            - Hastanın günlük hayatında ne yapması veya ne yapmaması gerektiğini kısa, öz ve net cümlelerle anlat (her açıklama en fazla 2 cümle olsun, gereksiz uzatma).

            GÖREVİN:
            1. Önce sıradan bir yapay zekâ sohbet botunun hastaya vereceği gibi kısa, yüzeysel, 4 maddelik bir "standart_ai_ozet_maddeleri" dizisi oluştur (her madde tek bir kısa cümle olsun).
            2. Ardından ORİJİNAL TİTCK PROSPEKTÜSÜNÜN TAMAMINI tarayarak, standart özette ATLANAN ancak hastanın günlük hayatında mutlaka bilmesi gereken kritik kuralları (yiyecek/içecek yasakları, hapın kırılmaması/çiğnenmemesi, aç/tok durumu, güneş/araç yasağı, ameliyat/röntgen öncesi ara verme, hamilelik/hastalık yasakları, tedaviyi yarıda kesmeme) tek tek çıkar!

            Çıktıyı SADECE aşağıdaki geçerli JSON formatında ver:
            {
              "standart_ai_ozet_maddeleri": [
                "Kısa ve sade 1. madde...",
                "Kısa ve sade 2. madde...",
                "Kısa ve sade 3. madde...",
                "Kısa ve sade 4. madde..."
              ],
              "gunluk_hayat_ozeti": "Bu ilacı kullanırken günlük hayatınızda dikkat etmeniz gereken en önemli kuralı özetleyen 1-2 cümlelik net mesaj.",
              "risk_skoru": 85,
              "genel_yorum": "Standart yapay zekâ özetinin neleri atladığını anlatan sade 2 cümlelik değerlendirme.",
              "bulgular": [
                {
                  "tip": "ATLANAN_RISK",
                  "baslik": "Ünlemli ve net uyarı başlığı (Örn: ! Greyfurt Suyu ile Birlikte İçmeyin!)",
                  "aciklama": "Yapay zekânın özette bu bilgiyi atladığını belirten, hastaya günlük hayatında ne yapması gerektiğini kısa ve sade dille anlatan 1-2 cümlelik açıklama.",
                  "kaynak_cumle": "Orijinal TİTCK metninden birebir alıntılanan dayanak cümle."
                }
              ]
            }

            'tip' alanı sadece şu üç değerden biri olmalıdır:
            - "ATLANAN_RISK": Özette hiç yer almayan yiyecek/içecek yasağı, tehlikeli ilaç etkileşimi veya hamilelik/hastalık kısıtlaması.
            - "CARPITILAN_BILGI": Özette eksik geçilen günlük kullanım kuralı (aç/tok durumu, hapın bölünmemesi/çiğnenmemesi, güneş yasağı, röntgen/ameliyat öncesi ara verme vb.).
            - "TEB_TITCK_UYARI": TİTCK / Türk Eczacıları Birliği standartlarına göre ilacı yarıda kesmeme veya yan etki durumunda yapılması gereken hayati uyarı.
            En az 4, en fazla 5 bulgu üret. En kritik günlük yaşam ve besin/içecek kurallarını en başa koy.
            """

            try:
                yanit = client.chat.completions.create(
                    model=secili_model,
                    messages=[
                        {"role": "system", "content": sistem_promptu},
                        {"role": "user", "content": f"İLAÇ ADI: {secilen_ilac}\n\nORİJİNAL TİTCK KULLANMA TALİMATI:\n\n{prospektus_metni[:24000]}"}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.15
                )
                rapor = json.loads(yanit.choices[0].message.content)

                st.markdown(f"<h3 style='color:#0F172A !important; margin-top:1rem;'>📊 {secilen_ilac} — Denetim ve Günlük Yaşam Güvenlik Raporu</h3>", unsafe_allow_html=True)

                # Altın Kural Şeridi
                if rapor.get("gunluk_hayat_ozeti"):
                    st.markdown(f"""
                    <div class="life-strip">
                        <span