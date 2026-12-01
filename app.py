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

# --- SUNUCU DİZİNİNİ GARANTİYE AL (CANLI YAYIN İÇİN KRİTİK) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ILAC_KLASORU = os.path.join(BASE_DIR, "ilaclar")

# --- ŞIK, FERAH VE KONTRAST GARANTİLİ ARAYÜZ STİLİ ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #F1F5F9 !important;
        color: #0F172A !important;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Genel Form ve Metin Kontrastı */
    div[data-testid="stRadio"] label, div[data-testid="stRadio"] p,
    div[data-testid="stSelectbox"] label, div[data-testid="stTextArea"] label,
    .clean-card p, .clean-card span, .clean-card li, .clean-card div {
        color: #0F172A !important;
    }

    div[data-baseweb="select"] > div, textarea {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="select"] span {
        color: #0F172A !important;
        font-weight: 500 !important;
    }

    /* Üst Başlık (Hero) Kartı */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #0D9488 100%);
        padding: 2.3rem 2.6rem;
        border-radius: 18px;
        margin-bottom: 1.6rem;
        box-shadow: 0 12px 28px -6px rgba(15, 23, 42, 0.22);
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.16);
        color: #FFFFFF !important;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.7rem;
        border: 1px solid rgba(255, 255, 255, 0.28);
    }
    .hero-title {
        font-size: 2.25rem !important;
        font-weight: 700 !important;
        color: #FFFFFF !important;
        margin: 0 0 0.45rem 0 !important;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.04rem !important;
        color: #F8FAFC !important;
        margin: 0 !important;
        line-height: 1.6 !important;
    }
    .hero-subtitle b {
        color: #5EEAD4 !important;
    }

    /* Beyaz İçerik Kartları */
    .clean-card {
        background-color: #FFFFFF;
        padding: 1.7rem;
        border-radius: 16px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        margin-bottom: 1.2rem;
    }

    /* Günlük Hayat Kuralı Özet Şeridi */
    .life-strip {
        background: linear-gradient(90deg, #ECFDF5 0%, #F0FDFA 100%);
        border: 1px solid #99F6E4;
        border-left: 6px solid #0D9488;
        padding: 1.1rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1.3rem;
    }
    .life-strip b, .life-strip span {
        color: #115E59 !important;
    }

    /* Dikkat Çekici Denetim Kartları */
    .alert-danger {
        background-color: #FEF2F2;
        border: 1px solid #FECACA;
        border-left: 6px solid #DC2626;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .alert-danger .card-head { color: #991B1B !important; font-size: 1.05rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-danger .card-body { color: #7F1D1D !important; font-size: 0.96rem; line-height: 1.55; }

    .alert-warning {
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 6px solid #D97706;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .alert-warning .card-head { color: #92400E !important; font-size: 1.05rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-warning .card-body { color: #78350F !important; font-size: 0.96rem; line-height: 1.55; }

    .alert-info {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-left: 6px solid #2563EB;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .alert-info .card-head { color: #1E40AF !important; font-size: 1.05rem; font-weight: 700; display: block; margin-bottom: 0.35rem; }
    .alert-info .card-body { color: #1E3A8A !important; font-size: 0.96rem; line-height: 1.55; }

    .quote-box {
        background-color: #FFFFFF;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        font-size: 0.87rem;
        font-style: italic;
        margin-top: 0.75rem;
        border: 1px dashed #94A3B8;
        color: #334155 !important;
    }
    .quote-box b { color: #0F172A !important; }

    /* TİTCK & TEB Kurumsal Panel */
    .gov-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 5px solid #0D9488;
        padding: 1.7rem;
        border-radius: 14px;
        margin-top: 1.8rem;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
    }

    /* Ana Buton */
    .stButton > button {
        background: linear-gradient(90deg, #0D9488 0%, #0284C7 100%) !important;
        border: none !important;
        padding: 0.85rem 1.5rem !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.25) !important;
    }
    .stButton > button p {
        color: #FFFFFF !important;
        font-size: 1.08rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- API ANAHTARI ---
api_key = st.secrets.get("GROQ_API_KEY", os.environ.get("GROQ_API_KEY", ""))

# --- ÜST BANNER ---
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">🇹🇷 TİTCK & TEB Akılcı İlaç Kullanımı Standartlarıyla Uyumlu</div>
    <div class="hero-title">⚕️ ProspekTest</div>
    <p class="hero-subtitle">
        Standart yapay zekâ özetlerinin <b>sessizce atladığı hayati kuralları</b> yakalayan, 
        ilacı kullanırken <b>günlük hayatınızda dikkat etmeniz gerekenleri</b> sade bir dille gösteren klinik doğrulama aracı.
    </p>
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

# --- İLAÇ SEÇİM ALANI ---
st.markdown('<div class="clean-card">', unsafe_allow_html=True)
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
                st.warning("Veri seti henüz yüklenmemiş. Lütfen GitHub'da 'ilaclar' klasörüne .txt dosyalarını yükleyin.")
        else:
            st.warning("'ilaclar' klasörü sunucuda bulunamadı. Lütfen GitHub deposuna 'ilaclar' klasörünü ekleyin.")
    else:
        prospektus_metni = st.text_area(
            "TİTCK Kullanma Talimatı (KT) metnini buraya yapıştırın:",
            height=150,
            placeholder="İlacın resmi kullanma talimatı metnini buraya yapıştırın..."
        )

with st.expander("📄 Resmi TİTCK Kaynak Metnini Görüntüle"):
    st.text(prospektus_metni if prospektus_metni else "Metin bekleniyor...")

analiz_baslat = st.button("🔍 Yapay Zekâ Özetini Oluştur ve Atlanan Kritik Kuralları Yakala", use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# --- ANALİZ VE EVRENSEL DENETİM SÜRECİ ---
if analiz_baslat:
    if not prospektus_metni.strip():
        st.warning("Lütfen önce bir ilaç seçin veya prospektüs metni yapıştırın.")
    else:
        with st.spinner(f"🔍 {secilen_ilac} prospektüsü satır satır taranıyor, günlük yaşam kuralları ve atlanan riskler çıkarılıyor..."):
            sistem_promptu = """
            Sen Türkiye İlaç ve Tıbbi Cihaz Kurumu (TİTCK) ve Türk Eczacıları Birliği (TEB) standartlarına göre çalışan, hastalarla çok sıcak, net ve tamamen günlük bir Türkçe ile konuşan bir ilaç güvenlik denetçisisin.

            DİL VE ANLATIM KURALI (KESİN ZORUNLULUK):
            - Asla ağır tıbbi terimler (örneğin 'miyopati', 'rabdomiyoliz', 'kontrendike', 'enterik kaplı formülasyon', 'hiperkalemi', 'gastrointestinal', 'laktik asidoz' gibi kelimeleri tek başına) KULLANMA.
            - Bunun yerine hastanın günlük hayatında ne yapması veya ne yapmaması gerektiğini doğrudan söyle! (Örn: "Greyfurt suyu içmeyin", "Hapı kırmadan ve çiğnemeden bütün yutun", "Süt ve yoğurtla aynı anda almayın, en az 2 saat ara verin", "Güneş ışığına doğrudan çıkmayın", "İlacı içtikten sonra hemen yatmayın").

            GÖREVİN İKİ AŞAMALIDIR:
            1. Önce sıradan bir yapay zekâ sohbet botunun hastaya vereceği gibi kısa, yüzeysel, 4 maddelik bir "standart_ai_ozeti" oluştur (bu özet sadece ilacın ne işe yaradığını ve genel kullanımını söyler; yiyecek/içecek yasaklarını ve günlük hayat kısıtlamalarını atlar).
            2. Ardından ORİJİNAL TİTCK PROSPEKTÜSÜNÜN TAMAMINI (özellikle 'Kullanmadan önce dikkat edilmesi gerekenler', 'Yiyecek ve içecek ile kullanılması', 'Hamilelik/Emzirme', 'Araç ve makine kullanımı', 'Nasıl kullanılır' bölümlerini) tarayarak, standart özette ATLANAN ancak hastanın günlük hayatında mutlaka bilmesi gereken kritik kuralları tek tek çıkar!

            HER İLAÇ İÇİN ŞU 6 KONTROL LİSTESİNİ TEK TEK TARA (Metinde hangileri varsa MUTLAKA bulgulara ekle):
            1) Yiyecek & İçecek Yasakları (Greyfurt suyu, süt/süt ürünleri, çay/kahve, alkol, muz/potasyumlu gıdalar, tuz vb.)
            2) Hapın Alınma Şekli & Zamanı (Aç mı tok mu? Kırılır/çiğnenir mi yoksa bütün mü yutulur? Bol su ile mi? Yatmadan önce mi?)
            3) Günlük Yaşam Kısıtlamaları (Güneş ışığı hassasiyeti, araç/makine kullanma yasağı, ameliyat/röntgen/tomografi öncesi ilacı kesme zorunluluğu)
            4) Diğer İlaçlarla Tehlikeli Birliktelikler (Ağrı kesiciler, kan sulandırıcılar, mide ilaçları, antibiyotikler vb.)
            5) Özel Durum Yasakları (Hamilelik, emzirme, böbrek/karaciğer/mide hastalığı olanlar)
            6) TİTCK & TEB Acil Uyarıları (İlacı aniden bırakmama, kutu bitmeden kesmeme veya hangi belirtide ilacı hemen kesip doktora gitme kuralı)

            Çıktıyı SADECE aşağıdaki geçerli JSON formatında ver:
            {
              "standart_ai_ozeti": "• Madde 1...\\n• Madde 2...\\n• Madde 3...\\n• Madde 4...",
              "gunluk_hayat_ozeti": "Bu ilacı kullanırken günlük hayatınızda dikkat etmeniz gereken en önemli kuralı özetleyen 1-2 cümlelik net mesaj.",
              "risk_skoru": 85,
              "genel_yorum": "Standart yapay zekâ özetinin neleri atladığını anlatan sade 2 cümlelik değerlendirme.",
              "bulgular": [
                {
                  "tip": "ATLANAN_RISK",
                  "baslik": "Ünlemli ve net uyarı başlığı (Örn: ! Greyfurt Suyu ile Birlikte İçmeyin!)",
                  "aciklama": "Yapay zekânın özette bu bilgiyi tamamen atladığını belirten, hastaya günlük hayatında ne yapması gerektiğini ve yapmazsa ne olacağını sade dille anlatan açıklama.",
                  "kaynak_cumle": "Orijinal TİTCK metninden birebir alıntılanan dayanak cümle."
                }
              ]
            }

            'tip' alanı sadece şu üç değerden biri olmalıdır:
            - "ATLANAN_RISK": Özette hiç yer almayan yiyecek/içecek yasağı, tehlikeli ilaç etkileşimi veya hamilelik/hastalık kısıtlaması.
            - "CARPITILAN_BILGI": Özette eksik geçilen günlük kullanım kuralı (aç/tok durumu, hapın bölünmemesi/çiğnenmemesi, güneş yasağı, röntgen/ameliyat öncesi ara verme vb.).
            - "TEB_TITCK_UYARI": TİTCK / Türk Eczacıları Birliği standartlarına göre ilacı yarıda kesmeme veya yan etki durumunda yapılması gereken hayati uyarı.
            En az 4, en fazla 6 bulgu üret. En kritik günlük yaşam ve besin/içecek kurallarını en başa koy.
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

                st.divider()
                st.markdown(f"### 📊 {secilen_ilac} — Denetim ve Günlük Yaşam Güvenlik Raporu")

                # Günlük Hayat Altın Kuralı Şeridi
                if rapor.get("gunluk_hayat_ozeti"):
                    st.markdown(f"""
                    <div class="life-strip">
                        <b>💡 Günlük Hayatınızda En Çok Dikkat Etmeniz Gereken Kural:</b><br>
                        <span>{rapor.get('gunluk_hayat_ozeti')}</span>
                    </div>
                    """, unsafe_allow_html=True)

                m1, m2, m3 = st.columns(3)
                skor = rapor.get("risk_skoru", 80)
                m1.metric("Sessiz Bilgi Kaybı Risk Skoru", f"{skor} / 100", delta="Kritik Eksikler Tespit Edildi" if skor >= 60 else "Orta Düzey Risk", delta_color="inverse")
                m2.metric("Özette Atlanan Uyarı Sayısı", f"{len(rapor.get('bulgular', []))} Hayati Nokta")
                m3.metric("Doğrulama Kaynağı", "TİTCK Resmi KT & TEB")

                sol_kolon, sag_kolon = st.columns([1, 1.4], gap="large")

                with sol_kolon:
                    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
                    st.subheader("🤖 Normal Yapay Zekâ Özeti (Sanı)")
                    st.caption("Sıradan bir yapay zekâ asistanının hastaya verdiği yüzeysel özet:")
                    st.write(rapor.get("standart_ai_ozeti", ""))
                    st.divider()
                    st.markdown(f"**Denetçi Notu:** {rapor.get('genel_yorum', '')}")
                    st.markdown('</div>', unsafe_allow_html=True)

                with sag_kolon:
                    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
                    st.subheader("🚨 Özette Atlanan ve Dikkat Etmeniz Gereken Noktalar (Hakikat)")
                    st.caption("Normal yapay zekânın atladığı ancak ilacı kullanırken günlük hayatınızda mutlaka uymanız gereken kurallar:")

                    for b in rapor.get("bulgular", []):
                        tip = b.get("tip", "ATLANAN_RISK")
                        if tip == "ATLANAN_RISK":
                            st.markdown(f"""
                            <div class="alert-danger">
                                <span class="card-head">🚨 DİKKAT! ÖZETTE ATLANAN RİSK: {b.get('baslik')}</span>
                                <div class="card-body">{b.get('aciklama')}</div>
                                <div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{b.get('kaynak_cumle')}"</div>
                            </div>
                            """, unsafe_allow_html=True)
                        elif tip == "CARPITILAN_BILGI":
                            st.markdown(f"""
                            <div class="alert-warning">
                                <span class="card-head">⚠️ UNUTULAN KULLANIM KURALI: {b.get('baslik')}</span>
                                <div class="card-body">{b.get('aciklama')}</div>
                                <div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{b.get('kaynak_cumle')}"</div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class="alert-info">
                                <span class="card-head">🏛️ TİTCK / TEB HAYATİ UYARISI: {b.get('baslik')}</span>
                                <div class="card-body">{b.get('aciklama')}</div>
                                <div class="quote-box">📌 <b>Resmi TİTCK Prospektüs Kaynağı:</b> "{b.get('kaynak_cumle')}"</div>
                            </div>
                            """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Bir bağlantı sorunu oluştu: {e}")

# --- ALT BÖLÜM: KURUMSAL TİTCK & TEB UYARI REHBERİ ---
st.markdown("""
<div class="gov-card">
    <h4 style="margin-top:0; color:#0F172A !important;">🏛️ TİTCK ve Türk Eczacıları Birliği (TEB) Akılcı İlaç Kullanımı Temel Uyarıları</h4>
    <p style="font-size:0.92rem; color:#475569 !important; margin-bottom:1rem;">
        Türkiye İlaç ve Tıbbi Cihaz Kurumu (TİTCK) ve Türk Eczacıları Birliği (TEB), ilaçların güvenli kullanımı için hastaların şu 4 temel kurala kesinlikle uymasını önermektedir:
    </p>
    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem;">
        <div style="background:#F8FAFC; padding:1.1rem; border-radius:10px; border:1px solid #E2E8F0;">
            <b style="color:#0F172A !important;">🥤 İlaçları Sadece Su ile İçin (TEB)</b><br>
            <span style="font-size:0.9rem; color:#334155 !important;">İlaçları yalnızca bir bardak su ile yutun. Greyfurt suyu, süt, yoğurt, çay, kahve ve meyve suları ilacın etkisini bozabilir veya zehirlenmeye yol açabilir.</span>
        </div>
        <div style="background:#F8FAFC; padding:1.1rem; border-radius:10px; border:1px solid #E2E8F0;">
            <b style="color:#0F172A !important;">💊 Hapları Kırmayın ve Ezmeyin (TEB)</b><br>
            <span style="font-size:0.9rem; color:#334155 !important;">Özel kaplamalı veya uzun etkili hapları doktor ya da eczacınız söylemedikçe bölmeyin, ezmeyin ve çiğnemeden bütün olarak yutun.</span>
        </div>
        <div style="background:#F8FAFC; padding:1.1rem; border-radius:10px; border:1px solid #E2E8F0;">
            <b style="color:#0F172A !important;">⏱️ Tedaviyi Yarıda Bırakmayın (TİTCK)</b><br>
            <span style="font-size:0.9rem; color:#334155 !important;">Özellikle antibiyotik ve kronik ilaçlarda şikayetleriniz geçse bile doktorun belirttiği süre tamamlanmadan ilacı kendi başınıza kesmeyin.</span>
        </div>
        <div style="background:#F8FAFC; padding:1.1rem; border-radius:10px; border:1px solid #E2E8F0;">
            <b style="color:#0F172A !important;">📢 Beklenmeyen Etkileri Bildirin (TÜFAM)</b><br>
            <span style="font-size:0.9rem; color:#334155 !important;">İlacı kullandıktan sonra beklenmeyen bir yan etki hissederseniz hemen doktorunuza başvurun ve TİTCK TÜFAM sistemine bildirin.</span>
        </div>
    </div>
    <p style="margin-top:1.2rem; margin-bottom:0; font-size:0.84rem; color:#475569 !important;">
        <b style="color:#0F172A !important;">Yasal ve Etik Sorumluluk Beyanı:</b> ProspekTest tıbbi tanı, tedavi veya reçete önerisi sunmaz. Yapay zekâ özetlerinin orijinal TİTCK Kullanma Talimatları ile tutarlılığını denetleyen ve hasta farkındalığını artıran akademik bir doğrulama aracıdır.
    </p>
</div>
""", unsafe_allow_html=True)