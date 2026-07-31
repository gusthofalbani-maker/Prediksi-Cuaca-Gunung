import os
import base64
import requests
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta, timezone, date

st.set_page_config(
    page_title="Prediksi Cuaca Gunung Indonesia",
    page_icon="⛰️",
    layout="wide"
)

def get_api_key():
    try:
        return st.secrets.get("OPENWEATHER_API_KEY", "") or os.getenv("OPENWEATHER_API_KEY", "")
    except Exception:
        return os.getenv("OPENWEATHER_API_KEY", "")

API_KEY = get_api_key()

def gambar_ke_base64(path_gambar):
    try:
        with open(path_gambar, "rb") as file_gambar:
            return base64.b64encode(file_gambar.read()).decode("utf-8")
    except FileNotFoundError:
        return None

GUNUNG_DATA = {

    # ===== JAWA TIMUR =====
    "Gunung Semeru": {"lat": -8.1080, "lon": 112.9220, "lokasi": "Jawa Timur", "tinggi": 3676, "level": "Sulit", "basecamp": "Ranu Pani", "catatan": "Gunung tertinggi di Jawa dengan jalur panjang, suhu dingin, dan aktivitas vulkanik aktif. Wajib cek status sebelum naik."},
    "Gunung Bromo": {"lat": -7.9425, "lon": 112.9530, "lokasi": "Jawa Timur", "tinggi": 2329, "level": "Mudah", "basecamp": "Cemoro Lawang", "catatan": "Akses mudah, terkenal sunrise. Angin kencang dan debu pasir cukup ekstrem."},
    "Gunung Arjuno": {"lat": -7.7250, "lon": 112.5890, "lokasi": "Jawa Timur", "tinggi": 3339, "level": "Sulit", "basecamp": "Tretes", "catatan": "Jalur panjang dan melelahkan, cocok untuk pendaki berpengalaman."},
    "Gunung Welirang": {"lat": -7.7330, "lon": 112.5830, "lokasi": "Jawa Timur", "tinggi": 3156, "level": "Menengah", "basecamp": "Tretes", "catatan": "Terdapat aktivitas tambang belerang, jalur cukup jelas."},
    "Gunung Ijen": {"lat": -8.0580, "lon": 114.2420, "lokasi": "Jawa Timur", "tinggi": 2799, "level": "Menengah", "basecamp": "Paltuding", "catatan": "Terkenal blue fire, waspadai gas belerang."},
    "Gunung Raung": {"lat": -8.1250, "lon": 114.0420, "lokasi": "Jawa Timur", "tinggi": 3332, "level": "Ekstrem", "basecamp": "Kalibaru", "catatan": "Pendakian teknis, butuh skill tali."},
    "Gunung Lamongan": {"lat": -7.9800, "lon": 113.3400, "lokasi": "Jawa Timur", "tinggi": 1651, "level": "Mudah", "basecamp": "Klakah", "catatan": "Gunung kecil dengan trek ringan."},
    "Gunung Wilis": {"lat": -7.8080, "lon": 111.8080, "lokasi": "Jawa Timur", "tinggi": 2169, "level": "Menengah", "basecamp": "Ngliman", "catatan": "Hutan lebat dan jalur panjang."},

    # ===== JAWA TENGAH =====
    "Gunung Merapi": {"lat": -7.5407, "lon": 110.4460, "lokasi": "DIY/Jateng", "tinggi": 2930, "level": "Sulit", "basecamp": "Selo", "catatan": "Gunung aktif, wajib cek status sebelum naik."},
    "Gunung Merbabu": {"lat": -7.4548, "lon": 110.4408, "lokasi": "Jawa Tengah", "tinggi": 3145, "level": "Menengah", "basecamp": "Selo", "catatan": "Sabana luas, view indah, tetapi berangin."},
    "Gunung Sindoro": {"lat": -7.3000, "lon": 109.9950, "lokasi": "Jawa Tengah", "tinggi": 3153, "level": "Menengah", "basecamp": "Kledung", "catatan": "Jalur terbuka dan panas."},
    "Gunung Sumbing": {"lat": -7.3842, "lon": 110.0706, "lokasi": "Jawa Tengah", "tinggi": 3371, "level": "Sulit", "basecamp": "Garung", "catatan": "Tanjakan ekstrem, fisik kuat diperlukan."},
    "Gunung Slamet": {"lat": -7.2420, "lon": 109.2088, "lokasi": "Jawa Tengah", "tinggi": 3428, "level": "Sulit", "basecamp": "Bambangan", "catatan": "Jalur panjang dan berat."},
    "Gunung Prau": {"lat": -7.1869, "lon": 109.9226, "lokasi": "Jawa Tengah", "tinggi": 2565, "level": "Mudah", "basecamp": "Patak Banteng", "catatan": "Favorit pemula, sunrise bagus."},
    "Gunung Andong": {"lat": -7.3700, "lon": 110.4000, "lokasi": "Jawa Tengah", "tinggi": 1726, "level": "Mudah", "basecamp": "Sawit", "catatan": "Pendakian singkat, cocok pemula."},
    "Gunung Telomoyo": {"lat": -7.3900, "lon": 110.4100, "lokasi": "Jawa Tengah", "tinggi": 1894, "level": "Mudah", "basecamp": "Dalangan", "catatan": "Bisa naik kendaraan sampai atas."},
    "Gunung Ungaran": {"lat": -7.1800, "lon": 110.3500, "lokasi": "Jawa Tengah", "tinggi": 2050, "level": "Menengah", "basecamp": "Gedong Songo", "catatan": "Hutan pinus dan jalur jelas."},

    # ===== JAWA BARAT =====
    "Gunung Gede": {"lat": -6.7816, "lon": 106.9651, "lokasi": "Jawa Barat", "tinggi": 2958, "level": "Menengah", "basecamp": "Cibodas", "catatan": "Gunung populer dengan jalur terawat."},
    "Gunung Pangrango": {"lat": -6.7700, "lon": 106.9650, "lokasi": "Jawa Barat", "tinggi": 3019, "level": "Menengah", "basecamp": "Cibodas", "catatan": "Jalur panjang, Terkenal dengan sabana Mandalawangi."},
    "Gunung Salak": {"lat": -6.7200, "lon": 106.7300, "lokasi": "Jawa Barat", "tinggi": 2211, "level": "Menengah", "basecamp": "Pasir Reungit", "catatan": "Hutan lebat dan lembap."},
    "Gunung Ciremai": {"lat": -6.8900, "lon": 108.4000, "lokasi": "Jawa Barat", "tinggi": 3078, "level": "Sulit", "basecamp": "Linggarjati", "catatan": "Gunung tertinggi di Jawa Barat."},
    "Gunung Papandayan": {"lat": -7.3200, "lon": 107.7300, "lokasi": "Jawa Barat", "tinggi": 2665, "level": "Mudah", "basecamp": "Camp David", "catatan": "Kawah aktif dan ramah pemula."},
    "Gunung Guntur": {"lat": -7.1400, "lon": 107.8400, "lokasi": "Jawa Barat", "tinggi": 2249, "level": "Sulit", "basecamp": "Cipanas", "catatan": "Tanjakan pasir ekstrem."},
    "Gunung Burangrang": {"lat": -6.7600, "lon": 107.6100, "lokasi": "Jawa Barat", "tinggi": 2064, "level": "Menengah", "basecamp": "Legok Haji", "catatan": "Alternatif Tangkuban."},
    "Gunung Manglayang": {"lat": -6.8800, "lon": 107.7500, "lokasi": "Jawa Barat", "tinggi": 1818, "level": "Menengah", "basecamp": "Baru Beureum", "catatan": "Pendakian cukup santai."},
    "Gunung Tampomas": {"lat": -6.7700, "lon": 107.9500, "lokasi": "Jawa Barat", "tinggi": 1684, "level": "Mudah", "basecamp": "Narimbang", "catatan": "Gunung kecil cocok latihan."},

    # ===== SUMATERA =====
    "Gunung Kerinci": {"lat": -1.6974, "lon": 101.2640, "lokasi": "Sumatera", "tinggi": 3805, "level": "Sulit", "basecamp": "Kersik Tuo", "catatan": "Gunung tertinggi Sumatera."},
    "Gunung Marapi": {"lat": -0.3810, "lon": 100.4730, "lokasi": "Sumbar", "tinggi": 2891, "level": "Menengah", "basecamp": "Koto Baru", "catatan": "Gunung aktif."},
    "Gunung Singgalang": {"lat": -0.3940, "lon": 100.3210, "lokasi": "Sumbar", "tinggi": 2877, "level": "Menengah", "basecamp": "Pandai Sikek", "catatan": "Danau di puncak."},
    "Gunung Sibayak": {"lat": 3.2000, "lon": 98.5000, "lokasi": "Sumut", "tinggi": 2212, "level": "Mudah", "basecamp": "Berastagi", "catatan": "Pendakian singkat."},
    "Gunung Sinabung": {"lat": 3.1700, "lon": 98.3900, "lokasi": "Sumut", "tinggi": 2460, "level": "Tertutup", "basecamp": "-", "catatan": "Sering erupsi, tidak dibuka untuk umum."},

    # ===== BALI & NUSA TENGGARA =====
    "Gunung Agung": {"lat": -8.3420, "lon": 115.5080, "lokasi": "Bali", "tinggi": 3031, "level": "Sulit", "basecamp": "Besakih", "catatan": "Gunung tertinggi Bali, jalur terjal."},
    "Gunung Batur": {"lat": -8.2420, "lon": 115.3750, "lokasi": "Bali", "tinggi": 1717, "level": "Mudah", "basecamp": "Toya Bungkah", "catatan": "Sunrise populer."},
    "Gunung Rinjani": {"lat": -8.4113, "lon": 116.4573, "lokasi": "NTB", "tinggi": 3726, "level": "Sulit", "basecamp": "Sembalun", "catatan": "Trek panjang dan berat."},
    "Gunung Tambora": {"lat": -8.2500, "lon": 118.0000, "lokasi": "NTB", "tinggi": 2850, "level": "Sulit", "basecamp": "Pancasila", "catatan": "Kaldera luas bekas letusan besar."},

    # ===== SULAWESI =====
    "Gunung Latimojong": {"lat": -3.3800, "lon": 120.0200, "lokasi": "Sulsel", "tinggi": 3478, "level": "Sulit", "basecamp": "Karangan", "catatan": "Gunung tertinggi Sulawesi."},
    "Gunung Klabat": {"lat": 1.4500, "lon": 125.0300, "lokasi": "Sulut", "tinggi": 1995, "level": "Menengah", "basecamp": "Airmadidi", "catatan": "Pendakian populer di Sulut."}
} 

KATEGORI_AKTIVITAS = [
    "Tracking Santai",
    "Trail Run",
    "Camping",
    "Foto Sunrise",
    "Pendakian Pemula"
]

st.markdown("""
<style>
:root {
    --bg-main: #07130f;
    --bg-card: rgba(255, 255, 255, 0.08);
    --bg-soft: rgba(255, 255, 255, 0.12);
    --border: rgba(255, 255, 255, 0.16);
    --text-main: #f8fafc;
    --text-muted: #cbd5e1;
    --green: #4ade80;
    --yellow: #facc15;
    --red: #fb7185;
    --blue: #38bdf8;
}

.stApp {
    background:
        radial-gradient(circle at top left, rgba(74, 222, 128, 0.16), transparent 32%),
        radial-gradient(circle at top right, rgba(56, 189, 248, 0.12), transparent 30%),
        linear-gradient(135deg, #06110d 0%, #0b1f17 45%, #10251b 100%);
    color: var(--text-main);
}

.block-container {
    max-width: 1180px;
    padding-top: 4rem;
    padding-bottom: 4rem;
}
            section.main > div {
    padding-top: 0rem;
}

.hero-card {
    padding: 2rem;
    border-radius: 28px;
    background:
        linear-gradient(135deg, rgba(255,255,255,0.13), rgba(255,255,255,0.04)),
        linear-gradient(135deg, rgba(34,197,94,0.14), rgba(14,165,233,0.08));
    border: 1px solid var(--border);
    box-shadow: 0 24px 80px rgba(0,0,0,0.32);
    margin-bottom: 1.4rem;
}

.hero-kicker {
    display: inline-flex;
    padding: 0.45rem 0.8rem;
    border-radius: 999px;
    background: rgba(74, 222, 128, 0.12);
    border: 1px solid rgba(74, 222, 128, 0.28);
    color: #bbf7d0;
    font-size: 0.86rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}

.hero-title {
    margin-top: 1rem;
    font-size: clamp(2rem, 5vw, 4rem);
    line-height: 1.02;
    font-weight: 900;
    letter-spacing: -0.06em;
}

.hero-desc {
    max-width: 760px;
    margin-top: 1rem;
    color: var(--text-muted);
    font-size: 1.05rem;
    line-height: 1.8;
}

.info-card {
    padding: 1.25rem;
    border-radius: 22px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    height: 100%;
}

.info-card h3 {
    margin: 0 0 .4rem 0;
    font-size: 1.05rem;
}

.info-card p {
    color: var(--text-muted);
    margin: 0;
    line-height: 1.65;
}

.status-badge {
    display: inline-flex;
    align-items: center;
    padding: 0.45rem 0.8rem;
    border-radius: 999px;
    font-weight: 800;
    font-size: 0.9rem;
    border: 1px solid var(--border);
}

.safe {
    color: #bbf7d0;
    background: rgba(34, 197, 94, 0.16);
    border-color: rgba(34, 197, 94, 0.35);
}

.warning {
    color: #fef08a;
    background: rgba(250, 204, 21, 0.14);
    border-color: rgba(250, 204, 21, 0.35);
}

.danger {
    color: #fecdd3;
    background: rgba(251, 113, 133, 0.16);
    border-color: rgba(251, 113, 133, 0.35);
}

div[data-testid="stMetric"] {
    padding: 1rem;
    border-radius: 20px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.14);
}

div[data-testid="stMetricValue"] {
    font-size: 1.55rem;
    font-weight: 900;
}

div[data-testid="stMetricLabel"] {
    color: var(--text-muted);
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 14px;
    min-height: 3rem;
    border: 1px solid rgba(255,255,255,0.18);
    background: linear-gradient(135deg, #16a34a, #0f766e);
    color: white;
    font-weight: 800;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: rgba(255,255,255,0.34);
    filter: brightness(1.08);
}

[data-testid="stExpander"] {
    border-radius: 18px;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
}

[data-testid="stTabs"] button {
    font-weight: 800;
}

.warning-box {
    padding: 1rem;
    border-radius: 18px;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.28);
    color: #dbeafe;
    margin-top: 2rem;
}

.danger-box {
    padding: 1rem;
    border-radius: 18px;
    background: rgba(251, 113, 133, 0.12);
    border: 1px solid rgba(251, 113, 133, 0.28);
    color: #ffe4e6;
    line-height: 1.65;
}

.safe-box {
    padding: 1rem;
    border-radius: 18px;
    background: rgba(34, 197, 94, 0.12);
    border: 1px solid rgba(34, 197, 94, 0.28);
    color: #dcfce7;
    line-height: 1.65;
}

@media (max-width: 1024px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero-card {
        padding: 1.5rem;
        border-radius: 24px;
    }
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
    }

    .hero-card {
        padding: 1.2rem;
        border-radius: 20px;
    }

    .hero-desc {
        font-size: 0.98rem;
        line-height: 1.7;
    }

    div[data-testid="stMetric"] {
        padding: 0.85rem;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.25rem;
    }

    .info-card {
        padding: 1rem;
        border-radius: 18px;
    }
}

@media (max-width: 480px) {
    .hero-title {
        letter-spacing: -0.035em;
    }

    .hero-kicker {
        font-size: 0.78rem;
    }

    .hero-desc {
        font-size: 0.94rem;
    }

    .stButton > button,
    .stDownloadButton > button {
        width: 100%;
        min-height: 2.8rem;
    }
}
</style>
""", unsafe_allow_html=True)

def local_time_from_timestamp(timestamp, offset_seconds):
    waktu = datetime.fromtimestamp(timestamp, tz=timezone.utc) + timedelta(seconds=offset_seconds)
    return waktu.replace(tzinfo=None)

@st.cache_data(ttl=600)
def ambil_cuaca(lat, lon, api_key):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": "metric",
        "lang": "id"
    }

    response = requests.get(url, params=params, timeout=15)

    if response.status_code != 200:
        try:
            pesan = response.json().get("message", "API tidak mengembalikan pesan error.")
        except Exception:
            pesan = response.text[:160]

        raise RuntimeError(f"Gagal mengambil data cuaca: {pesan}")

    return response.json()

def ubah_ke_dataframe(data):
    offset = data.get("city", {}).get("timezone", 0)
    rows = []

    for item in data.get("list", []):
        waktu_lokal = local_time_from_timestamp(item["dt"], offset)
        weather = item.get("weather", [{}])[0]
        main = item.get("main", {})
        wind = item.get("wind", {})
        rain = item.get("rain", {})
        clouds = item.get("clouds", {})

        rows.append({
            "waktu": waktu_lokal,
            "tanggal": waktu_lokal.date(),
            "jam": waktu_lokal.strftime("%H:%M"),
            "suhu": float(main.get("temp", 0)),
            "terasa": float(main.get("feels_like", 0)),
            "suhu_min": float(main.get("temp_min", 0)),
            "suhu_max": float(main.get("temp_max", 0)),
            "kelembapan": int(main.get("humidity", 0)),
            "tekanan": int(main.get("pressure", 0)),
            "cuaca": weather.get("description", "-").title(),
            "cuaca_utama": weather.get("main", "-"),
            "angin_mps": float(wind.get("speed", 0)),
            "angin_kmh": float(wind.get("speed", 0)) * 3.6,
            "awan": int(clouds.get("all", 0)),
            "peluang_hujan": float(item.get("pop", 0)) * 100,
            "curah_hujan": float(rain.get("3h", 0))
        })

    return pd.DataFrame(rows)

def pilih_prakiraan_terdekat(df, tanggal_dipilih, jam_dipilih):
    data_hari = df[df["tanggal"] == tanggal_dipilih].copy()

    if data_hari.empty:
        return None, data_hari

    data_hari["selisih_jam"] = data_hari["waktu"].apply(lambda x: abs(x.hour - jam_dipilih))
    hasil = data_hari.sort_values(["selisih_jam", "waktu"]).iloc[0]
    return hasil, data_hari.drop(columns=["selisih_jam"])

def hitung_skor(row, kategori):
    skor = 100
    alasan = []

    cuaca_utama = str(row["cuaca_utama"]).lower()
    peluang_hujan = float(row["peluang_hujan"])
    curah_hujan = float(row["curah_hujan"])
    angin = float(row["angin_kmh"])
    suhu = float(row["suhu"])
    kelembapan = int(row["kelembapan"])
    awan = int(row["awan"])

    if "thunderstorm" in cuaca_utama:
        skor -= 45
        alasan.append("Ada potensi badai petir. Aktivitas luar ruang sebaiknya ditunda.")

    if "rain" in cuaca_utama or "drizzle" in cuaca_utama:
        skor -= 25
        alasan.append("Ada hujan. Jalur bisa licin dan jarak pandang menurun.")

    if peluang_hujan >= 70:
        skor -= 22
        alasan.append("Peluang hujan tinggi.")

    elif peluang_hujan >= 45:
        skor -= 12
        alasan.append("Peluang hujan sedang. Tetap siapkan perlindungan hujan.")

    if curah_hujan >= 5:
        skor -= 22
        alasan.append("Curah hujan cukup besar dalam 3 jam.")

    elif curah_hujan >= 1:
        skor -= 10
        alasan.append("Ada curah hujan ringan sampai sedang.")

    if angin >= 40:
        skor -= 28
        alasan.append("Angin sangat kencang. Area puncak dan punggungan lebih berisiko.")

    elif angin >= 28:
        skor -= 16
        alasan.append("Angin cukup kencang. Perlu waspada di area terbuka.")

    if suhu <= 8:
        skor -= 18
        alasan.append("Suhu sangat dingin. Risiko kedinginan meningkat.")

    elif suhu <= 14:
        skor -= 9
        alasan.append("Suhu dingin. Gunakan jaket dan lapisan pakaian yang cukup.")

    if kelembapan >= 92:
        skor -= 8
        alasan.append("Kelembapan tinggi. Kabut dan rasa gerah/dingin lembap bisa muncul.")

    if awan >= 85:
        skor -= 6
        alasan.append("Tutupan awan tinggi. Pemandangan dan sunrise bisa kurang jelas.")

    if kategori == "Trail Run":
        if angin >= 24:
            skor -= 8
            alasan.append("Untuk trail run, angin dan jalur basah bisa mengganggu keseimbangan.")
        if peluang_hujan >= 40:
            skor -= 8
            alasan.append("Untuk trail run, peluang hujan sedang sudah perlu diwaspadai.")

    if kategori == "Camping":
        if peluang_hujan >= 40:
            skor -= 10
            alasan.append("Untuk camping, hujan membuat tenda dan logistik perlu perlindungan ekstra.")
        if suhu <= 14:
            skor -= 8
            alasan.append("Untuk camping, suhu dingin malam hari perlu sleeping bag yang memadai.")

    if kategori == "Foto Sunrise":
        if awan >= 75:
            skor -= 14
            alasan.append("Untuk foto sunrise, awan tebal bisa menutup cahaya matahari.")
        if peluang_hujan >= 35:
            skor -= 10
            alasan.append("Untuk foto sunrise, peluang hujan bisa mengganggu visibilitas.")

    if kategori == "Pendakian Pemula":
        if peluang_hujan >= 35:
            skor -= 12
            alasan.append("Untuk pemula, jalur basah lebih berisiko.")
        if angin >= 24:
            skor -= 10
            alasan.append("Untuk pemula, angin cukup kencang bisa membuat perjalanan kurang aman.")

    skor = max(0, min(100, int(round(skor))))

    if skor >= 75:
        status = "Aman Terbatas"
        kelas = "safe"
    elif skor >= 50:
        status = "Waspada"
        kelas = "warning"
    else:
        status = "Sebaiknya Ditunda"
        kelas = "danger"

    if not alasan:
        alasan.append("Kondisi utama cukup baik, tetapi tetap cek informasi resmi sebelum berangkat.")

    return skor, status, kelas, alasan

def rekomendasi_perlengkapan(row, kategori):
    items = []

    dasar = [
        "Air minum yang cukup",
        "Makanan ringan berenergi",
        "P3K pribadi",
        "Headlamp atau senter",
        "Power bank",
        "Jas hujan atau ponco",
        "Kantong sampah pribadi"
    ]

    tracking = [
        "Sepatu hiking dengan grip kuat",
        "Tracking pole jika jalur panjang",
        "Jaket hangat",
        "Sarung tangan",
        "Buff atau penutup leher"
    ]

    trail_run = [
        "Sepatu trail run",
        "Hydration vest atau botol ringan",
        "Peluit darurat",
        "Baju cepat kering",
        "GPS atau aplikasi peta offline"
    ]

    camping = [
        "Tenda tahan hujan",
        "Flysheet tambahan",
        "Sleeping bag",
        "Matras",
        "Kompor portable",
        "Dry bag untuk pakaian dan elektronik"
    ]

    sunrise = [
        "Jaket tebal",
        "Tripod ringan",
        "Kain pembersih lensa",
        "Sarung tangan",
        "Lampu kepala"
    ]

    pemula = [
        "Sepatu nyaman dan tidak licin",
        "Jaket hangat",
        "Obat pribadi",
        "Bekal cukup",
        "Jangan mendaki sendirian"
    ]

    items.extend(dasar)

    if kategori == "Tracking / Hiking":
        items.extend(tracking)
    elif kategori == "Trail Run":
        items.extend(trail_run)
    elif kategori == "Camping":
        items.extend(camping)
    elif kategori == "Foto Sunrise":
        items.extend(sunrise)
    elif kategori == "Pendakian Pemula":
        items.extend(pemula)

    cuaca_utama = str(row["cuaca_utama"]).lower()

    if "rain" in cuaca_utama or "drizzle" in cuaca_utama or row["peluang_hujan"] >= 45:
        items.extend([
            "Cover bag",
            "Plastik pelindung barang",
            "Baju ganti kering",
            "Celana cepat kering"
        ])

    if row["suhu"] <= 14:
        items.extend([
            "Jaket tebal",
            "Baselayer",
            "Kupluk",
            "Kaos kaki cadangan"
        ])

    if row["angin_kmh"] >= 28:
        items.extend([
            "Windbreaker",
            "Pastikan tenda dan flysheet terikat kuat"
        ])

    hasil_unik = []
    for item in items:
        if item not in hasil_unik:
            hasil_unik.append(item)

    return hasil_unik

def buat_ringkasan(row):
    return (
        f"Pada jam {row['jam']}, cuaca diperkirakan {row['cuaca'].lower()}, "
        f"suhu sekitar {row['suhu']:.1f}°C, terasa seperti {row['terasa']:.1f}°C, "
        f"peluang hujan {row['peluang_hujan']:.0f}%, dan angin {row['angin_kmh']:.1f} km/jam."
    )

def cari_waktu_terbaik(data_hari, kategori):
    if data_hari.empty:
        return None

    temp = data_hari.copy()
    temp["skor"] = temp.apply(lambda row: hitung_skor(row, kategori)[0], axis=1)
    return temp.sort_values(["skor", "waktu"], ascending=[False, True]).iloc[0]

def render_status_box(kelas, teks):
    st.markdown(f"<div class='{kelas}-box'>{teks}</div>", unsafe_allow_html=True)

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

with st.sidebar:
    st.subheader("Pengaturan Pencarian")

    gunung = st.selectbox(
        "Pilih gunung",
        list(GUNUNG_DATA.keys())
    )

    today = date.today()
    max_date = today + timedelta(days=5)

    tanggal = st.date_input(
        "Pilih tanggal",
        value=today,
        min_value=today,
        max_value=max_date,
        format="YYYY/MM/DD",
        help="Tanggal hanya tersedia dari hari ini sampai 5 hari ke depan."
    )

    jam = st.slider(
        "Pilih jam untuk start aktivitas",
        min_value=0,
        max_value=23,
        value=7,
        step=1
    )

    kategori = st.selectbox(
        "Pilih kategori aktivitas",
        KATEGORI_AKTIVITAS
    )

    cari = st.button("Cari Prediksi", use_container_width=True)

    st.caption(
        f"Data tersedia dari {today.strftime('%Y/%m/%d')} sampai "
        f"{max_date.strftime('%Y/%m/%d')} dengan jeda prakiraan sekitar 3 jam."
    )

# Tampilan awal: hero hijau dengan teks.
# Setelah tombol Cari Prediksi ditekan: foto gunung saja tanpa teks.
if cari:
    gunung_hero = gunung
elif "hasil" in st.session_state:
    gunung_hero = st.session_state.hasil["gunung"]
else:
    gunung_hero = None

if gunung_hero:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    nama_file_gambar = f"{gunung_hero.lower()}.jpg"
    path_gambar = os.path.join(base_dir, "images", nama_file_gambar)
    gambar_base64 = gambar_ke_base64(path_gambar)

    if gambar_base64:
        st.markdown(
            f"""
            <div class="hero-card" style="
                min-height: 310px;
                padding: 0;
                background-image: url('data:image/jpeg;base64,{gambar_base64}');
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
            "></div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            """
            <div class="hero-card" style="min-height: 310px; padding: 0;"></div>
            """,
            unsafe_allow_html=True
        )
        st.warning(f"Gambar {gunung_hero} tidak ditemukan di folder images.")
else:
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-kicker">Sistem Prediksi Cuaca Pendakian</div>
            <div class="hero-title">Prediksi Cuaca Gunung Indonesia</div>
            <div class="hero-desc">
                Aplikasi ini membantu memperkirakan kondisi cuaca gunung, menilai tingkat keamanan aktivitas,
                memberi rekomendasi perlengkapan, dan menampilkan prakiraan per jam agar rencana pendakian lebih siap.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

if not API_KEY:
    st.error("API key belum ditemukan. Buat file .streamlit/secrets.toml lalu isi OPENWEATHER_API_KEY.")
    st.stop()

profil = GUNUNG_DATA[gunung]

if cari:
    try:
        data_api = ambil_cuaca(profil["lat"], profil["lon"], API_KEY)
        df = ubah_ke_dataframe(data_api)
        hasil, data_hari = pilih_prakiraan_terdekat(df, tanggal, jam)

        if hasil is None:
            st.error("Data cuaca tidak tersedia untuk tanggal tersebut.")
            st.stop()

        skor, status, kelas, alasan = hitung_skor(hasil, kategori)
        perlengkapan = rekomendasi_perlengkapan(hasil, kategori)
        waktu_terbaik = cari_waktu_terbaik(data_hari, kategori)

        st.session_state.hasil = {
            "gunung": gunung,
            "tanggal": tanggal,
            "jam": jam,
            "kategori": kategori,
            "profil": profil,
            "df": df,
            "data_hari": data_hari,
            "hasil": hasil,
            "skor": skor,
            "status": status,
            "kelas": kelas,
            "alasan": alasan,
            "perlengkapan": perlengkapan,
            "waktu_terbaik": waktu_terbaik
        }

        st.session_state.riwayat.insert(0, {
            "Waktu Cek": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Gunung": gunung,
            "Tanggal": str(tanggal),
            "Jam Dipilih": f"{jam:02d}:00",
            "Aktivitas": kategori,
            "Status": status,
            "Skor": skor,
            "Cuaca": hasil["cuaca"],
            "Suhu": round(float(hasil["suhu"]), 1),
            "Peluang Hujan": round(float(hasil["peluang_hujan"]), 0),
            "Angin km/jam": round(float(hasil["angin_kmh"]), 1)
        })

    except Exception as e:
        st.error(str(e))
        st.stop()

if "hasil" not in st.session_state:
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>Lebih Akurat</h3>
            <p>Menggunakan koordinat gunung, bukan hanya nama kota, sehingga lokasi prakiraan lebih dekat ke area pendakian.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>Lebih Aman</h3>
            <p>Aplikasi memberi skor berdasarkan hujan, angin, suhu, awan, dan jenis aktivitas yang dipilih.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="info-card">
            <h3>Lebih Siap</h3>
            <p>Tersedia checklist perlengkapan, grafik cuaca, prakiraan per jam, dan riwayat pencarian.</p>
        </div>
        """, unsafe_allow_html=True)

    st.info("Pilih gunung, tanggal, jam, dan kategori aktivitas dari sidebar, lalu tekan tombol Cari Prediksi.")
    st.stop()

hasil_state = st.session_state.hasil

gunung = hasil_state["gunung"]
profil = hasil_state["profil"]
hasil = hasil_state["hasil"]
data_hari = hasil_state["data_hari"]
df = hasil_state["df"]
skor = hasil_state["skor"]
status = hasil_state["status"]
kelas = hasil_state["kelas"]
alasan = hasil_state["alasan"]
perlengkapan = hasil_state["perlengkapan"]
waktu_terbaik = hasil_state["waktu_terbaik"]
kategori = hasil_state["kategori"]

st.markdown(
    f"""
    <div class="status-badge {kelas}">
        {status} · Skor {skor}/100
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric("Suhu", f"{hasil['suhu']:.1f}°C")

with m2:
    st.metric("Terasa Seperti", f"{hasil['terasa']:.1f}°C")

with m3:
    st.metric("Peluang Hujan", f"{hasil['peluang_hujan']:.0f}%")

with m4:
    st.metric("Angin", f"{hasil['angin_kmh']:.1f} km/jam")

st.progress(skor / 100)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Ringkasan",
    "Prakiraan Per Jam",
    "Grafik Cuaca",
    "Checklist",
    "Riwayat"
])

with tab1:
    left, right = st.columns([1.25, 1])

    with left:
        st.subheader(f"{gunung}")

        st.markdown(f"""
        <div class="info-card">
            <h3>Ringkasan Kondisi</h3>
            <p>{buat_ringkasan(hasil)}</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        if kelas == "safe":
            render_status_box("safe", "Kondisi relatif baik, tetapi tetap cek informasi resmi, kondisi jalur, dan arahan petugas sebelum berangkat.")
        elif kelas == "warning":
            render_status_box("warning", "Kondisi perlu diwaspadai. Pendakian masih mungkin dilakukan jika persiapan matang dan kondisi lapangan mendukung.")
        else:
            render_status_box("danger", "Kondisi berisiko. Sebaiknya tunda aktivitas, terutama jika hujan, angin kencang, atau petir muncul.")

        st.write("")
        st.subheader("Alasan Penilaian")

        for item in alasan:
            st.write(f"- {item}")

    with right:
        st.subheader("Profil Gunung")

        st.markdown(f"""
        <div class="info-card">
            <h3>{gunung}</h3>
            <p><b>Lokasi:</b> {profil['lokasi']}</p>
            <p><b>Ketinggian:</b> {profil['tinggi']} mdpl</p>
            <p><b>Level:</b> {profil['level']}</p>
            <p><b>Basecamp umum:</b> {profil['basecamp']}</p>
            <p><b>Catatan:</b> {profil['catatan']}</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        if waktu_terbaik is not None:
            st.markdown(f"""
            <div class="info-card">
                <h3>Waktu Terbaik di Tanggal Ini</h3>
                <p><b>Jam:</b> {waktu_terbaik['jam']}</p>
                <p><b>Cuaca:</b> {waktu_terbaik['cuaca']}</p>
                <p><b>Skor:</b> {int(waktu_terbaik['skor'])}/100</p>
                <p><b>Suhu:</b> {waktu_terbaik['suhu']:.1f}°C</p>
                <p><b>Peluang hujan:</b> {waktu_terbaik['peluang_hujan']:.0f}%</p>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    st.subheader("Prakiraan Per Jam pada Tanggal Dipilih")

    tabel = data_hari[[
        "jam", "cuaca", "suhu", "terasa", "kelembapan",
        "angin_kmh", "peluang_hujan", "curah_hujan", "awan"
    ]].copy()

    tabel.columns = [
        "Jam", "Cuaca", "Suhu °C", "Terasa °C", "Kelembapan %",
        "Angin km/jam", "Peluang Hujan %", "Curah Hujan mm", "Awan %"
    ]

    st.dataframe(tabel, use_container_width=True, hide_index=True)

    csv_harian = tabel.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Prakiraan Harian CSV",
        data=csv_harian,
        file_name=f"prakiraan_{gunung.lower().replace(' ', '_')}_{hasil_state['tanggal']}.csv",
        mime="text/csv",
        use_container_width=True
    )

with tab3:
    st.subheader("Grafik Suhu")
    grafik_suhu = data_hari[["jam", "suhu", "terasa"]].copy()
    grafik_suhu.columns = ["Jam", "Suhu", "Terasa Seperti"]
    st.line_chart(grafik_suhu.set_index("Jam"))

    st.subheader("Grafik Peluang Hujan")
    grafik_hujan = data_hari[["jam", "peluang_hujan", "curah_hujan"]].copy()
    grafik_hujan.columns = ["Jam", "Peluang Hujan", "Curah Hujan"]
    st.line_chart(grafik_hujan.set_index("Jam"))

    st.subheader("Grafik Angin dan Awan")
    grafik_angin = data_hari[["jam", "angin_kmh", "awan"]].copy()
    grafik_angin.columns = ["Jam", "Angin", "Awan"]
    st.line_chart(grafik_angin.set_index("Jam"))

with tab4:
    st.subheader("Checklist Perlengkapan")

    st.write(f"Rekomendasi untuk aktivitas: **{kategori}**")

    cols = st.columns(2)
    tengah = (len(perlengkapan) + 1) // 2

    with cols[0]:
        for item in perlengkapan[:tengah]:
            st.checkbox(item, value=False)

    with cols[1]:
        for item in perlengkapan[tengah:]:
            st.checkbox(item, value=False)

    st.write("")
    st.subheader("Catatan Keselamatan")

    st.write("- Cek informasi resmi pengelola gunung sebelum berangkat.")
    st.write("- Jangan memaksakan pendakian saat hujan deras, petir, atau angin sangat kencang.")
    st.write("- Beri tahu keluarga atau teman tentang rencana jalur dan estimasi pulang.")
    st.write("- Bawa turun sampah pribadi.")
    st.write("- Prediksi cuaca adalah bantuan awal, bukan jaminan kondisi lapangan.")

with tab5:
    st.subheader("Riwayat Pencarian")

    if st.session_state.riwayat:
        df_riwayat = pd.DataFrame(st.session_state.riwayat)
        st.dataframe(df_riwayat, use_container_width=True, hide_index=True)

        csv_riwayat = df_riwayat.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Riwayat CSV",
            data=csv_riwayat,
            file_name="riwayat_prediksi_cuaca_gunung.csv",
            mime="text/csv",
            use_container_width=True
        )

        if st.button("Hapus Riwayat", use_container_width=True):
            st.session_state.riwayat = []
            st.rerun()
    else:
        st.info("Belum ada riwayat pencarian.")
