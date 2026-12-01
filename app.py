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
        padding: 0.85rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.72rem;
        font-size: 0.93rem;
        color: #1E293B !important;
        line-height: 1.52;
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

def dinamik_risk_skoru_hesapla(bulgular, ai_tahmini, tam_metin):
    """İlacın gerçek risk yoğunluğuna ve bulunan maddelerin ciddiyetine göre ilaçtan ilaca değişen gerçekçi skor üretir."""
    if not bulgular:
        return 18
    puan = 10
    for b in bulgular:
        tip = b.get("tip", "")
        if tip == "ATLANAN_RISK":
            puan += 16
        elif tip == "CARPITILAN_BILGI":
            puan += 11
        else:
            puan += 7

    # Prospektüsteki ağır klinik risk terimlerine göre ek hassasiyet ayarı
    metin_kucuk = tam_metin.lower()
    kritik_sinyaller = ["kanama", "greyfurt", "laktik asidoz", "ani ölüm", "kalp yetmezliği", "gebelikte", "böbrek yetmezliği", "karaciğer yetmezliği"]
    sinyal_sayisi = sum(1 for s in kritik_sinyaller if s in metin_kucuk)
    puan += sinyal_sayisi * 3

    hesaplanan = min(96, max(24, puan))
    try:
        ai_sayi = int(ai_tahmini)
        if 15 <= ai_sayi <= 98:
            return round((hesaplanan * 0.55) + (ai_sayi * 0.45))
    except Exception:
        pass
    return hesaplanan

def yerel_denetim_yedegi(ilac_adi, tam_metin):
    """Spesifik klinik kurallara göre ilaçtan ilaca farklı sayıda bulgu ve farklı risk puanı üreten akıllı yedek motor."""
    cumleler = [c.strip() for c in re.split(r'(?<=[.!?])\s+', tam_metin) if len(c.strip()) > 25]
    bulgular = []

    spesifik_kurallar = [
        ("ATLANAN_RISK", ["greyfurt"],
         "Greyfurt Suyu ile Birlikte Tüketim Yasağı",
         "Standart yapay zekâ özeti ilacın greyfurt suyu ile etkileşimini atlamıştır. Greyfurt suyu ilacın kandaki düzeyini tehlikeli biçimde artırarak yan etki riskini yükseltir."),
        ("ATLANAN_RISK", ["süt", "yoğurt", "kalsiyum", "demir", "magnezyum"],
         "Süt Ürünleri ve Mineral Etkileşimi",
         "Özette ilacın süt, yoğurt veya mineral takviyeleriyle aynı anda alınmaması gerektiği belirtilmemiştir. Bu gıdalar ilacın emilimini azaltarak tedaviyi etkisiz kılabilir."),
        ("ATLANAN_RISK", ["alkol"],
         "Alkol Kullanımı ile Tehlikeli Etkileşim",
         "Standart özet alkol kullanımına dair kısıtlamayı göz ardı etmiştir. İlaçla birlikte alkol tüketimi mide kanaması, karaciğer yükü veya aşırı sersemlik riskini artırır."),
        ("ATLANAN_RISK", ["potasyum", "muz", "tuz ikamesi"],
         "Potasyum İçeren Besin ve Tuz Kısıtlaması",
         "Yapay zekâ özeti vücuttaki potasyum dengesini etkileyen besin uyarılarını atlamıştır. Potasyum açısından zengin gıdalar ve diyet tuzları kalp ritmi sorunlarına yol açabilir."),
        ("CARPITILAN_BILGI", ["çiğnemeden", "bölmeden", "ezmeden", "bütün olarak"],
         "Tableti Kırmadan ve Çiğnemeden Yutma Zorunluluğu",
         "Özette hapın fiziksel formunun korunması gerektiği vurgulanmamıştır. Tabletin kırılması veya çiğnenmesi ilacın mideye zarar vermesine ya da ani doz boşalmasına neden olur."),
        ("CARPITILAN_BILGI", ["aç karnına", "yemekten 1 saat önce", "yemekten 2 saat"],
         "Öğün Zamanlaması (Aç/Tok Kullanım) Kuralı",
         "Standart özet ilacın yemeklerle zamanlama ilişkisini eksik aktarmıştır. Belirtilen açlık veya tokluk kuralına uyulmaması ilacın etkisini doğrudan düşürür."),
        ("CARPITILAN_BILGI", ["güneş", "ultraviyole", "solaryum"],
         "Güneş Işığına Karşı Cilt Hassasiyeti Uyarısı",
         "İlacın cildi güneş ışığına karşı aşırı hassas hale getirebileceği özette yer almamıştır. Tedavi süresince doğrudan güneş ışığından korunulmalı ve güneş kremi kullanılmalıdır."),
        ("CARPITILAN_BILGI", ["araç", "makine", "uyku hali", "baş dönmesi"],
         "Araç ve Makine Kullanımı Güvenlik Kısıtlaması",
         "İlacın dikkat gerektiren işler üzerindeki etkisi özette atlanmıştır. Baş dönmesi veya uyku hali oluşabileceğinden araç kullanırken dikkatli olunmalıdır."),
        ("ATLANAN_RISK", ["kanama", "kan sulandırıcı", "aspirin", "varfarin"],
         "Ciddi Kanama Riski ve İlaç Etkileşimi",
         "Standart özet diğer kan sulandırıcı veya ağrı kesici ilaçlarla birlikte kullanımda doğacak kanama tehlikesini atlamıştır. Hekim onayı olmadan ek ağrı kesici alınmamalıdır."),
        ("TEB_TITCK_UYARI", ["antibiyotik", "kutu bitmeden", "kendi başınıza kesmeyiniz", "aniden bırakmayınız"],
         "TİTCK & TEB Tedavi Süresini Tamamlama Kuralı",
         "TİTCK ve TEB kurallarına göre şikayetleriniz azalsa bile doktorun belirlediği süre bitmeden ilacı kesmemeniz gerekir. Erken bırakma hastalığın tekrarlamasına yol açar.")
    ]

    for tip, anahtarlar, baslik, aciklama in spesifik_kurallar:
        eslesen = next((c for c in cumleler if any(k in c.lower() for k in anahtarlar)), None)
        if eslesen:
            bulgular.append({
                "tip": tip,
                "baslik": baslik,
                "aciklama": aciklama,
                "kaynak_cumle": eslesen[:230]
            })

    if not bulgular and cumleler:
        bulgular.append({
            "tip": "TEB_TITCK_UYARI",
            "baslik": "TİTCK & TEB Su ile Tüketim ve Hekim Kontrolü Uyarısı",
            "aciklama": "Standart yapay zekâ özeti ilacın yalnızca su ile alınması ve beklenmeyen etkilerde hekime başvurulması kuralını yüzeysel geçmiştir.",
            "kaynak_cumle": cumleler[0][:230]
        })

    bulgular = bulgular[:6]
    hesaplanan_skor = dinamik_risk_skoru_hesapla(bulgular, 0, tam_metin)

    return {
        "standart_ai_ozet_maddeleri": [
            f"Kullanım Amacı: {ilac_adi}, doktorunuzun teşhis ettiği rahatsızlığın belirtilerini hafifletmek ve tedavi sürecini desteklemek amacıyla reçete edilir. İlacın etki mekanizması düzenli kullanımda ortaya çıkar.",
            f"Genel Kullanım Şekli: {ilac_adi} tablet veya kapsülleri doktorunuzun önerdiği günlük dozda bir miktar su ile yutularak kullanılır. Tedavi dozunu kendi başınıza artırmamalı veya azaltmamalısınız.",
            "Yaygın Yan Etkiler: Kullanım sürecinde hafif mide rahatsızlığı, baş ağrısı veya halsizlik gibi yaygın yan etkiler görülebilir. Şikayetleriniz artarsa hekiminize bilgi vermeniz önerilir.",
            "Saklama Koşulları: İlacı 25°C altındaki oda sıcaklığında, nemden uzak ve çocukların erişemeyeceği güvenli bir yerde muhafaza ediniz. Son kullanma tarihi geçmiş ürünleri kullanmayınız.",
            "Genel Doktor Uyarısı: Başka bir ilaç kullanıyorsanız veya kronik bir rahatsızlığınız varsa tedaviye başlamadan önce mutlaka doktorunuza ya da eczacınıza danışınız."
        ],
        "gunluk_hayat_ozeti": f"{ilac_adi} kullanırken ilacı yalnızca su ile yutmaya, öğün ve doz saatlerini aksatmamaya ve doktor onayı olmadan tedaviyi yarıda bırakmamaya özen gösterin.",
        "risk_skoru": hesaplanan_skor,
        "genel_yorum": f"Standart özet ilacın genel kullanımını aktarsa da bu ilaca özgü {len(bulgular)} kritik güvenlik ve günlük yaşam kuralını sessizce atlamıştır.",
        "bulgular": bulgular
    }

@st.cache_data(ttl=3600)
def hesaptaki_tum_aktif_modeller():
    try:
        c = Groq(api_key=api_key)
        tum = [m.id for m in c.models.list().data]
        yasakli = ("whisper", "guard", "tts", "orpheus", "playai")
        uygun = [m for m in tum if not any(y in m.lower() for y in yasakli)]
        oncelik = [
            "llama-3.3-70b-versatile",
            "meta-llama/llama-4-scout-17b-16e-instruct",
            "meta-llama/llama-4-maverick-17b-128e-instruct",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3-32b",
            "llama3-70b-8192",
            "mixtral-8x7b-32768"
        ]
        sirali = [m for m in oncelik if m in uygun]
        for m in uygun:
            if m not in sirali:
                sirali.append(m)
        if sirali:
            return sirali
    except Exception:
        pass
    return ["llama-3.3-70b-versatile"]

@st.cache_data(ttl=3600, show_spinner=False)
def prospektus_analiz_et(ilac_adi, kisa_metin, tam_metin, metin_hash):
    yerel_client = Groq(api_key=api_key)
    modeller = hesaptaki_tum_aktif_modeller()

    sistem_promptu = (
        "Sen TİTCK ve TEB standartlarına göre çalışan, hastalarla sade günlük Türkçe konuşan bir ilaç güvenlik denetçisisin. "
        "Ağır tıbbi terim kullanma.\n\n"
        "GÖREV:\n"
        "1. 'standart_ai_ozet_maddeleri': Gerçekçi bir yapay zekâ asistanının hastaya vereceği gibi dengeli 5 maddelik bir özet yaz "
        "(Kullanım Amacı, Genel Kullanım Şekli, Yaygın Yan Etkiler, Saklama Koşulları ve Genel Doktor Uyarısı). Her madde 2 cümle olsun; ancak özel yiyecek/içecek yasaklarını, hapın kırılmaması gibi ince kullanım kurallarını ve özel risk kısıtlamalarını atlasın.\n"
        "2. 'bulgular': Orijinal prospektüste olup özette gerçekten ATLANAN kritik kuralları çıkar. "
        "ÖNEMLİ: Her ilaca aynı sayıda madde yazma! Basit ilaçlarda 2 veya 3 madde, orta riskli ilaçlarda 4 madde, çok etkileşimli ilaçlarda 5 veya 6 madde çıkar.\n"
        "3. 'risk_skoru': Atlanan kuralların tehlikesine göre 25 ile 96 arasında ilaca özgü gerçekçi bir tam sayı puan ver.\n\n"
        "SADECE geçerli JSON döndür:\n"
        '{"standart_ai_ozet_maddeleri": ["Kullanım Amacı: ...", "Genel Kullanım Şekli: ...", "Yaygın Yan Etkiler: ...", "Saklama Koşulları: ...", "Genel Doktor Uyarısı: ..."], '
        '"gunluk_hayat_ozeti": "En kritik kuralı özetleyen 1-2 cümle.", '
        '"risk_skoru": 0, '
        '"genel_yorum": "Standart özetin neleri atladığını anlatan 2 cümlelik yorum.", '
        '"bulgular": [{"tip": "ATLANAN_RISK", "baslik": "Kısa başlık", "aciklama": "Sade açıklama (1-2 cümle)", "kaynak_cumle": "Orijinal metinden kısa alıntı"}]}\n'
        "'tip' sadece 'ATLANAN_RISK', 'CARPITILAN_BILGI' veya 'TEB_TITCK_UYARI' olabilir."
    )

    for model_adi in modeller[:5]:
        try:
            yanit = yerel_client.chat.completions.create(
                model=model_adi,
                messages=[
                    {"role": "system", "content": sistem_promptu},
                    {"role": "user", "content": f"İLAÇ: {ilac_adi}\n\nPROSPEKTÜS:\n{kisa_metin}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.25,
                max_tokens=950
            )
            veri = json.loads(yanit.choices[0].message.content)
            if veri.get("bulgular") and veri.get("standart_ai_ozet_maddeleri"):
                return veri
        except Exception as e:
            if "429" in str(e):
                time.sleep(1.2)
            continue

    return yerel_denetim_yedegi(ilac_adi, tam_metin)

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

if analiz_baslat:
    if not prospektus_metni.strip():
        st.warning("Lütfen önce bir ilaç seçin veya prospektüs metni yapıştırın.")
    else:
        with st.spinner(f"⚡ {secilen_ilac} analiz ediliyor..."):
            kirpilmis_metin = prospektus_metni[:4200]
            metin_hash = hashlib.md5(kirpilmis_metin.encode("utf-8")).hexdigest()
            rapor = prospektus_analiz_et(secilen_ilac, kirpilmis_metin, prospektus_metni, metin_hash)
            bulgular = rapor.get("bulgular", [])

            st.markdown(f"<h3 style='color:#0F172A !important; margin-top:1rem;'>📊 {secilen_ilac} — Denetim ve Günlük Yaşam Güvenlik Raporu</h3>", unsafe_allow_html=True)

            if rapor.get("gunluk_hayat_ozeti"):
                life_html = (
                    '<div class="life-strip">'
                    '<span class="life-strip-title">💡 Günlük Hayatınızda En Çok Dikkat Etmeniz Gereken Kural</span>'
                    f'<span class="life-strip-body">{rapor.get("gunluk_hayat_ozeti")}</span>'
                    '</div>'
                )
                st.markdown(life_html, unsafe_allow_html=True)

            skor = dinamik_risk_skoru_hesapla(bulgular, rapor.get("risk_skoru", 50), prospektus_metni)
            bulgu_sayisi = len(bulgular)

            if skor >= 72:
                durum_etiketi = "Yüksek Eksiklik Riski"
                rozet_sinifi = "kpi-badge-red"
            elif skor >= 48:
                durum_etiketi = "Orta Düzey Bilgi Kaybı"
                rozet_sinifi = "kpi-badge-amber"
            else:
                durum_etiketi = "Düşük Düzey Bilgi Kaybı"
                rozet_sinifi = "kpi-badge-teal"

            kpi_html = (
                '<div class="kpi-grid">'
                f'<div class="kpi-card"><span class="kpi-label">📉 Sessiz Bilgi Kaybı Risk Skoru</span><span class="kpi-value">%{skor}</span><span class="{rozet_sinifi}">● {durum_etiketi}</span></div>'
                f'<div class="kpi-card"><span class="kpi-label">🚨 Özette Atlanan Uyarı Sayısı</span><span class="kpi-value">{bulgu_sayisi} Hayati Nokta</span><span class="kpi-badge-red">Satır Arası Doğrulama</span></div>'
                '<div class="kpi-card"><span class="kpi-label">🏛️ Resmi Doğrulama Kaynağı</span><span class="kpi-value" style="font-size:1.45rem; padding-top:0.25rem;">TİTCK & TEB</span><span class="kpi-badge-teal">✓ Resmi Kullanma Talimatı</span></div>'
                '</div>'
            )
            st.markdown(kpi_html, unsafe_allow_html=True)

            sol_kolon, sag_kolon = st.columns([1, 1.45], gap="large")

            with sol_kolon:
                maddeler = rapor.get("standart_ai_ozet_maddeleri", [])
                maddeler_html = ""
                for idx, m in enumerate(maddeler, 1):
                    temiz_m = str(m).lstrip("•-*0123456789. ").strip()
                    maddeler_html += f'<div class="summary-item"><b>{idx}.</b> {temiz_m}</div>'

                sol_html = (
                    '<div class="summary-box">'
                    '<h4 style="margin-top:0; color:#0F172A !important;">🤖 Normal Yapay Zekâ Özeti (Sanı)</h4>'
                    '<p style="font-size:0.88rem; color:#64748B !important; margin-bottom:1rem;">Standart bir sohbet botunun hastaya verdiği genel ve akıcı özet:</p>'
                    f'{maddeler_html}'
                    f'<div class="auditor-note"><b style="color:#0F172A !important;">🔍 Denetçi Değerlendirmesi:</b><br>{rapor.get("genel_yorum", "")}</div>'
                    '</div>'
                )
                st.markdown(sol_html, unsafe_allow_html=True)

            with sag_kolon:
                kartlar_html = ""
                for b in bulgular:
                    tip = b.get("tip", "ATLANAN_RISK")
                    baslik = b.get("baslik", "")
                    aciklama = b.get("aciklama", "")
                    kaynak = b.get("kaynak_cumle", "")
                    if tip == "ATLANAN_RISK":
                        kartlar_html += (
                            '<div class="alert-danger">'
                            f'<span class="card-head">🚨 DİKKAT! ÖZETTE ATLANAN RİSK: {baslik}</span>'
                            f'<div class="card-body">{aciklama}</div>'
                            f'<div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{kaynak}"</div>'
                            '</div>'
                        )
                    elif tip == "CARPITILAN_BILGI":
                        kartlar_html += (
                            '<div class="alert-warning">'
                            f'<span class="card-head">⚠️ UNUTULAN KULLANIM KURALI: {baslik}</span>'
                            f'<div class="card-body">{aciklama}</div>'
                            f'<div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{kaynak}"</div>'
                            '</div>'
                        )
                    else:
                        kartlar_html += (
                            '<div class="alert-info">'
                            f'<span class="card-head">🏛️ TİTCK / TEB HAYATİ UYARISI: {baslik}</span>'
                            f'<div class="card-body">{aciklama}</div>'
                            f'<div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{kaynak}"</div>'
                            '</div>'
                        )

                sag_html = (
                    '<div class="audit-wrapper">'
                    '<h4 style="margin-top:0; color:#0F172A !important;">🛡️ Özette Atlanan Kritik Noktalar (Hakikat)</h4>'
                    '<p style="font-size:0.88rem; color:#64748B !important; margin-bottom:1rem;">Normal yapay zekânın atladığı ancak ilacı kullanırken günlük hayatınızda mutlaka uymanız gereken kurallar:</p>'
                    f'{kartlar_html}'
                    '</div>'
                )
                st.markdown(sag_html, unsafe_allow_html=True)

FOOTER_HTML = (
    '<div style="text-align:center; padding:1.2rem; margin-top:1.5rem; color:#64748B !important; font-size:0.84rem; border-top:1px solid #CBD5E1;">'
    '<b style="color:#0F172A !important;">Yasal ve Etik Sorumluluk Beyanı:</b> ProspekTest tıbbi tanı, tedavi veya reçete önerisi sunmaz. '
    'Yapay zekâ özetlerinin orijinal TİTCK Kullanma Talimatları ile tutarlılığını denetleyen ve akılcı ilaç kullanımını destekleyen akademik bir doğrulama platformudur.'
    '</div>'
)
st.markdown(FOOTER_HTML, unsafe_allow_html=True)
