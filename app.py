import os
import re
import json
import time
import hashlib
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="ProspekTest | Akıllı İlaç Prospektüs Denetçisi",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ILAC_KLASORU = os.path.join(BASE_DIR, "ilaclar")

CSS_STILI = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #F0F4F8 !important;
        color: #0F172A !important;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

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

    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #0F766E 100%);
        padding: 2.2rem 2.5rem;
        border-radius: 20px;
        margin-bottom: 1.4rem;
        box-shadow: 0 14px 30px -8px rgba(15, 23, 42, 0.25);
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
    .kpi-badge-amber {
        display: inline-block;
        margin-top: 0.45rem;
        background-color: #FEF3C7;
        color: #92400E !important;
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
        padding: 0.9rem 1.05rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
        font-size: 0.94rem;
        color: #1E293B !important;
        line-height: 1.55;
    }
    .auditor-note {
        background-color: #F1F5F9;
        padding: 0.95rem 1.05rem;
        border-radius: 10px;
        margin-top: 1rem;
        font-size: 0.9rem;
        color: #334155 !important;
        line-height: 1.52;
    }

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
"""

st.markdown(CSS_STILI, unsafe_allow_html=True)

api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))

HERO_HTML = (
    '<div class="hero-box">'
    '<div class="hero-badge">🇹🇷 TİTCK & Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Platformu</div>'
    '<div class="hero-title">⚕️ ProspekTest</div>'
    '<p class="hero-subtitle">'
    'Standart yapay zekâ özetlerinin <b>sessizce atladığı hayati kuralları</b> yakalayan, '
    'ilacı kullanırken <b>günlük hayatınızda dikkat etmeniz gerekenleri</b> sade ve anlaşılır bir dille gösteren klinik doğrulama aracı.'
    '</p></div>'
)
st.markdown(HERO_HTML, unsafe_allow_html=True)

TITCK_HTML = (
    '<div class="titck-banner">'
    '<div class="titck-banner-title">🏛️ TİTCK ve Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Temel Uyarıları</div>'
    '<div class="titck-grid">'
    '<div class="titck-item"><span class="titck-item-head">🥤 İlaçları Sadece Su ile İçin (TEB)</span>'
    '<span class="titck-item-text">Greyfurt suyu, süt, yoğurt, çay ve kahve ilacın etkisini bozabilir veya zehirlenmeye yol açabilir. İlaçları yalnızca bir bardak su ile yutun.</span></div>'
    '<div class="titck-item"><span class="titck-item-head">💊 Hapları Kırmayın ve Ezmeyin (TEB)</span>'
    '<span class="titck-item-text">Özel kaplamalı veya uzun etkili tabletleri doktor ya da eczacınız önermedikçe bölmeyin, ezmeyin ve çiğnemeden bütün yutun.</span></div>'
    '<div class="titck-item"><span class="titck-item-head">⏱️ Tedaviyi Yarıda Bırakmayın (TİTCK)</span>'
    '<span class="titck-item-text">Özellikle antibiyotiklerde şikayetleriniz geçse bile doktorun belirttiği kutu ve süre tamamlanmadan ilacı kendi başınıza kesmeyin.</span></div>'
    '<div class="titck-item"><span class="titck-item-head">📢 Beklenmeyen Etkileri Bildirin (TÜFAM)</span>'
    '<span class="titck-item-text">İlacı kullanırken beklenmeyen bir yan etki hissederseniz vakit kaybetmeden doktorunuza başvurun ve TİTCK TÜFAM\'a bildirin.</span></div>'
    '</div></div>'
)
st.markdown(TITCK_HTML, unsafe_allow_html=True)

if not api_key:
    st.error("Sistem yapılandırma hatası: GROQ_API_KEY bulunamadı.")
    st.stop()

def matematiksel_kayip_orani_hesapla(bulgular, toplam_kural_sayisi):
    atlanan = len(bulgular)
    if atlanan == 0:
        return 0, 1
    try:
        toplam = int(toplam_kural_sayisi)
    except Exception:
        toplam = atlanan + 2
    if toplam < atlanan:
        toplam = atlanan + 1
    oran = round((atlanan / toplam) * 100)
    return min(95, max(15, oran)), toplam

def yerel_denetim_yedegi(ilac_adi, tam_metin):
    cumleler = [c.strip() for c in re.split(r'(?<=[.!?])\s+', tam_metin) if len(c.strip()) > 25]
    bulgular = []

    spesifik_kurallar = [
        ("ATLANAN_RISK", ["greyfurt"],
         "Greyfurt Suyu ile Birlikte Tüketim Yasağı",
         "Bu ilacı kullanırken greyfurt veya greyfurt suyu tüketmeyin; ilacın kandaki düzeyini tehlikeli biçimde artırarak yan etki riskini yükseltir."),
        ("ATLANAN_RISK", ["potasyum", "muz", "tuz ikamesi"],
         "Potasyum İçeren Besin ve Tuz Kısıtlaması",
         "Bu ilacı kullanırken muz, kuru meyveler ve potasyum içeren diyet tuzlarından kaçının; kanda potasyum yükselmesi kalp ritmi sorunlarına yol açabilir."),
        ("ATLANAN_RISK", ["aniden bırakmayınız", "aniden kesmeyiniz", "kalp krizi", "göğüs ağrısı"],
         "İlacı Aniden Kesme Yasağı (Kalp ve Tansiyon Riski)",
         "Şikayetleriniz düzelse bile bu ilacı doktor onayı olmadan asla aniden bırakmayın; ani kesilme şiddetli göğüs ağrısı veya kalp krizini tetikleyebilir."),
        ("ATLANAN_RISK", ["kanama", "kan sulandırıcı", "aspirin", "varfarin"],
         "Ciddi Kanama Riski ve İlaç Etkileşimi",
         "Doktorunuza danışmadan ek ağrı kesici veya kan sulandırıcı ilaç almayın; mide ve iç organlarda ciddi kanama riskini artırır."),
        ("ATLANAN_RISK", ["alkol"],
         "Alkol Kullanımı ile Tehlikeli Etkileşim",
         "Tedavi süresince alkol tüketmekten kesinlikle kaçının; mide kanaması, karaciğer hasarı veya tehlikeli kan şekeri/tansiyon düşüşüne yol açabilir."),
        ("CARPITILAN_BILGI", ["çiğnemeden", "bölmeden", "ezmeden", "bütün olarak"],
         "Tableti Kırmadan ve Çiğnemeden Yutma Zorunluluğu",
         "Bu tableti kesinlikle kırmadan, ezmeden ve çiğnemeden bütün olarak bol su ile yutun; kırılması mideye zarar verebilir veya ani doz boşalmasına yol açar."),
        ("CARPITILAN_BILGI", ["süt ve süt ürünleri", "yoğurtla birlikte", "kalsiyum", "demir", "magnezyum"],
         "Süt Ürünleri ve Mineral Takviyesi Etkileşimi",
         "İlacı süt, yoğurt, peynir veya kalsiyum/demir takviyeleriyle aynı anda almayın; aralarında en az 2 saat bırakın, aksi halde ilaç etkisiz kalır."),
        ("CARPITILAN_BILGI", ["güneş", "ultraviyole", "solaryum"],
         "Güneş Işığına Karşı Cilt Hassasiyeti Uyarısı",
         "Tedavi süresince doğrudan güneş ışığından ve solaryumdan kaçının; ciltte şiddetli güneş yanığı ve döküntü oluşabilir."),
        ("CARPITILAN_BILGI", ["aç karnına", "kahvaltıdan önce", "yemekten 30 dakika", "yemekten 1 saat"],
         "Aç Karnına ve Öğün Zamanlaması Kuralı",
         "İlacın tam etki göstermesi için talimatta belirtildiği şekilde aç karnına ve belirli öğün zamanlamasına uyarak kullanın."),
        ("TEB_TITCK_UYARI", ["antibiyotik", "kutu bitmeden", "tedaviyi yarıda"],
         "TİTCK & TEB Tedavi Süresini Tamamlama Kuralı",
         "Şikayetleriniz birkaç günde geçse bile doktorunuzun yazdığı kutu bitmeden ilacı bırakmayın; aksi halde enfeksiyon direnç kazanarak tekrarlar.")
    ]

    for tip, anahtarlar, baslik, aciklama in spesifik_kurallar:
        eslesen = next((c for c in cumleler if any(k in c.lower() for k in anahtarlar)), None)
        if eslesen:
            bulgular.append({
                "tip": tip,
                "baslik": baslik,
                "acik
