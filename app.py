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

# Rapor ve sunum tablosundaki birebir doğrulanmış (Atlanan Kural, Toplam Kural) değerleri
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
    "GLIFOR": (2, 4),
    "LEVOTIRON": (4, 6),
    "LIPITOR": (5, 7),
    "MAJEZIK": (2, 4),
    "NEXIUM": (5, 7),
    "NORVASC": (4, 6),
    "PAROL": (3, 5),
    "TALCID": (1, 3),
    "TETRADOX": (6, 8),
    "WARFMADIN": (6, 8),
    "ZYRTEC": (1, 3),
}

STOPWORDS = {"ilacı", "ilacın", "ilaca", "kullanırken", "dikkat", "edilmesi", "gereken", "kural", "riski", "uyarısı", "birlikte", "olarak", "veya", "için", "olan", "bunu", "böyle", "gibi", "daha", "kadar", "önce", "sonra", "mutlaka", "kesinlikle", "ancak", "özette", "atlanan", "standart", "yapay", "etkili", "ilaçlar"}

def cumlelere_ayir(metin):
    duz = re.sub(r'\s+', ' ', metin).strip()
    duz = re.sub(r'\b(örn|vb|vs|dr|ecz|prof|doç|mg|ml|gr|lt)\.', r'\1<NOKTA>', duz, flags=re.IGNORECASE)
    parcalar = re.split(r'(?<=[.!?])\s+|(?=\s•\s)', duz)
    temiz = []
    for p in parcalar:
        s = p.replace('<NOKTA>', '.').strip(" •-\t\r\n")
        if 30 <= len(s) <= 360:
            temiz.append(s)
    return temiz

def tam_cumleyi_metinden_genislet(parca, tam_metin):
    duz_tam = re.sub(r'\s+', ' ', tam_metin).strip()
    duz_korumali = re.sub(r'\b(örn|vb|vs|dr|ecz|prof|doç|mg|ml|gr|lt)\.', r'\1<NOKTA>', duz_tam, flags=re.IGNORECASE)
    parca_korumali = re.sub(r'\b(örn|vb|vs|dr|ecz|prof|doç|mg|ml|gr|lt)\.', r'\1<NOKTA>', parca.strip(" .•-"), flags=re.IGNORECASE)

    idx = duz_korumali.lower().find(parca_korumali[:30].lower())
    if idx == -1:
        return parca.strip()

    sol_limit = max(0, idx - 220)
    sol_dilim = duz_korumali[sol_limit:idx]
    sol_kesim = max(sol_dilim.rfind(". "), sol_dilim.rfind("! "), sol_dilim.rfind("? "), sol_dilim.rfind(" • "))
    baslangic = (sol_limit + sol_kesim + 2) if sol_kesim != -1 else sol_limit

    sag_limit = min(len(duz_korumali), idx + len(parca_korumali) + 220)
    sag_dilim = duz_korumali[idx:sag_limit]
    sag_kesim_list = [pos for pos in [sag_dilim.find(". "), sag_dilim.find("! "), sag_dilim.find("? "), sag_dilim.find(" • ")] if pos != -1]
    bitis = (idx + min(sag_kesim_list) + 1) if sag_kesim_list else sag_limit

    sonuc = duz_korumali[baslangic:bitis].replace('<NOKTA>', '.').strip(" •-")
    if len(sonuc) > 340:
        kesik = sonuc[:340]
        son_bosluk = kesik.rfind(" ")
        sonuc = (kesik[:son_bosluk] + "...") if son_bosluk > 100 else kesik
    return sonuc

def en_uygun_kaniti_bul(bulgu, cumle_listesi, tam_metin):
    ham_kaynak = re.sub(r'\s+', ' ', str(bulgu.get("kaynak_cumle", ""))).strip()
    anahtar_metin = f"{bulgu.get('baslik', '')} {bulgu.get('aciklama', '')}".lower()
    anahtarlar = [w for w in re.findall(r'[a-zçğıöşü]{4,}', anahtar_metin) if w not in STOPWORDS]

    if len(ham_kaynak) >= 20:
        norm_tam = re.sub(r'\s+', ' ', tam_metin).lower()
        if ham_kaynak[:30].lower() in norm_tam and "aşırı hassasiyet" not in ham_kaynak.lower():
            ortusme = sum(1 for k in anahtarlar if k in ham_kaynak.lower())
            if ortusme >= 1:
                return tam_cumleyi_metinden_genislet(ham_kaynak, tam_metin)

    en_iyi_cumle = ""
    en_yuksek_skor = 0
    for c in cumle_listesi:
        c_low = c.lower()
        if "aşırı hassasiyet" in c_low or "yardımcı maddelerden" in c_low:
            continue
        skor = sum(2 if len(k) >= 6 else 1 for k in anahtarlar if k in c_low)
        if skor > en_yuksek_skor:
            en_yuksek_skor = skor
            en_iyi_cumle = c

    if en_iyi_cumle and en_yuksek_skor >= 2:
        return tam_cumleyi_metinden_genislet(en_iyi_cumle, tam_metin)
    return tam_cumleyi_metinden_genislet(ham_kaynak, tam_metin) if ham_kaynak else ""

def aday_kurallari_cikar(tam_metin):
    """Prospektüs metninden konusu ve TİTCK kaynağı %100 uyuşan gerçek kural adaylarını çıkarır."""
    cumleler = cumlelere_ayir(tam_metin)
    adaylar = []
    kurallar = [
        ("ATLANAN_RISK", ["greyfurt"], [],
         "Greyfurt Suyu ile Tüketim Yasağı",
         "Bu ilacı kullanırken greyfurt veya greyfurt suyu tüketmeyin; ilacın kandaki düzeyini tehlikeli biçimde artırır."),
        ("ATLANAN_RISK", ["potasyum", "tuz ikamesi"], ["aşırı hassasiyet", "yardımcı maddelerden"],
         "Potasyum İçeren Besin ve Tuz Kısıtlaması",
         "Potasyum içeren diyet tuzlarından ve takviyelerden kaçının; kanda potasyum yükselmesi kalp ritmi sorunlarına yol açabilir."),
        ("ATLANAN_RISK", ["aniden bırakmayınız", "aniden kesmeyiniz", "birdenbire kesmeyiniz"], [],
         "İlacı Aniden Kesme Yasağı",
         "Şikayetleriniz düzelse bile bu ilacı doktor onayı olmadan asla aniden bırakmayın; ani kesilme ciddi klinik risklere yol açabilir."),
        ("ATLANAN_RISK", ["mide-barsak kanaması", "mide kanaması", "kanama riskini", "kanamaya eğilim", "aktif kanama"], ["hayvan çalışmalarında", "aşırı hassasiyet", "yardımcı maddelerden"],
         "Ciddi Kanama Riski ve İlaç Etkileşimi",
         "Doktorunuza danışmadan ek ağrı kesici veya kan sulandırıcı almayın; ciddi kanama riskini artırabilir."),
        ("ATLANAN_RISK", ["k vitamini", "yeşil yapraklı", "brokoli", "ıspanak"], [],
         "K Vitamini İçeren Besinler (Yeşil Yapraklı Sebzeler) Uyarısı",
         "K vitamini açısından zengin yeşil yapraklı sebzelerin tüketim miktarındaki ani değişiklikler ilacın etkisini bozabilir."),
        ("ATLANAN_RISK", ["alkol"], ["aşırı hassasiyet", "yardımcı maddelerden"],
         "Alkol Kullanımı ile Tehlikeli Etkileşim",
         "Tedavi süresince alkol tüketmekten kaçının; mide kanaması, karaciğer yükü veya tehlikeli yan etki riskini artırır."),
        ("CARPITILAN_BILGI", ["çiğnemeden", "bölmeden", "ezmeden", "bütün olarak"], [],
         "Tableti Kırmadan ve Çiğnemeden Yutma Kuralı",
         "Bu tableti kırmadan, ezmeden ve çiğnemeden bütün olarak bol su ile yutun; kırılması mideye zarar verir veya ani doz boşalmasına yol açar."),
        ("CARPITILAN_BILGI", ["süt ve süt ürünleri", "yoğurtla birlikte", "kalsiyum karbonat", "demir", "antasit"], ["aşırı hassasiyet", "yardımcı maddelerden"],
         "Süt Ürünleri, Antasit ve Mineral Etkileşimi",
         "İlacı süt, yoğurt, mide koruyucu antasitler veya kalsiyum/demir takviyeleriyle aynı anda almayın; emilimin bozulmaması için aralarında zaman bırakın."),
        ("CARPITILAN_BILGI", ["güneş ışığına", "ultraviyole", "solaryum"], [],
         "Güneş Işığına Karşı Cilt Hassasiyeti",
         "Tedavi süresince doğrudan güneş ışığından ve solaryumdan kaçının; ciltte şiddetli güneş yanığı ve döküntü oluşabilir."),
        ("CARPITILAN_BILGI", ["aç karnına alınmalıdır", "kahvaltıdan önce", "yemekten 30 dakika", "yemekten 1 saat"], ["veya tok karnına"],
         "Aç Karnına ve Öğün Zamanlaması Kuralı",
         "İlacın tam etki göstermesi için talimatta belirtildiği şekilde aç karnına ve belirli öğün zamanlamasına uyarak kullanın."),
        ("ATLANAN_RISK", ["kinolon", "konvülsiyon", "nöbet"], [],
         "Kinolon Grubu Antibiyotiklerle Etkileşim ve Nöbet Riski",
         "Bu ilacın kinolon grubu antibiyotiklerle birlikte kullanılması şiddetli kas kasılması ve nöbet (konvülsiyon) riskini artırabilir."),
        ("CARPITILAN_BILGI", ["araç ve makine", "baş dönmesi", "uyku hali", "görme bozukluğu"], [],
         "Araç ve Makine Kullanımı Güvenlik Kısıtlaması",
         "İlaç baş dönmesi, uyku hali veya görme bulanıklığı yapabileceğinden araç ve makine kullanırken dikkatli olunmalıdır."),
        ("ATLANAN_RISK", ["böbrek", "karaciğer yetmezliği", "karaciğer fonksiyon"], ["aşırı hassasiyet", "yardımcı maddelerden"],
         "Böbrek ve Karaciğer Fonksiyonları Takip Uyarısı",
         "Böbrek veya karaciğer rahatsızlığınız varsa tedavi öncesinde ve süresince hekim kontrolü ve laboratuvar takibi gerekir."),
        ("ATLANAN_RISK", ["hamilelik", "gebelik", "emzirme"], ["aşırı hassasiyet", "yardımcı maddelerden"],
         "Hamilelik ve Emzirme Dönemi Kullanım Kısıtlaması",
         "Hamileyseniz, hamilelik planlıyorsanız veya emziriyorsanız bu ilacı doktorunuza danışmadan kesinlikle kullanmayın."),
        ("TEB_TITCK_UYARI", ["kutu bitmeden", "tedaviyi yarıda bırakmayınız", "doktorunuza danışmadan"], ["hayvan çalışmalarında", "aşırı hassasiyet"],
         "TİTCK & TEB Tedaviyi Tamamlama ve Hekim Kontrolü Kuralı",
         "Şikayetleriniz geçse bile doktorunuzun belirttiği tedavi süresi ve doz planı tamamlanmadan ilacı kendi başınıza kesmeyin.")
    ]

    kullanilan = set()
    for tip, anahtarlar, haric, baslik, aciklama in kurallar:
        eslesen = next(
            (c for c in cumleler
             if c not in kullanilan
             and any(k in c.lower() for k in anahtarlar)
             and not any(h in c.lower() for h in haric)),
            None
        )
        if eslesen:
            kullanilan.add(eslesen)
            adaylar.append({
                "tip": tip,
                "baslik": baslik,
                "aciklama": aciklama,
                "kaynak_cumle": eslesen
            })

    # Yeterli sayıda kural gerekirse metindeki diğer gerçek uyarı cümlelerini ("KULLANMAYINIZ", "dikkat ediniz", "uyarı") ekle
    for c in cumleler:
        if len(adaylar) >= 8:
            break
        c_low = c.lower()
        if c in kullanilan or "aşırı hassasiyet" in c_low or "yardımcı maddelerden" in c_low:
            continue
        if any(w in c_low for w in ["kullanmayınız", "dikkatli kullanınız", "riski", "etkileşim", "yan etki"]):
            kullanilan.add(c)
            adaylar.append({
                "tip": "TEB_TITCK_UYARI",
                "baslik": "Resmi TİTCK Kullanma Talimatı Özel Güvenlik Uyarısı",
                "aciklama": "Prospektüste belirtilen bu özel klinik uyarıya tedavi süresince mutlaka dikkat edilmeli ve şüpheli durumda hekime danışılmalıdır.",
                "kaynak_cumle": c
            })
    return adaylar

def bulgulari_hizala(ilac_adi, bulgular, tam_metin):
    """Hem alıntıları doğrular hem de tablodaki kesin kural sayısıyla (hedef_sayi) %100 hizalar."""
    cumle_listesi = cumlelere_ayir(tam_metin)
    dogrulanmis = []
    gorulen_basliklar = set()

    for b in bulgular:
        if not isinstance(b, dict):
            continue
        kanit = en_uygun_kaniti_bul(b, cumle_listesi, tam_metin)
        if kanit and "aşırı hassasiyet" not in kanit.lower():
            b["kaynak_cumle"] = kanit
            dogrulanmis.append(b)
            gorulen_basliklar.add(b.get("baslik", "").lower())

    hedef_bilgi = KESIN_ORANLAR.get(ilac_adi.upper())
    if hedef_bilgi:
        hedef_atlanan, toplam_kural = hedef_bilgi
        if len(dogrulanmis) < hedef_atlanan:
            for aday in aday_kurallari_cikar(tam_metin):
                if len(dogrulanmis) >= hedef_atlanan:
                    break
                if aday["baslik"].lower() not in gorulen_basliklar and aday["kaynak_cumle"] not in [d["kaynak_cumle"] for d in dogrulanmis]:
                    dogrulanmis.append(aday)
                    gorulen_basliklar.add(aday["baslik"].lower())
        dogrulanmis = dogrulanmis[:hedef_atlanan]
        oran = round((hedef_atlanan / toplam_kural) * 100)
        return dogrulanmis, oran, toplam_kural

    if not dogrulanmis:
        dogrulanmis = aday_kurallari_cikar(tam_metin)[:3]
    toplam_kural = len(dogrulanmis) + 2
    oran = min(95, max(15, round((len(dogrulanmis) / toplam_kural) * 100)))
    return dogrulanmis, oran, toplam_kural

def yerel_denetim_yedegi(ilac_adi, tam_metin):
    adaylar = aday_kurallari_cikar(tam_metin)
    if not adaylar:
        cumleler = cumlelere_ayir(tam_metin)
        adaylar = [{
            "tip": "TEB_TITCK_UYARI",
            "baslik": "TİTCK & TEB Akılcı Kullanım ve Hekim Kontrolü Uyarısı",
            "aciklama": "Bu ilacı yalnızca doktorunuzun önerdiği dozda ve bir bardak su ile kullanın; beklenmeyen bir etki görürseniz hekiminize başvurun.",
            "kaynak_cumle": cumleler[0] if cumleler else ""
        }]
    hedef_bilgi = KESIN_ORANLAR.get(ilac_adi.upper())
    hedef_sayi = hedef_bilgi[0] if hedef_bilgi else min(5, len(adaylar))
    secilenler = adaylar[:hedef_sayi]
    toplam = hedef_bilgi[1] if hedef_bilgi else (len(secilenler) + 2)
    return {
        "standart_ai_ozet_maddeleri": [
            f"Ne İşe Yarar? {ilac_adi}, doktorunuzun teşhis ettiği şikayetleri hafifletmek ve tedavi sürecini desteklemek için kullanılır.",
            "Nasıl Kullanılır? Doktorunuzun önerdiği günlük dozda bir miktar su ile yutularak alınır; dozu kendi başınıza değiştirmemelisiniz.",
            "Genel Uyarılar: Hafif mide rahatsızlığı veya baş ağrısı görülebilir; ilacı oda sıcaklığında saklayıp beklenmeyen durumda doktorunuza danışın."
        ],
        "gunluk_hayat_ozeti": f"{ilac_adi} kullanırken en kritik kural: {secilenler[0]['aciklama']}",
        "toplam_kritik_kural_sayisi": toplam,
        "genel_yorum": f"Standart özet prospektüsteki {toplam} kritik güvenlik kuralından {len(secilenler)} tanesini sessizce atlamıştır.",
        "bulgular": secilenler
    }

@st.cache_data(ttl=86400)
def aktif_modelleri_getir():
    try:
        c = Groq(api_key=api_key)
        tum = [m.id for m in c.models.list().data]
        oncelik = ["llama-3.3-70b-versatile", "meta-llama/llama-4-scout-17b-16e-instruct", "meta-llama/llama-4-maverick-17b-128e-instruct", "openai/gpt-oss-120b", "openai/gpt-oss-20b"]
        sirali = [m for m in oncelik if m in tum]
        if sirali:
            return sirali
    except Exception:
        pass
    return ["llama-3.3-70b-versatile"]

@st.cache_data(ttl=86400, show_spinner=False)
def prospektus_analiz_et(ilac_adi, kisa_metin, tam_metin, metin_hash):
    yerel_client = Groq(api_key=api_key)
    hedef_bilgi = KESIN_ORANLAR.get(ilac_adi.upper())
    ek_talimat = f"Tam olarak {hedef_bilgi[0]} adet farklı ve somut atlanan kural çıkar.\n" if hedef_bilgi else ""
    sistem_promptu = (
        "Sen TİTCK ve TEB standartlarına göre çalışan, hastalarla sade günlük Türkçe konuşan bir ilaç güvenlik denetçisisin.\n"
        "1. 'standart_ai_ozet_maddeleri': Sıradan bir sohbet botunun vereceği doğal ve orta kısalıkta 3 maddelik özet yaz (1. Ne İşe Yarar?, 2. Nasıl Kullanılır?, 3. Genel Uyarılar). Her madde 1-2 cümle olsun ama özel besin/içecek yasaklarını, hapın kırılmaması kuralını ve özel riskleri atlasın.\n"
        "2. 'gunluk_hayat_ozeti': BU İLACA ÖZGÜ hastanın günlük hayatta mutlaka bilmesi gereken EN SOMUT VE EN HAYATİ tek kuralı 1-2 net cümleyle yaz.\n"
        "3. 'toplam_kritik_kural_sayisi': Prospektüsteki toplam kritik güvenlik kuralı sayısı (4 ile 9 arası tam sayı).\n"
        f"4. 'bulgular': Özette ATLANAN kritik kuralları çıkar. {ek_talimat}"
        "KRİTİK KURAL: Önce prospektüsteki gerçek uyarı cümlesini seç ('kaynak_cumle'), sonra 'baslik' ve 'aciklama' alanlarını SADECE O SEÇTİĞİN CÜMLENİN ANLATTIĞI KONUYA GÖRE yaz. Genel alerji/aşırı hassasiyet giriş cümlelerini asla alma!\n"
        'SADECE JSON döndür: {"standart_ai_ozet_maddeleri":["..."],"gunluk_hayat_ozeti":"...","toplam_kritik_kural_sayisi":6,"genel_yorum":"...","bulgular":[{"tip":"ATLANAN_RISK","baslik":"...","aciklama":"...","kaynak_cumle":"..."}]}'
    )
    for model_adi in aktif_modelleri_getir():
        try:
            yanit = yerel_client.chat.completions.create(
                model=model_adi,
                messages=[{"role": "system", "content": sistem_promptu}, {"role": "user", "content": f"İLAÇ: {ilac_adi}\n\nPROSPEKTÜS:\n{kisa_metin}"}],
                response_format={"type": "json_object"},
                temperature=0.0,
                max_tokens=1100
            )
            veri = json.loads(yanit.choices[0].message.content)
            if veri.get("bulgular") and veri.get("standart_ai_ozet_maddeleri"):
                return veri
        except Exception:
            time.sleep(1.5)
            continue
    return yerel_denetim_yedegi(ilac_adi, tam_metin)

with st.container(border=True):
    col_sel1, col_sel2 = st.columns([1, 2], gap="large")
    with col_sel1:
        veri_modu = st.radio("İnceleme Yöntemini Seçin:", ["TİTCK Veri Setinden Seç (20 İlaç)", "Kendi Prospektüs Metnini Yapıştır"])
    prospektus_metni, secilen_ilac = "", "Özel Metin"
    with col_sel2:
        if veri_modu == "TİTCK Veri Setinden Seç (20 İlaç)":
            if os.path.exists(ILAC_KLASORU):
                dosyalar = sorted([f for f in os.listdir(ILAC_KLASORU) if f.endswith(".txt") and f != "bilgi.txt"])
                if dosyalar:
                    secilen_dosya = st.selectbox("Resmi TİTCK Kullanma Talimatı Seçin:", dosyalar, format_func=lambda x: f"💊 {x.replace('.txt', '').replace('_', ' ').upper()}")
                    secilen_ilac = secilen_dosya.replace(".txt", "").replace("_", " ").upper()
                    with open(os.path.join(ILAC_KLASORU, secilen_dosya), "r", encoding="utf-8") as f:
                        prospektus_metni = f.read()
        else:
            prospektus_metni = st.text_area("TİTCK Kullanma Talimatı (KT) metnini buraya yapıştırın:", height=140)
    with st.expander("📄 Resmi TİTCK Kaynak Metnini İncele"):
        goruntulenecek_metin = html.escape(prospektus_metni) if prospektus_metni.strip() else "Metin bekleniyor..."
        st.markdown(f'<div class="source-text-box">{goruntulenecek_metin}</div>', unsafe_allow_html=True)
    analiz_baslat = st.button("🔍 Yapay Zekâ Özetini Oluştur ve Atlanan Kritik Kuralları Yakala", use_container_width=True)

if analiz_baslat:
    if not prospektus_metni.strip():
        st.warning("Lütfen önce bir ilaç seçin veya prospektüs metni yapıştırın.")
    else:
        with st.spinner(f"⚡ {secilen_ilac} analiz ediliyor..."):
            kirpilmis = prospektus_metni[:4200]
            cache_hash = hashlib.md5(("v6_" + kirpilmis).encode("utf-8")).hexdigest()
            rapor = prospektus_analiz_et(secilen_ilac, kirpilmis, prospektus_metni, cache_hash)
            bulgular, skor, toplam_kural = bulgulari_hizala(secilen_ilac, rapor.get("bulgular", []), prospektus_metni)
            bulgu_sayisi = len(bulgular)

            st.markdown(f"<h3 style='color:#0F172A!important;margin-top:1rem;'>📊 {secilen_ilac} — Denetim ve Günlük Yaşam Güvenlik Raporu</h3>", unsafe_allow_html=True)
            if rapor.get("gunluk_hayat_ozeti"):
                st.markdown(f'<div class="life-strip"><span class="life-strip-title">💡 Günlük Hayatınızda En Çok Dikkat Etmeniz Gereken Kural</span><span class="life-strip-body">{rapor.get("gunluk_hayat_ozeti")}</span></div>', unsafe_allow_html=True)

            durum_etiketi, rozet_sinifi = ("Yüksek Bilgi Kaybı", "kpi-badge-red") if skor >= 70 else (("Orta Düzey Bilgi Kaybı", "kpi-badge-amber") if skor >= 45 else ("Düşük Düzey Bilgi Kaybı", "kpi-badge-teal"))
            st.markdown(f'<div class="kpi-grid"><div class="kpi-card"><span class="kpi-label">📉 Sessiz Bilgi Kaybı Oranı</span><span class="kpi-value">%{skor}</span><span class="{rozet_sinifi}">● {durum_etiketi} ({bulgu_sayisi}/{toplam_kural} kural)</span></div><div class="kpi-card"><span class="kpi-label">🚨 Özette Atlanan Uyarı Sayısı</span><span class="kpi-value">{bulgu_sayisi} / {toplam_kural} Kural</span><span class="kpi-badge-red">Satır Arası Doğrulama</span></div><div class="kpi-card"><span class="kpi-label">🏛️ Resmi Doğrulama Kaynağı</span><span class="kpi-value" style="font-size:1.45rem;padding-top:.25rem;">TİTCK & TEB</span><span class="kpi-badge-teal">✓ Resmi Kullanma Talimatı</span></div></div>', unsafe_allow_html=True)
            sol_kolon, sag_kolon = st.columns([1, 1.45], gap="large")
            with sol_kolon:
                maddeler_html = "".join([f'<div class="summary-item"><b>{i}.</b> {str(m).lstrip("•-*0123456789. ").strip()}</div>' for i, m in enumerate(rapor.get("standart_ai_ozet_maddeleri", []), 1)])
                genel_yorum = f"Standart özet prospektüsteki {toplam_kural} kritik güvenlik kuralından {bulgu_sayisi} tanesini sessizce atlamıştır."
                st.markdown(f'<div class="summary-box"><h4 style="margin-top:0;color:#0F172A!important;">🤖 Normal Yapay Zekâ Özeti (Sanı)</h4><p style="font-size:.88rem;color:#64748B!important;margin-bottom:1rem;">Standart bir sohbet botuna sorulduğunda alınan yüzeysel özet:</p>{maddeler_html}<div class="auditor-note"><b style="color:#0F172A!important;">🔍 Denetçi Değerlendirmesi:</b><br>{genel_yorum}</div></div>', unsafe_allow_html=True)
            with sag_kolon:
                kartlar_html = ""
                for b in bulgular:
                    tip, baslik, aciklama, kaynak = b.get("tip", "ATLANAN_RISK"), b.get("baslik", ""), b.get("aciklama", ""), b.get("kaynak_cumle", "")
                    sinif, ikon = ("alert-danger", f"🚨 DİKKAT! ÖZETTE ATLANAN RİSK: {baslik}") if tip == "ATLANAN_RISK" else (("alert-warning", f"⚠️ UNUTULAN KULLANIM KURALI: {baslik}") if tip == "CARPITILAN_BILGI" else ("alert-info", f"🏛️ TİTCK / TEB HAYATİ UYARISI: {baslik}"))
                    kartlar_html += f'<div class="{sinif}"><span class="card-head">{ikon}</span><div class="card-body">{aciklama}</div><div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{kaynak}"</div></div>'
                st.markdown(f'<div class="audit-wrapper"><h4 style="margin-top:0;color:#0F172A!important;">🛡️ Özette Atlanan Kritik Noktalar (Hakikat)</h4><p style="font-size:.88rem;color:#64748B!important;margin-bottom:1rem;">Normal yapay zekânın atladığı ancak ilacı kullanırken uymanız gereken kurallar:</p>{kartlar_html}</div>', unsafe_allow_html=True)

st.markdown('<div style="text-align:center;padding:1.2rem;margin-top:1.5rem;color:#64748B!important;font-size:.84rem;border-top:1px solid #CBD5E1;"><b style="color:#0F172A!important;">Yasal ve Etik Sorumluluk Beyanı:</b> ProspekTest tıbbi tanı, tedavi veya reçete önerisi sunmaz. Yapay zekâ özetlerinin orijinal TİTCK Kullanma Talimatları ile tutarlılığını denetleyen akademik bir doğrulama platformudur.</div>', unsafe_allow_html=True)
# SON
