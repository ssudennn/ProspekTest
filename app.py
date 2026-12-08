import os, re, json, time, html, hashlib
import streamlit as st
from groq import Groq

st.set_page_config(page_title="ProspekTest | Akıllı İlaç Prospektüs Denetçisi", page_icon="⚕️", layout="wide", initial_sidebar_state="collapsed")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ILAC_KLASORU = os.path.join(BASE_DIR, "ilaclar")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#F0F4F8!important;color:#0F172A!important;font-family:'Plus Jakarta Sans',sans-serif!important}
div[data-testid="stRadio"] label,div[data-testid="stRadio"] p,div[data-testid="stSelectbox"] label,div[data-testid="stTextArea"] label{color:#0F172A!important;font-weight:600!important}
div[data-baseweb="select"]>div,textarea{background:#FFF!important;color:#0F172A!important;border:1.5px solid #CBD5E1!important;border-radius:12px!important}
div[data-baseweb="select"] span{color:#0F172A!important;font-weight:600!important}

[data-testid="stExpander"]{background:#FFFFFF!important;border:1.5px solid #CBD5E1!important;border-radius:12px!important;overflow:hidden!important}
[data-testid="stExpander"] details,[data-testid="stExpander"] summary,[data-testid="stExpander"] summary:hover,[data-testid="stExpander"] summary:focus,[data-testid="stExpander"] summary:active{background:#F8FAFC!important;color:#0F172A!important}
[data-testid="stExpander"] summary p,[data-testid="stExpander"] summary span{color:#0F172A!important;font-weight:600!important}
[data-testid="stExpander"] summary svg{fill:#0F172A!important;color:#0F172A!important}
[data-testid="stExpander"] > div,[data-testid="stExpander"] details > div{background:#FFFFFF!important;color:#0F172A!important}
.source-text-box{background:#FFFFFF!important;color:#0F172A!important;border:1px solid #E2E8F0;border-radius:10px;padding:1rem 1.15rem;max-height:320px;overflow-y:auto;white-space:pre-wrap;font-size:.91rem;line-height:1.6}

.hero-box{background:linear-gradient(135deg,#0F172A 0%,#1E3A8A 55%,#0F766E 100%);padding:2rem 2.3rem;border-radius:20px;margin-bottom:1.3rem;box-shadow:0 12px 28px -8px rgba(15,23,42,.25)}
.hero-badge{display:inline-block;background:rgba(255,255,255,.16);color:#FFF!important;padding:.3rem .9rem;border-radius:999px;font-size:.82rem;font-weight:600;margin-bottom:.7rem;border:1px solid rgba(255,255,255,.3)}
.hero-title{font-size:2.2rem!important;font-weight:800!important;color:#FFF!important;margin:0 0 .4rem 0!important}
.hero-subtitle{font-size:1rem!important;color:#F1F5F9!important;margin:0!important;line-height:1.55!important}
.hero-subtitle b{color:#5EEAD4!important}
.titck-banner{background:#FFF;border:1px solid #CBD5E1;border-top:4px solid #0D9488;border-radius:16px;padding:1.2rem 1.4rem;margin-bottom:1.4rem}
.titck-banner-title{font-size:1.02rem;font-weight:700;color:#0F172A!important;margin-bottom:.8rem}
.titck-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.8rem}
.titck-item{background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:.85rem}
.titck-item-head{font-size:.9rem;font-weight:700;color:#0F766E!important;margin-bottom:.25rem;display:block}
.titck-item-text{font-size:.82rem;color:#334155!important;line-height:1.42}
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin:1.1rem 0 1.4rem 0}
.kpi-card{background:#FFF;border:1px solid #E2E8F0;border-radius:14px;padding:1.1rem 1.3rem}
.kpi-label{font-size:.82rem;font-weight:600;color:#64748B!important;text-transform:uppercase;margin-bottom:.3rem;display:block}
.kpi-value{font-size:1.8rem;font-weight:800;color:#0F172A!important;display:block}
.kpi-badge-red,.kpi-badge-amber,.kpi-badge-teal{display:inline-block;margin-top:.4rem;font-size:.78rem;font-weight:700;padding:.2rem .6rem;border-radius:999px}
.kpi-badge-red{background:#FEE2E2;color:#991B1B!important}
.kpi-badge-amber{background:#FEF3C7;color:#92400E!important}
.kpi-badge-teal{background:#CCFBF1;color:#115E59!important}
.life-strip{background:linear-gradient(90deg,#ECFDF5 0%,#F0FDFA 100%);border:1px solid #99F6E4;border-left:6px solid #0D9488;padding:1.1rem 1.3rem;border-radius:14px;margin-bottom:1rem}
.life-strip-title{font-weight:700;font-size:.98rem;color:#0F766E!important;display:block;margin-bottom:.25rem}
.life-strip-body{font-size:.95rem;color:#134E4A!important;line-height:1.5}
.summary-box{background:#FFF;border:1px solid #E2E8F0;border-top:5px solid #64748B;border-radius:16px;padding:1.4rem}
.summary-item{background:#F8FAFC;border-left:3px solid #94A3B8;padding:.85rem 1rem;border-radius:8px;margin-bottom:.7rem;font-size:.92rem;color:#1E293B!important;line-height:1.5}
.auditor-note{background:#F1F5F9;padding:.9rem 1rem;border-radius:10px;margin-top:.9rem;font-size:.88rem;color:#334155!important}
.audit-wrapper{background:#FFF;border:1px solid #E2E8F0;border-top:5px solid #DC2626;border-radius:16px;padding:1.4rem}
.alert-danger{background:#FEF2F2;border:1px solid #FECACA;border-left:6px solid #DC2626;padding:1.1rem 1.3rem;border-radius:12px;margin-bottom:.9rem}
.alert-danger .card-head{color:#991B1B!important;font-size:1rem;font-weight:700;display:block;margin-bottom:.3rem}
.alert-danger .card-body{color:#7F1D1D!important;font-size:.92rem;line-height:1.5}
.alert-warning{background:#FFFBEB;border:1px solid #FDE68A;border-left:6px solid #D97706;padding:1.1rem 1.3rem;border-radius:12px;margin-bottom:.9rem}
.alert-warning .card-head{color:#92400E!important;font-size:1rem;font-weight:700;display:block;margin-bottom:.3rem}
.alert-warning .card-body{color:#78350F!important;font-size:.92rem;line-height:1.5}
.alert-info{background:#EFF6FF;border:1px solid #BFDBFE;border-left:6px solid #2563EB;padding:1.1rem 1.3rem;border-radius:12px;margin-bottom:.9rem}
.alert-info .card-head{color:#1E40AF!important;font-size:1rem;font-weight:700;display:block;margin-bottom:.3rem}
.alert-info .card-body{color:#1E3A8A!important;font-size:.92rem;line-height:1.5}
.quote-box{background:#FFF;padding:.65rem .9rem;border-radius:8px;font-size:.84rem;font-style:italic;margin-top:.65rem;border:1px dashed #94A3B8;color:#334155!important}
.stButton>button{background:linear-gradient(90deg,#0D9488 0%,#0284C7 100%)!important;border:none!important;padding:.8rem 1.4rem!important;border-radius:12px!important}
.stButton>button p{color:#FFF!important;font-size:1.04rem!important;font-weight:700!important}
</style>""", unsafe_allow_html=True)

api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))

st.markdown('<div class="hero-box"><div class="hero-badge">🇹🇷 TİTCK & Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Platformu</div><div class="hero-title">⚕️ ProspekTest</div><p class="hero-subtitle">Standart yapay zekâ özetlerinin <b>sessizce atladığı hayati kuralları</b> yakalayan, ilacı kullanırken <b>günlük hayatınızda dikkat etmeniz gerekenleri</b> sade bir dille gösteren klinik doğrulama aracı.</p></div>', unsafe_allow_html=True)

st.markdown('<div class="titck-banner"><div class="titck-banner-title">🏛️ TİTCK ve Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Temel Uyarıları</div><div class="titck-grid"><div class="titck-item"><span class="titck-item-head">🥤 İlaçları Sadece Su ile İçin (TEB)</span><span class="titck-item-text">Greyfurt suyu, süt, yoğurt, çay ve kahve ilacın etkisini bozabilir. İlaçları yalnızca bir bardak su ile yutun.</span></div><div class="titck-item"><span class="titck-item-head">💊 Hapları Kırmayın ve Ezmeyin (TEB)</span><span class="titck-item-text">Özel kaplamalı veya uzun etkili tabletleri doktor önermedikçe bölmeyin, ezmeyin ve çiğnemeden yutun.</span></div><div class="titck-item"><span class="titck-item-head">⏱️ Tedaviyi Yarıda Bırakmayın (TİTCK)</span><span class="titck-item-text">Özellikle antibiyotiklerde şikayetleriniz geçse bile kutu ve süre tamamlanmadan ilacı kesmeyin.</span></div><div class="titck-item"><span class="titck-item-head">📢 Beklenmeyen Etkileri Bildirin (TÜFAM)</span><span class="titck-item-text">Beklenmeyen bir yan etki hissederseniz vakit kaybetmeden doktorunuza başvurun ve TÜFAM\'a bildirin.</span></div></div></div>', unsafe_allow_html=True)

if not api_key:
    st.error("GROQ_API_KEY bulunamadı.")
    st.stop()

KESIN_ORANLAR = {
    "ALDACTONE": (2, 4),
    "APRANAX FORT": (3, 5),
    "ARVELES": (6, 8),
    "AUGMENTIN": (3, 5),
    "BELOC ZOK": (4, 6),
    "CIPRO": (6, 8),
    "CORASPIN": (3, 5),
    "DIDERAL": (6, 8),
    "FERRO SANOL DUODENAL": (4, 6),
    "GLIFOR": (2,
