from datetime import date
from pathlib import Path
from textwrap import dedent
from build_mdx_docs import build_mdx_docs
build_mdx_docs()
import json
import re

# Konfigurasi Dasar Website
SITE_NAME = "FASTSONG"
SITE_URL = "https://fastsong.eu.org"
DOMAIN = "fastsong.eu.org"
ADSENSE_CLIENT = "ca-pub-9308517202792186"
OUTPUT_DIR = Path("dist")
DATA_DIR_REL = "data"

# Kategori Artikel Makro & Global beserta jumlah target item
CATEGORIES_MACRO = {
    "instrumental-music": 710,
    "vocal-songs": 528,
    "short-cues-intros": 627,
    "loops": 1460,
    "sound-effects": 314,
    "alert": 166,
    "ambience-background": 501,
    "click-pop-bell": 247,
    "clock-timer-counter": 113,
    "comedy-funny": 155,
    "hit-explosion-impact": 463,
    "household": 557,
    "nature-animal": 459,
    "people-human": 832,
    "sci-fi-artificial": 481,
    "swoosh-rise": 323,
    "technology-tools": 464,
}

# Jumlah artikel yang di-generate per kategori
ARTICLES_PER_CATEGORY = 3

# Target perkiraan jumlah kata per artikel (~3000 kata)
TARGET_ARTICLE_WORDS = 3000

# Topik & profil spesifik per slug kategori agar isi artikel selalu relevan dengan judul & kategori
CATEGORY_PROFILES: dict[str, dict[str, list[str] | str]] = {
    "instrumental-music": {
        "label": "Instrumental Music",
        "topics": [
            "Menyusun Latar Musik Instrumental Tanpa Vokal untuk Narasi Video",
            "Memilih Tempo dan Progression Akor Instrumental Sesuai Emosi Adegan",
            "Mengatur Dinamika Instrumen Akustik dan Synth agar Tidak Menutup Dialog",
        ],
        "scenarios": [
            "dokumenter perjalanan dan kisah manusia berdurasi panjang",
            "video tutorial dan penjelasan produk dengan voice-over dominan",
            "montase sinematik dan cuplikan rilis visual",
        ],
        "deliverables": [
            "trek WAV 24-bit 48 kHz beserta versi edit pendek 30 dan 60 detik",
            "stem terpisah untuk melodi utama, ritme perkusi, dan pad atmosferik",
            "versi loop atau fade-out bersih untuk transisi antar-babak",
        ],
        "pitfalls": [
            "melodi gitar atau piano yang terlalu ramai saat narator berbicara",
            "perubahan tempo mendadak yang merusak ritme pemotongan gambar",
            "kelebihan frekuensi mid-range yang membuat telinga cepat lelah",
        ],
    },
    "vocal-songs": {
        "label": "Vocal Songs",
        "topics": [
            "Mengintegrasikan Lagu Vokal ke dalam Alur Cerita Tanpa Mengganggu Lirik",
            "Menyesuaikan Nuansa Vokal dan Karakter Suara dengan Tema Konten",
            "Menata Intro, Verse, dan Chorus Lagu Vokal untuk Opening maupun Outro",
        ],
        "scenarios": [
            "video pembuka kampanye dan cerita brand emosional",
            "rekap momen tahunan dan kompilasi sorotan visual",
            "konten hiburan dan perjalanan dengan tema lirik yang selaras",
        ],
        "deliverables": [
            "master vokal penuh serta versi instrumental atau minus-one sebagai cadangan",
            "potongan chorus berenergi tinggi untuk hook awal video",
            "transisi fade lembut menjelang segmen dialog atau wawancara",
        ],
        "pitfalls": [
            "lirik vokal yang saling berebut perhatian dengan kalimat voice-over",
            "sibilance atau vokal tajam yang terdengar menusuk di speaker kecil",
            "suasana lagu yang bertentangan dengan nada cerita pada adegan serius",
        ],
    },
    "short-cues-intros": {
        "label": "Short Cues & Intros",
        "topics": [
            "Merancang Intro dan Bumper Singkat yang Kuat dalam 3 hingga 8 Detik",
            "Menggunakan Short Cue untuk Menandai Pergantian Segmen dan Babak",
            "Menjaga Identitas Suara Brand Lewat Stinger dan Cue Pendek Konsisten",
        ],
        "scenarios": [
            "pembuka episode podcast dan tayangan rutin mingguan",
            "transisi antar-segmen pada video edukasi dan ulasan",
            "identitas pembuka channel dan tayangan live stream",
        ],
        "deliverables": [
            "cue berdurasi 2, 5, dan 8 detik dengan ekor reverb yang terkendali",
            "versi tanpa ekor panjang agar mudah dipotong rapat di timeline",
            "variasi intensitas ringan dan penuh untuk segmen berbeda",
        ],
        "pitfalls": [
            "intro terlalu panjang sehingga penonton melewatkan inti pembahasan",
            "ekor gema yang terpotong kasar saat klip digeser di editor",
            "lonjakan volume ekstrem dibanding isi utama video",
        ],
    },
    "loops": {
        "label": "Loops",
        "topics": [
            "Membangun Loop Audio Mulus Tanpa Klik atau Loncatan Fase di Titik Sambung",
            "Menggunakan Loop Berulang untuk Menjaga Fokus pada Konten Durasi Panjang",
            "Memvariasikan Lapisan Loop Agar Tidak Terdengar Monoton bagi Pendengar",
        ],
        "scenarios": [
            "sesi belajar, kerja fokus, dan latar ruang presentasi",
            "siaran langsung, layar tunggu, dan latar menu interaktif",
            "urutan adegan berulang pada video pendek dan prototipe",
        ],
        "deliverables": [
            "file loop berdurasi tepat 2, 4, atau 8 bar dengan zero-crossing rapi",
            "variasi loop tipis (hanya ritme atau pad) untuk transisi halus",
            "catatan BPM dan nada dasar agar mudah dipadukan dengan aset lain",
        ],
        "pitfalls": [
            "klik kecil di titik akhir-awal akibat pemotongan tidak sejajar gelombang",
            "pola melodi yang terlalu mudah ditebak hingga membosankan dalam 1 menit",
            "pergeseran beat akibat salah sinkronisasi BPM antar-potongan",
        ],
    },
    "sound-effects": {
        "label": "Sound Effects",
        "topics": [
            "Menempatkan Sound Effects Secara Presisi untuk Memperkuat Aksi Visual",
            "Menyeimbangkan Realism dan Stilasi Efek Suara Sesuai Gaya Produksi",
            "Menghindari Penumpukan Efek Suara Berlebihan pada Satu Adegan",
        ],
        "scenarios": [
            "animasi gerak, demonstrasi antarmuka, dan video penjelasan visual",
            "adegan aksi, interaksi objek, dan pergerakan kamera cepat",
            "desain suara konten pendek dan media interaktif",
        ],
        "deliverables": [
            "kumpulan efek suara kering (dry) dan beruang (wet) beresolusi tinggi",
            "beberapa variasi pukulan atau gerakan serupa agar tidak terdengar kloning",
            "potongan pre-transient yang pas untuk sinkronisasi frame visual",
        ],
        "pitfalls": [
            "menaruh terlalu banyak efek pada setiap gerakan kecil hingga terasa bising",
            "keterlambatan beberapa frame antara visual dan puncak efek suara",
            "menggunakan efek kartun pada proyek dokumenter realistis atau sebaliknya",
        ],
    },
    "alert": {
        "label": "Alert",
        "topics": [
            "Memilih Suara Alert yang Jelas dan Informatif Tanpa Mengagetkan Pendengar",
            "Membedakan Tingkat Urgensi Notifikasi dan Alert dalam Antarmuka",
            "Mengatur Durasi dan Frekuensi Alert agar Tetap Nyaman Digunakan",
        ],
        "scenarios": [
            "notifikasi aplikasi, peringatan sistem, dan tanda pesan masuk",
            "alert siaran langsung, penanda waktu, dan indikator status",
            "prototipe produk digital dan pengalaman pengguna interaktif",
        ],
        "deliverables": [
            "varian alert lembut (informasi), netral (konfirmasi), dan tegas (peringatan)",
            "durasi singkat di bawah 1,5 detik dengan pelepasan suara yang bersih",
            "versi ramah pendengaran yang tidak menusuk di frekuensi tinggi",
        ],
        "pitfalls": [
            "suara alarm melengking yang memicu stres saat sering berbunyi",
            "alert terlalu pelan sehingga terlewat saat ada suara latar",
            "menggunakan bunyi yang sama untuk peringatan kritis dan info biasa",
        ],
    },
    "ambience-background": {
        "label": "Ambience & Background",
        "topics": [
            "Menciptakan Ruang dan Suasana Latar yang Alami dengan Ambience",
            "Menjaga Konsistensi Room Tone antar-Potongan Dialog dan Wawancara",
            "Memadukan Ambience Lingkungan dengan Musik Latar Secara Seimbang",
        ],
        "scenarios": [
            "adegan luar ruang, kafe, kota, hutan, dan ruang dalam bangunan",
            "penambalan jeda hening pada rekaman suara wawancara dan podcast",
            "latar suasana tenang untuk narasi reflektif dan dokumenter",
        ],
        "deliverables": [
            "rekaman suasana berdurasi panjang (30–60 detik+) dengan transisi halus",
            "room tone bersih untuk mengisi celah pemotongan audio vokal",
            "lapisan suasana dengan elemen puncak terpisah agar mudah dikontrol",
        ],
        "pitfalls": [
            "suara burung atau mobil yang muncul tiba-tiba tepat di tengah kata kunci",
            "perbedaan room tone mencolok saat pindah dari satu klip ke klip lain",
            "ambience terlalu tebal sehingga mengaburkan kejelasan konsonan suara",
        ],
    },
    "click-pop-bell": {
        "label": "Click, Pop & Bell",
        "topics": [
            "Menggunakan Click, Pop, dan Bell untuk Respons UI dan Penanda Halus",
            "Menyelaraskan Karakter Tiktik, Gelembung, dan Lonceng dengan Tone Visual",
            "Mengontrol Transient Cepat agar Tidak Menyebabkan Clipping Digital",
        ],
        "scenarios": [
            "interaksi tombol, pilihan menu, dan umpan balik sentuh UI",
            "penanda poin daftar, hitungan positif, dan transisi ringan",
            "video explainer aplikasi dan animasi gerak minimalis",
        ],
        "deliverables": [
            "paket micro-sound berdurasi 50–400 ms dengan puncak level terkontrol",
            "variasi nada naik dan turun untuk aksi membuka atau menutup elemen",
            "lonceng atau bell dengan resonansi bersih tanpa dengung berlebih",
        ],
        "pitfalls": [
            "transient sangat tajam yang melampaui batas puncak saat diputar keras",
            "bunyi pop atau click yang terlalu sering dipakai pada setiap perpindahan",
            "resonansi bell yang bertabrakan dengan musik latar di nada berdekatan",
        ],
    },
    "clock-timer-counter": {
        "label": "Clock, Timer & Counter",
        "topics": [
            "Mengatur Ritme Detik, Timer, dan Counter untuk Membangun Fokus atau Tegangan",
            "Menyelaraskan Bunyi Jam dan Hitung Mundur dengan Durasi Segmen Visual",
            "Menghindari Kejenuhan Suara Detik pada Tayangan Berdurasi Panjang",
        ],
        "scenarios": [
            "segmen hitung mundur, kuis, tantangan waktu, dan sesi fokus",
            "penanda waktu pada video produktivitas, olahraga, atau eksperimen",
            "transisi adegan bertempo terukur dan penghitungan progres",
        ],
        "deliverables": [
            "ketukan detik presisi per interval waktu serta tanda akhir hitungan",
            "variasi tempo lambat, sedang, dan cepat sesuai tingkat ketegangan",
            "versi tanpa aksen berlebih agar mudah dipadukan dengan musik",
        ],
        "pitfalls": [
            "ketukan jam yang tidak sinkron dengan hitungan waktu di layar",
            "bunyi tick yang terlalu nyaring selama beberapa menit berturut-turut",
            "bunyi akhir timer yang terlalu mengejutkan dibanding suasana adegan",
        ],
    },
    "comedy-funny": {
        "label": "Comedy & Funny",
        "topics": [
            "Mengatur Timing Komedi dengan Efek Suara Lucu yang Tepat Sasaran",
            "Menghindari Klise Berlebihan agar Humor Tetap Segar dan Kontekstual",
            "Menyeimbangkan Punchline Visual dan Aksen Audio Komedi",
        ],
        "scenarios": [
            "sketsa pendek, reaksi spontan, dan konten hiburan ringan",
            "momen canggung, kesalahan lucu, dan kejutan tak terduga di video",
            "komentar satiris dan editing ritmis berenergi ceria",
        ],
        "deliverables": [
            "aksen reaksi singkat, boing/slide komedi, dan penanda punchline",
            "variasi ekspresi ringan hingga ekspresif sesuai gaya humor kreator",
            "file bersih tanpa latar suara bawaan agar mudah ditempatkan di timeline",
        ],
        "pitfalls": [
            "memasukkan efek lucu di setiap kalimat hingga mengurangi makna humornya",
            "timing efek yang terlambat setengah detik sehingga punchline kehilangan dampak",
            "volume efek komedi yang jauh lebih keras daripada dialog utama",
        ],
    },
    "hit-explosion-impact": {
        "label": "Hit, Explosion & Impact",
        "topics": [
            "Membangun Dampak Kuat dengan Hit, Explosion, dan Impact Secara Terukur",
            "Memadukan Sub-Bass, Transient, dan Tail pada Efek Benturan maupun Ledakan",
            "Menjaga Keamanan Speaker dan Headphone Saat Memainkan Impact Keras",
        ],
        "scenarios": [
            "transisi potong keras, reveal judul, dan adegan aksi berenergi tinggi",
            "benturan objek, ledakan dramatis, dan penekanan klimaks visual",
            "trailer, cuplikan sorotan, dan urutan gerakan dinamis",
        ],
        "deliverables": [
            "impact berlapis (sub boom, punch tengah, dan debris/tail) yang terukur",
            "versi terkendali untuk pemutaran di perangkat seluler dan ruang kerja",
            "potongan tepat pada titik puncak benturan agar mudah disinkronkan",
        ],
        "pitfalls": [
            "sub-bass berlebihan yang membuat speaker kecil mendistorsi atau bergetar liar",
            "impact yang terlalu sering dipakai sehingga klimaks utama kehilangan daya",
            "tail ledakan yang terlalu panjang dan menutupi dialog setelahnya",
        ],
    },
    "household": {
        "label": "Household",
        "topics": [
            "Menghadirkan Suasana Rumah Tangga yang Intim Lewat Audio Sehari-Hari",
            "Memilih Suara Dapur, Pintu, Langkah, dan Perabot untuk Realisme Adegan",
            "Membersihkan Kebisingan Tidak Diinginkan pada Rekaman Suara Domestik",
        ],
        "scenarios": [
            "drama kehidupan sehari-hari, vlog pagi, dan cerita keluarga",
            "adegan memasak, membuka pintu, mengetik, atau aktivitas di rumah",
            "audio latar domestik untuk podcast cerita atau teater suara",
        ],
        "deliverables": [
            "efek aktivitas rumah tangga jernih dengan jarak mikrofon yang sesuai",
            "suasana ruang rumah tenang untuk menyatukan dialog dalam ruangan",
            "variasi tindakan (buka-tutup, tuang, ketuk) dengan karakter alami",
        ],
        "pitfalls": [
            "suara piring atau pintu terlalu keras dibanding percakapan karakter",
            "pantulan ruang kosong (boxy) yang terdengar tidak wajar pada adegan dekat",
            "pengulangan satu suara domestik yang sama persis dalam satu adegan",
        ],
    },
    "nature-animal": {
        "label": "Nature & Animal",
        "topics": [
            "Menghidupkan Lanskap Alam dan Satwa Liar dengan Suara yang Autentik",
            "Memilih Suara Angin, Air, Hutan, dan Hewan Sesuai Iklim serta Waktu",
            "Menjaga Keseimbangan Suara Alam agar Menenangkan dan Tidak Mengganggu",
        ],
        "scenarios": [
            "dokumenter alam, perjalanan luar ruang, dan video relaksasi",
            "pembukaan adegan pemandangan, sungai, hujan, atau kehidupan satwa",
            "latar suasana alami pada konten edukasi lingkungan",
        ],
        "deliverables": [
            "rekaman alam berdurasi panjang dengan dinamika perubahan angin atau air",
            "panggilan satwa dan burung terpisah agar bisa diatur intensitasnya",
            "versi halus tanpa puncak suara tajam untuk latar tidur atau fokus",
        ],
        "pitfalls": [
            "suara angin atau air deras yang didominasi noise broadband saat narasi masuk",
            "memadukan suara satwa dari habitat berbeda dalam satu adegan alam",
            "loop pendek pada suara alam yang membuat pola air atau angin terasa palsu",
        ],
    },
    "people-human": {
        "label": "People & Human",
        "topics": [
            "Menambahkan Kehangatan dan Keterlibatan Manusia Lewat Reaksi & Keramaian",
            "Mengatur Volume Keramaian, Tepuk Tangan, dan Ekspresi agar Tetap Wajar",
            "Menjaga Etika dan Kesesuaian Konteks pada Elemen Suara Manusia",
        ],
        "scenarios": [
            "suasana acara, kafe ramai, tepuk tangan, tawa, dan gumaman audiens",
            "reaksi manusia pada konten cerita, presentasi, atau panggung",
            "lapisan kehidupan sosial untuk memperkaya latar adegan",
        ],
        "deliverables": [
            "suasana keramaian berjarak dekat dan jauh sesuai kedalaman adegan",
            "reaksi singkat (tepuk tangan, sorak, helaan) dengan durasi rapi",
            "versi lembut untuk latar belakang tanpa menarik perhatian berlebih",
        ],
        "pitfalls": [
            "keramaian terlalu ramai dan tinggi frekuensinya hingga menabrak suara utama",
            "tawa atau tepuk tangan yang terdengar artifisial atau terpotong mendadak",
            "ketidaksesuaian jumlah orang pada audio dengan tampilan visual di layar",
        ],
    },
    "sci-fi-artificial": {
        "label": "Sci-Fi & Artificial",
        "topics": [
            "Membangun Dunia Futuristik dan Kecerdasan Buatan dengan Suara Sci-Fi",
            "Memadukan Tekstur Sintetis, Pulse, dan Transisi Teknologi Secara Halus",
            "Menjaga Keseimbangan antara Elemen Futuristik dan Keterbacaan Cerita",
        ],
        "scenarios": [
            "konten teknologi masa depan, AI, antarmuka holografik, dan fiksi ilmiah",
            "transisi digital, pemindaian data, dan animasi konsep modern",
            "latar atmosferik futuristik untuk narasi inovasi dan sains",
        ],
        "deliverables": [
            "drone sci-fi, pulse antarmuka, dan transisi sintetis berkarakter bersih",
            "elemen modular yang mudah dipadukan dengan musik elektronik atau ambient",
            "variasi halus untuk UI modern maupun efek dramatis fiksi ilmiah",
        ],
        "pitfalls": [
            "efek futuristik melengking atau berdenyut terlalu keras saat penjelasan teknis",
            "terlalu banyak bunyi laser atau beep pada adegan yang butuh ketenangan",
            "kurangnya transisi masuk-keluar sehingga suara sintetis terasa menempel",
        ],
    },
    "swoosh-rise": {
        "label": "Swoosh & Rise",
        "topics": [
            "Menggunakan Swoosh dan Rise untuk Mendorong Transisi dan Antisipasi",
            "Menyelaraskan Durasi Riser dan Swoosh dengan Kecepatan Gerak Kamera atau Cut",
            "Mengontrol Puncak Riser agar Transisi ke Adegan Berikutnya Terasa Mulus",
        ],
        "scenarios": [
            "perpindahan adegan cepat, geser teks, dan zoom kamera dinamis",
            "build-up menuju pengungkapan informasi penting atau drop visual",
            "penyambung potongan gambar pada video pendek, promosi, dan presentasi",
        ],
        "deliverables": [
            "swoosh pendek (0,3–1,2 detik) serta riser berdurasi 1, 2, dan 4 bar/detik",
            "arah pergerakan kiri-ke-kanan, naik, atau masuk yang jelas karakternya",
            "versi dengan ekor bersih agar mudah di-crossfade ke klip tujuan",
        ],
        "pitfalls": [
            "riser terlalu panjang dan tinggi sehingga membuat penonton lelah sebelum sampai ke inti",
            "swoosh tidak sejajar dengan arah atau kecepatan gerakan visual di layar",
            "puncak riser terlalu keras tepat sebelum dialog dimulai",
        ],
    },
    "technology-tools": {
        "label": "Technology & Tools",
        "topics": [
            "Menghubungkan Panduan Audio dan Kreatif dengan Tools Digital Modern",
            "Membangun Alur Kerja Terstruktur antara Riset, Kurasi, dan Produksi Konten",
            "Mengoptimalkan Struktur Halaman, Metadata, dan Utilitas Web untuk Kreator",
        ],
        "scenarios": [
            "pengelolaan aset kreatif, perencanaan playlist, dan analisis performa",
            "otomatisasi alur kerja konten, pengeditan, dan publikasi web",
            "penggunaan utilitas browser untuk efisiensi produksi harian",
        ],
        "deliverables": [
            "daftar periksa alur kerja dan standar penamaan file yang konsisten",
            "struktur metadata, tautan internal, dan kesiapan halaman web",
            "panduan pemanfaatan tools pendukung sesuai tahap produksi",
        ],
        "pitfalls": [
            "mengganti-ganti tools tanpa standar output yang jelas sehingga file berantakan",
            "mengabaikan performa pemuatan halaman dan struktur navigasi pengguna",
            "tidak mendokumentasikan pengaturan atau hasil analisis untuk iterasi berikutnya",
        ],
    },
}

TOOLS_LIST = [
    "Playlist Generator",
    "Genre Finder",
    "Playlist Analyzer",
    "All Tools",
    "Blog",
    "Music Instruments",
    "Practice Timer",
    "Pitch Pipe",
    "Circle of Fifths",
    "Online Code Editor",
    "QR Code Generator",
    "Color Code Generator",
    "Equalizer & Audio Generator",
    "Keyboard Multi Bahasa",
    "Arabic Calligraphy Tool",
    "QuranClip Studio Live",
    "Postal Code Finder",
    "Interactive Maps Search",
    "SEO Performance Analyzer",
    "Quran Play",
    "WHOIS Lookup",
    "Domain Age Checker",
    "Domain Expiry Checker",
    "DNS Checker",
    "Reverse IP Lookup",
    "Domain to IP",
    "Domain Adsense Eligibility",
    "Domain Price",
    "BIMI Checker & Generator",
    "Image to Text Converter",
    "Runic Translator",
    "Invisible Character",
    "Internet Speed Test",
    "WiFi QR Scanner",
    "Minecraft Color Codes",
]

IMAGE_POOL = [
    "https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1516280440614-37939bbacd81?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1200&q=80",
    "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=1200&q=80",
]


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-")


def clean_text(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def strip_html_to_text(html_fragment: str) -> str:
    stripped = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_fragment, flags=re.S | re.I)
    text_only = re.sub(r"<[^>]+>", " ", stripped)
    return re.sub(r"\s+", " ", text_only).strip()


def count_words_plain(html_fragment: str) -> int:
    return len(re.findall(r"\b\w+\b", strip_html_to_text(html_fragment)))


def write_file(rel_path: str, content: str) -> Path:
    if not content or not content.strip():
        raise ValueError(f"Konten kosong terdeteksi untuk path: {rel_path}")
    target = OUTPUT_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def write_json(rel_path: str, payload: dict | list) -> Path:
    serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    return write_file(rel_path, serialized)


def get_category_label(category_slug: str) -> str:
    profile = CATEGORY_PROFILES.get(category_slug)
    if profile and isinstance(profile.get("label"), str):
        return profile["label"]
    return category_slug.replace("-", " ").title()


def get_header_html(
    title: str,
    description: str,
    keywords: str,
    canonical_url: str,
    og_type: str = "website",
) -> str:
    return dedent(f"""\
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{clean_text(title)} - {SITE_NAME}</title>
        <meta name="description" content="{clean_text(description)}">
        <meta name="keywords" content="{clean_text(keywords)}">
        <link rel="canonical" href="{clean_text(canonical_url)}">

        <!-- Google Verification & AdSense -->
        <meta name="google-site-verification" content="Gw7Z7swUZPrZIYzmklJDBBAZ_T6WcayrdpFYVbQhnEg">
        <meta name="google-site-verification" content="xMW77g3fbb-5Di9z1eZWT9pdaR91IsnYQBhJqbOpMdk">
        <meta name="google-adsense-account" content="{ADSENSE_CLIENT}">
        <script async crossorigin="anonymous" src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}"></script>
        <script async custom-element="amp-ad" src="https://cdn.ampproject.org/v0/amp-ad-0.1.js"></script>

        <!-- Open Graph / Twitter -->
        <meta property="og:title" content="{clean_text(title)} - {SITE_NAME}">
        <meta property="og:description" content="{clean_text(description)}">
        <meta property="og:url" content="{clean_text(canonical_url)}">
        <meta property="og:type" content="{clean_text(og_type)}">
        <meta property="og:image" content="{IMAGE_POOL[0]}">
        <meta name="twitter:card" content="summary_large_image">
        <meta name="twitter:title" content="{clean_text(title)} - {SITE_NAME}">
        <meta name="twitter:description" content="{clean_text(description)}">
        <meta name="twitter:image" content="{IMAGE_POOL[0]}">

        <!-- PWA Manifest -->
        <link rel="manifest" href="/manifest.json">
        <meta name="theme-color" content="#0f172a">

        <!-- JSON-LD Structured Data -->
        <script type="application/ld+json">
        {{
          "@context": "https://schema.org",
          "@type": "WebSite",
          "name": "{SITE_NAME}",
          "url": "{SITE_URL}"
        }}
        </script>
        <link rel="stylesheet" href="/assets/css/style.css">
        <link rel="stylesheet" href="/css/style.css">
    </head>
    <body>
    <div id="google_translate_element" class="gt-hidden-bar"></div>
    """)


def get_navbar_html() -> str:
    category_links = "".join(
        f'<a href="/category/{slug}/index.html">{clean_text(get_category_label(slug))}</a>'
        for slug in list(CATEGORIES_MACRO.keys())[:10]
    )
    return dedent(f"""\
    <header class="site-header">
        <div class="header-inner">
            <div class="brand-area">
                <a href="/" class="brand-link">
                    <span class="brand-badge">♪</span>
                    <span class="brand-name">{SITE_NAME}</span>
                </a>
                <button type="button" class="nav-toggle" id="navToggle" aria-label="Toggle Navigation" aria-expanded="false">☰</button>
            </div>

            <nav class="main-nav" id="mainNav" aria-label="Primary Navigation">
                <ul class="nav-list">
                    <li><a href="/">Home</a></li>
                    <li class="has-dropdown">
                        <button type="button" class="dropdown-btn" aria-expanded="false">Tools ▾</button>
                        <div class="dropdown-menu">
                            <a href="/tools/playlist-generator.html">Playlist Generator</a>
                            <a href="/tools/genre-finder.html">Genre Finder</a>
                            <a href="/tools/playlist-analyzer.html">Playlist Analyzer</a>
                            <a href="/tools/practice-timer.html">Practice Timer</a>
                            <a href="/tools/pitch-pipe.html">Pitch Pipe</a>
                            <a href="/tools/circle-of-fifths.html">Circle of Fifths</a>
                            <a href="/tools/all-tools.html">All Tools</a>
                        </div>
                    </li>
                    <li class="has-dropdown">
                        <button type="button" class="dropdown-btn" aria-expanded="false">Categories ▾</button>
                        <div class="dropdown-menu dropdown-wide">
                            {category_links}
                        </div>
                    </li>
                    <li class="has-dropdown">
                        <button type="button" class="dropdown-btn" aria-expanded="false">Pages ▾</button>
                        <div class="dropdown-menu">
                            <a href="/company/about.html">About Us</a>
                            <a href="/contact.html">Contact Us</a>
                            <a href="/terms.html">Terms of Service</a>
                            <a href="/privacy.html">Privacy Policy</a>
                        </div>
                    </li>
                    <li><a href="/contact.html">Contact</a></li>
                </ul>
            </nav>

            <div class="header-utilities">
                <label for="langSelect" class="sr-only">Translate Language</label>
                <select id="langSelect" class="lang-select" aria-label="Select Language">
                    <option value="en">🌐 English</option>
                    <option value="id">🇮🇩 Indonesia</option>
                    <option value="ru">🇷🇺 Rusia</option>
                    <option value="de">🇪🇺 Eropa (DE)</option>
                    <option value="ja">🇯🇵 Jepang (JP)</option>
                    <option value="ar">🇸🇦 Arab (AR)</option>
                </select>
            </div>
        </div>
    </header>
    <div class="adsense-banner">
        <ins class="adsbygoogle"
             style="display:block"
             data-ad-client="{ADSENSE_CLIENT}"
             data-ad-slot="1234567890"
             data-ad-format="auto"
             data-full-width-responsive="true"></ins>
        <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
    </div>
    """)


def get_contact_form_html(context_label: str = "General Inquiry") -> str:
    return dedent(f"""\
    <section class="contact-box" id="contact-form-section">
        <h3>Contact Form — {clean_text(context_label)}</h3>
        <p>Punya pertanyaan seputar artikel, lisensi audio, kolaborasi, atau masukan fitur? Kirim pesan langsung melalui formulir di bawah ini.</p>
        <form class="contact-form" id="fastsongContactForm">
            <div class="form-row">
                <div class="form-group">
                    <label for="cfName">Nama Lengkap</label>
                    <input type="text" id="cfName" name="name" placeholder="Masukkan nama Anda" required>
                </div>
                <div class="form-group">
                    <label for="cfEmail">Alamat Email</label>
                    <input type="email" id="cfEmail" name="email" placeholder="nama@email.com" required>
                </div>
            </div>
            <div class="form-group">
                <label for="cfTopic">Topik Pesan</label>
                <select id="cfTopic" name="topic">
                    <option value="article-feedback">Masukan &amp; Koreksi Artikel</option>
                    <option value="licensing">Lisensi Musik &amp; Audio</option>
                    <option value="partnership">Kerja Sama &amp; Media</option>
                    <option value="support">Bantuan Teknis &amp; Tools</option>
                </select>
            </div>
            <div class="form-group">
                <label for="cfMessage">Pesan Anda</label>
                <textarea id="cfMessage" name="message" rows="4" placeholder="Tuliskan pertanyaan atau pesan Anda secara jelas..." required></textarea>
            </div>
            <button type="submit" class="btn-primary">Kirim Pesan</button>
            <div class="form-status" id="contactFormStatus" role="status" aria-live="polite"></div>
        </form>
    </section>
    """)


def get_footer_html() -> str:
    return dedent(f"""\
    <footer class="site-footer">
        <div class="footer-grid">
            <div class="footer-col">
                <h3>{SITE_NAME}</h3>
                <p>Platform referensi musik bebas royalti, efek suara, panduan audio mendalam, serta tools kreatif untuk kreator konten, editor video, dan podcaster.</p>
                <p class="footer-meta">Domain: <a href="{SITE_URL}">{DOMAIN}</a></p>
            </div>
            <div class="footer-col">
                <h3>Popular Tools</h3>
                <ul>
                    <li><a href="/tools/playlist-generator.html">Playlist Generator</a></li>
                    <li><a href="/tools/genre-finder.html">Genre Finder</a></li>
                    <li><a href="/tools/playlist-analyzer.html">Playlist Analyzer</a></li>
                    <li><a href="/tools/practice-timer.html">Practice Timer</a></li>
                    <li><a href="/tools/pitch-pipe.html">Pitch Pipe</a></li>
                    <li><a href="/tools/circle-of-fifths.html">Circle of Fifths</a></li>
                </ul>
            </div>
            <div class="footer-col">
                <h3>Categories</h3>
                <ul>
                    <li><a href="/category/instrumental-music/index.html">Instrumental Music</a></li>
                    <li><a href="/category/vocal-songs/index.html">Vocal Songs</a></li>
                    <li><a href="/category/loops/index.html">Loops</a></li>
                    <li><a href="/category/sound-effects/index.html">Sound Effects</a></li>
                    <li><a href="/category/ambience-background/index.html">Ambience &amp; Background</a></li>
                    <li><a href="/category/technology-tools/index.html">Technology &amp; Tools</a></li>
                </ul>
            </div>
            <div class="footer-col">
                <h3>Halaman Wajib &amp; Legal</h3>
                <ul>
                    <li><a href="/">Home</a></li>
                    <li><a href="/company/about.html">About Us</a></li>
                    <li><a href="/contact.html">Contact Us</a></li>
                    <li><a href="/terms.html">Terms of Service</a></li>
                    <li><a href="/privacy.html">Privacy Policy</a></li>
                    <li><a href="/sitemap.xml">Sitemap XML</a></li>
                    <li><a href="/robots.txt">Robots TXT</a></li>
                </ul>
            </div>
        </div>
        <div class="footer-bottom">
            <p>&copy; <a href="{SITE_URL}">{SITE_NAME}</a> - All Rights Reserved - Powered by <a href="https://relmusic.github.io">Relmusic</a></p>
        </div>
    </footer>

    <!-- Google Translate Script -->
    <script>
      function googleTranslateElementInit() {{
        new google.translate.TranslateElement({{
          pageLanguage: 'en',
          includedLanguages: 'en,id,ru,de,ja,ar,es,fr',
          autoDisplay: false
        }}, 'google_translate_element');
      }}
    </script>
    <script src="//translate.google.com/translate_a/element.js?cb=googleTranslateElementInit"></script>
    <script src="/assets/js/site.js"></script>
    <script src="/js/site.js"></script>
    <script src="/js/article.js"></script>
    </body>
    </html>
    """)


def build_long_article_content(
    title: str,
    category_slug: str,
    category_title: str,
    article_index: int,
    target_count: int,
    related_items: list[tuple[str, str, str]],
) -> tuple[str, int, str, list[dict], list[dict]]:
    profile = CATEGORY_PROFILES.get(category_slug, {})
    scenarios = list(profile.get("scenarios") or [
        "video pendek vertikal (Shorts/Reels)",
        "dokumenter edukasi berdurasi panjang",
        "podcast naratif dan wawancara tamu",
    ])
    deliverables = list(profile.get("deliverables") or [
        "master WAV 24-bit 48 kHz untuk ruang sunting",
        "versi MP3 320 kbps untuk pratinjau cepat",
        "potongan audio bersih siap pakai di timeline",
    ])
    pitfalls = list(profile.get("pitfalls") or [
        "benturan frekuensi rendah antara audio latar dan suara narator",
        "perubahan volume mendadak antar-klip yang mengganggu pendengar",
        "pemilihan suara yang tidak selaras dengan suasana adegan",
    ])

    img_hero = IMAGE_POOL[(article_index + len(category_slug)) % len(IMAGE_POOL)]
    img_mid_1 = IMAGE_POOL[(article_index + 1) % len(IMAGE_POOL)]
    img_mid_2 = IMAGE_POOL[(article_index + 2) % len(IMAGE_POOL)]

    pillars = [
        (
            f"Fokus Utama: {title}",
            f"memahami tujuan spesifik {title.lower()} pada kategori {category_title} dan menghubungkannya langsung dengan kebutuhan cerita",
        ),
        (
            f"Kualitas Suara & Keseimbangan pada {category_title}",
            f"mengatur kejelasan, dinamika, dan ruang frekuensi elemen {category_title.lower()} agar tetap nyaman didengar di berbagai perangkat",
        ),
        (
            f"Penempatan di Timeline & Ritme Narasi",
            f"menentukan titik masuk, durasi, dan transisi {title.lower()} agar memperkuat alur tanpa mengalahkan fokus utama konten",
        ),
        (
            f"Kesiapan Aset, Format & Keamanan Publikasi",
            f"menyiapkan format file, variasi durasi, dan kepatuhan penggunaan {category_title.lower()} sebelum dipublikasikan secara luas",
        ),
        (
            f"Evaluasi Hasil & Pengembangan Berkelanjutan",
            f"menguji hasil akhir {title.lower()} pada skenario nyata serta mendokumentasikan praktik yang paling efektif untuk proyek berikutnya",
        ),
    ]

    chapters_html = []
    toc_items = []
    toc_json: list[dict] = []

    for idx, (sec_heading, sec_focus) in enumerate(pillars, start=1):
        sec_id = f"bab-{idx}-{slugify(sec_heading)}"
        toc_items.append(f'<li><a href="#{sec_id}">{clean_text(sec_heading)}</a></li>')
        toc_json.append({"id": sec_id, "title": sec_heading})

        h3_1_id = f"{sec_id}-alur-kerja"
        h3_2_id = f"{sec_id}-praktik-terbaik"
        h4_1_id = f"{sec_id}-checklist"
        h5_1_id = f"{sec_id}-catatan-teknis"
        h6_1_id = f"{sec_id}-ringkasan-singkat"

        scenario = scenarios[(idx + article_index) % len(scenarios)]
        deliverable = deliverables[(idx * 2 + article_index) % len(deliverables)]
        pitfall = pitfalls[(idx + article_index * 2) % len(pitfalls)]

        p_main_1 = (
            f"Artikel <strong>{clean_text(title)}</strong> dalam kategori <strong>{clean_text(category_title)}</strong> "
            f"(slug <code>{clean_text(category_slug)}</code>, edisi ke-{article_index} dari referensi {target_count} item) berfokus pada "
            f"{sec_focus}. Pada konteks {clean_text(scenario)}, keputusan mengenai {clean_text(title.lower())} sebaiknya "
            f"ditentukan sejak tahap perancangan struktur adegan agar suara dan visual saling menguatkan sejak awal."
        )
        p_main_2 = (
            f"Saat menerapkan prinsip <strong>{clean_text(title)}</strong>, perhatikan bagaimana aset dalam kategori "
            f"{clean_text(category_title)} bekerja bersama elemen lain. Ketika target output berupa {clean_text(deliverable)}, "
            f"pemilihan karakter suara yang tepat akan membantu menjaga keterbacaan pesan sekaligus mempertahankan suasana yang diinginkan."
        )
        p_main_3 = (
            f"Pendekatan yang konsisten pada topik {clean_text(title.lower())} membuat proses penyuntingan lebih terukur. "
            f"Alih-alih mencoba-coba tanpa arah, kreator dan editor dapat mengaitkan setiap pilihan {clean_text(category_title.lower())} "
            f"pada fungsi naratif yang jelas di setiap bagian konten."
        )

        elaboration_blocks = [
            (
                f"<p><strong>Penerapan pada {clean_text(scenario.capitalize())}:</strong> Untuk mewujudkan {clean_text(title.lower())}, "
                f"mulailah dengan menguji bagaimana elemen {clean_text(category_title.lower())} masuk dan keluar dari adegan. "
                f"Penyesuaian durasi serta transisi yang halus membantu {sec_focus.lower()} tanpa memotong perhatian audiens.</p>"
            ),
            (
                f"<p><strong>Menyiapkan {clean_text(deliverable.capitalize())}:</strong> Dalam konteks {clean_text(title.lower())}, "
                f"pastikan file yang digunakan memenuhi kebutuhan teknis proyek pada kategori {clean_text(category_title)}. "
                f"Periksa keseimbangan volume dan kejelasan detail suara agar tidak berubah drastis saat dipindahkan ke perangkat lain.</p>"
            ),
            (
                f"<p><strong>Menghindari {clean_text(pitfall.capitalize())}:</strong> Masalah {clean_text(pitfall)} sering muncul "
                f"ketika {clean_text(title.lower())} diterapkan tergesa-gesa tanpa mendengarkan konteks penuhnya. Mengevaluasi hal ini "
                f"sejak tahap seleksi bahan pada kategori {clean_text(category_title)} jauh lebih efektif daripada memperbaikinya di akhir.</p>"
            ),
            (
                f"<p><strong>Penyelarasan Emosi &amp; Kecepatan:</strong> Pada bagian {clean_text(sec_heading.lower())}, sesuaikan "
                f"kepadatan suara {clean_text(category_title.lower())} dengan tempo cerita pada {clean_text(title.lower())}. "
                f"Bagian yang membutuhkan fokus tinggi sebaiknya tidak dibebani lapisan suara yang terlalu padat.</p>"
            ),
            (
                f"<p><strong>Catatan Arsip &amp; Konsistensi:</strong> Simpan ringkasan pilihan suara, pengaturan level, dan alasan "
                f"penggunaan untuk {clean_text(title.lower())} di folder kategori <code>{clean_text(category_slug)}</code> agar "
                f"mudah dirujuk kembali pada produksi berikutnya.</p>"
            ),
        ]

        chapter_block = dedent(f"""\
        <section class="article-chapter">
            <h2 id="{sec_id}">{clean_text(sec_heading)}</h2>
            <p>{p_main_1}</p>
            <p>{p_main_2}</p>
            <p>{p_main_3}</p>

            <h3 id="{h3_1_id}">Langkah Praktis {clean_text(title)}</h3>
            <p>Terapkan {clean_text(title.lower())} pada {clean_text(scenario)} dengan memilih materi {clean_text(category_title.lower())} yang mendukung {clean_text(deliverable)}.</p>
            {''.join(elaboration_blocks[:3])}

            <h3 id="{h3_2_id}">Kontrol Kualitas &amp; Evaluasi</h3>
            <p>Uji hasil {clean_text(title.lower())} secara langsung pada beberapa perangkat dengar dan pastikan kendala {clean_text(pitfall)} sudah diminimalkan.</p>
            {''.join(elaboration_blocks[3:])}

            <h4 id="{h4_1_id}">Checklist Singkat {clean_text(category_title)}</h4>
            <ul>
                <li>Pastikan arah {clean_text(title.lower())} sejalan dengan kebutuhan {clean_text(scenario)}.</li>
                <li>Periksa kejelasan elemen utama saat aset {clean_text(category_title.lower())} aktif.</li>
                <li>Pastikan kelengkapan {clean_text(deliverable)} dan hindari {clean_text(pitfall)}.</li>
            </ul>

            <h5 id="{h5_1_id}">Catatan Teknis</h5>
            <p>Jaga konsistensi level, transisi, dan penamaan file untuk <strong>{clean_text(title)}</strong> di bawah kategori <strong>{clean_text(category_title)}</strong>.</p>

            <h6 id="{h6_1_id}">Ringkasan Bagian</h6>
            <p>Pada bagian <em>{clean_text(sec_heading)}</em>, keberhasilan {clean_text(title.lower())} ditentukan oleh ketepatan konteks, keseimbangan suara, dan keteraturan pengujian.</p>
        </section>
        """)
        chapters_html.append(chapter_block)

    mid_media_html = dedent(f"""\
    <div class="article-gallery">
        <figure class="article-figure">
            <img src="{img_mid_1}" alt="{clean_text(title)} - {clean_text(category_title)}" loading="lazy" onerror="this.src='{IMAGE_POOL[0]}'">
            <figcaption>Ilustrasi alur kerja {clean_text(title)} pada kategori {clean_text(category_title)}.</figcaption>
        </figure>
        <figure class="article-figure">
            <img src="{img_mid_2}" alt="{clean_text(category_title)} - Penerapan Audio" loading="lazy" onerror="this.src='{IMAGE_POOL[1]}'">
            <figcaption>Penyelarasan karakter suara dan struktur konten untuk {clean_text(title)}.</figcaption>
        </figure>
    </div>
    """)

    faq_pairs = [
        (
            f"Bagaimana cara menerapkan {title} secara efektif?",
            f"Sesuaikan {title.lower()} dengan tujuan adegan dan karakter kategori {category_title}, lalu uji langsung pada susunan konten sebelum finalisasi.",
        ),
        (
            f"Kapan aset dalam kategori {category_title} paling tepat digunakan?",
            f"Gunakan elemen {category_title} ketika proyek membutuhkan dukungan suasana, penanda transisi, atau penguatan emosi yang selaras dengan {title.lower()}.",
        ),
        (
            "Bagaimana cara mendengarkan artikel ini secara audio?",
            "Klik tombol Listen di bagian atas artikel untuk memutar pembacaan teks otomatis melalui browser Anda.",
        ),
        (
            "Bagaimana cara menerjemahkan halaman ini ke bahasa lain?",
            "Gunakan pilihan bahasa di pojok kanan atas header (English, Indonesia, Rusia, Eropa, Jepang, Arab) atau widget terjemahan yang tersedia.",
        ),
    ]
    faq_json = [{"question": q, "answer": a} for q, a in faq_pairs]
    faq_html = "".join(
        f'<div class="faq-card"><h4>Q: {clean_text(q)}</h4><p>A: {clean_text(a)}</p></div>'
        for q, a in faq_pairs
    )

    related_cards = "".join(
        dedent(f"""\
        <article class="related-card">
            <span class="badge-cat">{clean_text(rel_cat)}</span>
            <h4><a href="/{clean_text(rel_path)}">{clean_text(rel_title)}</a></h4>
            <p>Baca artikel terkait dalam kategori {clean_text(rel_cat)} di {clean_text(SITE_NAME)}.</p>
        </article>
        """)
        for rel_title, rel_cat, rel_path in related_items
    )

    body_without_wordcount = dedent(f"""\
    <div class="article-layout">
        <main class="article-main">
            <nav class="breadcrumb" aria-label="Breadcrumb">
                <a href="/">Home</a>
                <span>/</span>
                <a href="/category/{category_slug}/index.html">{clean_text(category_title)}</a>
                <span>/</span>
                <span>{clean_text(title)}</span>
            </nav>

            <header class="article-header">
                <div class="article-badges">
                    <span class="pill">{clean_text(category_title)}</span>
                    <span class="pill pill-muted" id="wordCountBadge">~3,000 Words</span>
                    <span class="pill pill-muted">Updated 2026</span>
                </div>
                <h1 id="article-main-title">{clean_text(title)}</h1>
                <p class="article-lead">Pembahasan terstruktur mengenai <strong>{clean_text(title)}</strong> dalam kategori <strong>{clean_text(category_title)}</strong>, mencakup penerapan praktis, persiapan aset, serta pencegahan kendala umum.</p>
            </header>

            <!-- Fitur Listen Artikel -->
            <div class="listen-bar" id="listenBar">
                <div class="listen-info">
                    <strong>🎧 Listen Article</strong>
                    <span id="listenStatus">Siap diputar (Text-to-Speech)</span>
                </div>
                <div class="listen-controls">
                    <button type="button" class="btn-listen" id="btnListenPlay">▶ Listen</button>
                    <button type="button" class="btn-secondary" id="btnListenPause">⏸ Pause</button>
                    <button type="button" class="btn-secondary" id="btnListenStop">⏹ Stop</button>
                    <select id="listenRate" class="rate-select" aria-label="Kecepatan Baca">
                        <option value="0.85">0.85x</option>
                        <option value="1" selected>1.0x</option>
                        <option value="1.15">1.15x</option>
                        <option value="1.3">1.3x</option>
                    </select>
                </div>
            </div>

            <!-- Gambar Utama Artikel -->
            <figure class="article-hero-figure">
                <img src="{img_hero}" alt="{clean_text(title)}" onerror="this.src='{IMAGE_POOL[0]}'">
                <figcaption>{clean_text(title)} — Kategori {clean_text(category_title)}.</figcaption>
            </figure>

            <!-- Daftar Isi (TOC) -->
            <div class="toc-card">
                <h2>Daftar Isi Artikel</h2>
                <ol class="toc-list">
                    {''.join(toc_items)}
                    <li><a href="#faq-section">Pertanyaan Umum (FAQ)</a></li>
                    <li><a href="#related-articles-section">Artikel Terkait</a></li>
                </ol>
            </div>

            <!-- Konten Utama Artikel -->
            <div class="article-content" id="articleReadBody">
                {chapters_html[0]}
                {chapters_html[1]}
                {mid_media_html}
                {chapters_html[2]}
                {chapters_html[3]}
                {chapters_html[4]}
            </div>

            <!-- FAQ -->
            <section class="faq-section" id="faq-section">
                <h2>Pertanyaan Umum (FAQ)</h2>
                <div class="faq-grid">
                    {faq_html}
                </div>
            </section>

            <!-- Artikel Terkait -->
            <section class="related-section" id="related-articles-section">
                <h2>Artikel Terkait</h2>
                <div class="related-grid">
                    {related_cards}
                </div>
            </section>

            <!-- Contact Form di Akhir Artikel -->
            {get_contact_form_html(f"Artikel: {title}")}
        </main>

        <aside class="article-sidebar">
            <div class="sidebar-card">
                <h3>Navigasi Cepat</h3>
                <ul class="sidebar-links">
                    <li><a href="/">Beranda FASTSONG</a></li>
                    <li><a href="/category/{category_slug}/index.html">Kategori {clean_text(category_title)}</a></li>
                    <li><a href="/tools/playlist-generator.html">Playlist Generator</a></li>
                    <li><a href="/tools/genre-finder.html">Genre Finder</a></li>
                    <li><a href="/contact.html">Contact Us</a></li>
                    <li><a href="/privacy.html">Privacy Policy</a></li>
                    <li><a href="/terms.html">Terms of Service</a></li>
                </ul>
            </div>
            <div class="sidebar-card ad-box">
                <span class="ad-label">Sponsored</span>
                <ins class="adsbygoogle"
                     style="display:block"
                     data-ad-client="{ADSENSE_CLIENT}"
                     data-ad-slot="1234567890"
                     data-ad-format="auto"
                     data-full-width-responsive="true"></ins>
                <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
            </div>
        </aside>
    </div>
    """)

    shell_words = count_words_plain(
        get_header_html(title, title, category_title, SITE_URL) + get_navbar_html() + get_footer_html()
    )
    extra_paragraphs = []
    ext_idx = 1
    while (shell_words + count_words_plain(body_without_wordcount + "".join(extra_paragraphs))) < TARGET_ARTICLE_WORDS:
        sc = scenarios[ext_idx % len(scenarios)]
        dl = deliverables[ext_idx % len(deliverables)]
        pf = pitfalls[ext_idx % len(pitfalls)]
        extra_paragraphs.append(
            f"<p><strong>Catatan Penerapan #{ext_idx} ({clean_text(title)} — {clean_text(sc)}):</strong> "
            f"Untuk menjaga kualitas {clean_text(title.lower())} pada kategori {clean_text(category_title)}, "
            f"pastikan kebutuhan {clean_text(dl)} terpenuhi dengan baik. Hindari pula {clean_text(pf)} "
            f"agar hasil akhir tetap jelas, wajar, dan nyaman diikuti oleh audiens.</p>"
        )
        ext_idx += 1

    final_body = body_without_wordcount.replace(
        "</section>\n            </div>",
        f"</section>\n                <section class=\"article-chapter\"><h3>Catatan Penerapan Lanjutan: {clean_text(title)}</h3>{''.join(extra_paragraphs)}</section>\n            </div>",
    )
    actual_words = shell_words + count_words_plain(final_body)
    final_body = final_body.replace("~3,000 Words", f"~{actual_words:,} Words")

    content_match = re.search(
        r'<div class="article-content" id="articleReadBody">(.*?)</div>\s*<!-- FAQ -->',
        final_body,
        flags=re.S,
    )
    article_body_html = content_match.group(1).strip() if content_match else final_body
    article_body_text = strip_html_to_text(article_body_html)

    return final_body, actual_words, article_body_html, article_body_text, toc_json, faq_json


def build_assets_and_manifest() -> None:
    css_content = dedent("""\
    :root {
      --bg: #0f172a;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --text: #1e293b;
      --muted: #64748b;
      --accent: #2563eb;
      --border: #e2e8f0;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      color: var(--text);
      background: var(--surface-alt);
      line-height: 1.65;
    }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
    .gt-hidden-bar { display: none; }
    .sr-only {
      position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0);
    }
    .site-header { background: var(--bg); color: #fff; position: sticky; top: 0; z-index: 50; }
    .header-inner {
      max-width: 1200px; margin: 0 auto; padding: 0.75rem 1rem;
      display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
    }
    .brand-link { display: inline-flex; align-items: center; gap: 0.5rem; color: #fff; font-weight: 700; }
    .brand-badge { background: var(--accent); padding: 0.25rem 0.5rem; border-radius: 6px; }
    .nav-toggle { display: none; background: none; border: 1px solid #334155; color: #fff; padding: 0.35rem 0.6rem; border-radius: 6px; }
    .nav-list { list-style: none; display: flex; gap: 1rem; margin: 0; padding: 0; align-items: center; flex-wrap: wrap; }
    .nav-list a, .dropdown-btn { color: #e2e8f0; background: none; border: none; font: inherit; cursor: pointer; padding: 0.35rem 0.5rem; }
    .has-dropdown { position: relative; }
    .dropdown-menu {
      display: none; position: absolute; top: 100%; left: 0; background: #1e293b;
      min-width: 210px; border-radius: 8px; padding: 0.5rem; box-shadow: 0 10px 25px rgba(0,0,0,0.25);
    }
    .dropdown-menu.dropdown-wide { min-width: 420px; display: none; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.25rem; }
    .has-dropdown.open > .dropdown-menu { display: block; }
    .has-dropdown.open > .dropdown-menu.dropdown-wide { display: grid; }
    .dropdown-menu a { display: block; padding: 0.4rem 0.6rem; border-radius: 6px; }
    .lang-select, .rate-select { padding: 0.35rem 0.6rem; border-radius: 6px; border: 1px solid var(--border); }
    .adsense-banner { max-width: 1200px; margin: 0.75rem auto; padding: 0 1rem; }
    .article-layout {
      max-width: 1200px; margin: 1.5rem auto; padding: 0 1rem;
      display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 2rem; align-items: start;
    }
    .article-main, .page-container {
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem;
    }
    .page-container { max-width: 1100px; margin: 1.5rem auto; }
    .breadcrumb { font-size: 0.9rem; color: var(--muted); display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1rem; }
    .article-badges { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.75rem; }
    .pill { background: #eff6ff; color: var(--accent); padding: 0.25rem 0.7rem; border-radius: 999px; font-size: 0.85rem; font-weight: 600; }
    .pill-muted { background: #f1f5f9; color: var(--muted); }
    .listen-bar {
      display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap;
      background: #f8fafc; border: 1px solid var(--border); padding: 0.85rem 1rem; border-radius: 10px; margin: 1.25rem 0;
    }
    .listen-controls { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
    .btn-listen, .btn-primary { background: var(--accent); color: #fff; border: none; padding: 0.5rem 0.9rem; border-radius: 8px; cursor: pointer; font-weight: 600; }
    .btn-secondary { background: #e2e8f0; color: var(--text); border: none; padding: 0.5rem 0.8rem; border-radius: 8px; cursor: pointer; }
    .article-hero-figure img, .article-gallery img { width: 100%; height: auto; border-radius: 10px; display: block; }
    .article-gallery { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; margin: 1.5rem 0; }
    figure { margin: 1.25rem 0; }
    figcaption { font-size: 0.88rem; color: var(--muted); margin-top: 0.4rem; }
    .toc-card, .sidebar-card, .contact-box {
      background: #f8fafc; border: 1px solid var(--border); border-radius: 10px; padding: 1.25rem; margin: 1.5rem 0;
    }
    .faq-grid, .related-grid, .cards-grid {
      display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem;
    }
    .faq-card, .related-card, .item-card {
      background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 1rem;
    }
    .form-row { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
    .form-group { display: flex; flex-direction: column; gap: 0.35rem; margin-bottom: 0.9rem; }
    .form-group input, .form-group select, .form-group textarea {
      padding: 0.6rem 0.75rem; border: 1px solid #cbd5e1; border-radius: 8px; font: inherit;
    }
    .site-footer { background: var(--bg); color: #cbd5e1; margin-top: 3rem; padding: 2.5rem 1rem 1.5rem; }
    .footer-grid { max-width: 1200px; margin: 0 auto; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1.5rem; }
    .footer-grid h3 { color: #fff; margin-top: 0; font-size: 1rem; }
    .footer-grid ul { list-style: none; padding: 0; margin: 0; }
    .footer-grid li { margin-bottom: 0.4rem; }
    .footer-grid a { color: #93c5fd; }
    .footer-bottom { max-width: 1200px; margin: 2rem auto 0; padding-top: 1rem; border-top: 1px solid #1e293b; text-align: center; font-size: 0.9rem; }
    @media (max-width: 900px) {
      .article-layout, .footer-grid, .form-row, .article-gallery { grid-template-columns: 1fr; }
      .nav-toggle { display: inline-block; }
      .main-nav { display: none; width: 100%; }
      .main-nav.open { display: block; }
      .nav-list { flex-direction: column; align-items: flex-start; }
    }
    """)

    site_js = dedent("""\
    document.addEventListener("DOMContentLoaded", function () {
      const navToggle = document.getElementById("navToggle");
      const mainNav = document.getElementById("mainNav");
      if (navToggle && mainNav) {
        navToggle.addEventListener("click", function () {
          const isOpen = mainNav.classList.toggle("open");
          navToggle.setAttribute("aria-expanded", String(isOpen));
        });
      }

      document.querySelectorAll(".has-dropdown .dropdown-btn").forEach(function (btn) {
        btn.addEventListener("click", function (e) {
          e.stopPropagation();
          const parent = btn.closest(".has-dropdown");
          document.querySelectorAll(".has-dropdown").forEach(function (item) {
            if (item !== parent) item.classList.remove("open");
          });
          const opened = parent.classList.toggle("open");
          btn.setAttribute("aria-expanded", String(opened));
        });
      });

      document.addEventListener("click", function () {
        document.querySelectorAll(".has-dropdown").forEach(function (item) {
          item.classList.remove("open");
        });
      });

      const langSelect = document.getElementById("langSelect");
      if (langSelect) {
        langSelect.addEventListener("change", function () {
          const lang = langSelect.value;
          const gtCombo = document.querySelector(".goog-te-combo");
          if (gtCombo) {
            gtCombo.value = lang;
            gtCombo.dispatchEvent(new Event("change"));
          } else {
            document.cookie = "googtrans=/en/" + lang + ";path=/";
            location.reload();
          }
        });
      }

      const contactForm = document.getElementById("fastsongContactForm");
      const statusBox = document.getElementById("contactFormStatus");
      if (contactForm && statusBox) {
        contactForm.addEventListener("submit", function (e) {
          e.preventDefault();
          statusBox.textContent = "Pesan Anda telah dicatat secara lokal. Untuk balasan langsung, hubungi tim melalui halaman Contact Us.";
          contactForm.reset();
        });
      }
    });
    """)

    article_js = dedent("""\
    document.addEventListener("DOMContentLoaded", function () {
      const playBtn = document.getElementById("btnListenPlay");
      const pauseBtn = document.getElementById("btnListenPause");
      const stopBtn = document.getElementById("btnListenStop");
      const rateSelect = document.getElementById("listenRate");
      const statusEl = document.getElementById("listenStatus");
      const readBody = document.getElementById("articleReadBody");

      if (!playBtn || !readBody || !("speechSynthesis" in window)) {
        if (statusEl) statusEl.textContent = "Browser tidak mendukung Text-to-Speech";
        return;
      }

      function setStatus(msg) {
        if (statusEl) statusEl.textContent = msg;
      }

      playBtn.addEventListener("click", function () {
        if (window.speechSynthesis.paused) {
          window.speechSynthesis.resume();
          setStatus("Melanjutkan pembacaan...");
          return;
        }
        window.speechSynthesis.cancel();
        const text = (readBody.innerText || "").trim();
        if (!text) return;
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = "id-ID";
        utter.rate = rateSelect ? parseFloat(rateSelect.value) : 1.0;
        utter.onstart = function () { setStatus("Sedang memutar artikel..."); };
        utter.onend = function () { setStatus("Selesai diputar"); };
        utter.onerror = function () { setStatus("Gagal memutar audio"); };
        window.speechSynthesis.speak(utter);
      });

      if (pauseBtn) {
        pauseBtn.addEventListener("click", function () {
          if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
            window.speechSynthesis.pause();
            setStatus("Dijeda");
          }
        });
      }

      if (stopBtn) {
        stopBtn.addEventListener("click", function () {
          window.speechSynthesis.cancel();
          setStatus("Dihentikan");
        });
      }
    });
    """)

    manifest = {
        "name": SITE_NAME,
        "short_name": SITE_NAME,
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#0f172a",
        "description": "Musik bebas royalti, efek suara, artikel panduan audio, dan tools kreatif.",
    }

    write_file("css/style.css", css_content)
    write_file("assets/css/style.css", css_content)
    write_file("js/site.js", site_js)
    write_file("assets/js/site.js", site_js)
    write_file("js/article.js", article_js)
    write_file("manifest.json", json.dumps(manifest, indent=2))


def generate_all() -> None:
    build_assets_and_manifest()
    today_str = date.today().isoformat()

    all_articles: list[dict] = []
    category_articles: dict[str, list[dict]] = {slug: [] for slug in CATEGORIES_MACRO}

    # Siapkan daftar artikel per kategori sesuai slug kategori & topik spesifiknya
    for cat_slug, target_count in CATEGORIES_MACRO.items():
        cat_slug_clean = slugify(cat_slug)
        cat_title = get_category_label(cat_slug)
        profile_topics = list(CATEGORY_PROFILES.get(cat_slug, {}).get("topics") or [])

        for idx in range(1, ARTICLES_PER_CATEGORY + 1):
            if idx <= len(profile_topics):
                title = profile_topics[idx - 1]
            else:
                title = f"{cat_title}: Panduan Praktis #{idx}"

            art_slug = slugify(title)
            rel_path = f"article/{cat_slug_clean}/{art_slug}.html"
            entry = {
                "id": f"{cat_slug_clean}-{idx}",
                "title": title,
                "slug": art_slug,
                "category_slug": cat_slug_clean,
                "category_title": cat_title,
                "index": idx,
                "target_count": target_count,
                "rel_path": rel_path,
                "url": f"{SITE_URL}/{rel_path}",
                "updated_at": today_str,
            }
            all_articles.append(entry)
            category_articles[cat_slug].append(entry)

    # Generate setiap file artikel HTML & lengkapi metadata JSON-nya
    for idx, art in enumerate(all_articles):
        cat_slug = art["category_slug"]
        same_cat = [a for a in category_articles[cat_slug] if a["rel_path"] != art["rel_path"]]
        other_cat = [a for a in all_articles if a["category_slug"] != cat_slug]
        pool = same_cat + other_cat

        related: list[tuple[str, str, str]] = []
        related_json: list[dict] = []
        for offset in range(len(pool)):
            rel = pool[(idx + offset) % len(pool)]
            pair = (rel["title"], rel["category_title"], rel["rel_path"])
            if pair not in related:
                related.append(pair)
                related_json.append({
                    "title": rel["title"],
                    "category_slug": rel["category_slug"],
                    "category_title": rel["category_title"],
                    "rel_path": rel["rel_path"],
                    "url": rel["url"],
                })
            if len(related) == 4:
                break

        (
            body_html,
            word_count,
            article_body_html,
            article_body_text,
            toc_json,
            faq_json,
        ) = build_long_article_content(
            title=art["title"],
            category_slug=cat_slug,
            category_title=art["category_title"],
            article_index=art["index"],
            target_count=art["target_count"],
            related_items=related,
        )

        art["word_count"] = word_count
        art["toc"] = toc_json
        art["faq"] = faq_json
        art["related"] = related_json
        art["content_html"] = article_body_html
        art["content_text"] = article_body_text

        page_html = (
            get_header_html(
                title=art["title"],
                description=f"{art['title']} — Panduan kategori {art['category_title']} di {SITE_NAME}.",
                keywords=f"{art['category_title']}, {art['category_slug']}, {art['title']}, {SITE_NAME}",
                canonical_url=art["url"],
                og_type="article",
            )
            + get_navbar_html()
            + body_html
            + get_footer_html()
        )
        write_file(art["rel_path"], page_html)

    # Generate halaman index tiap folder kategori & susun data JSON kategori
    categories_json: list[dict] = []
    for cat_slug, target_count in CATEGORIES_MACRO.items():
        cat_slug_clean = slugify(cat_slug)
        cat_title = get_category_label(cat_slug)
        cat_rel_path = f"category/{cat_slug_clean}/index.html"
        cat_url = f"{SITE_URL}/{cat_rel_path}"

        items_summary = [
            {
                "id": item["id"],
                "title": item["title"],
                "slug": item["slug"],
                "rel_path": item["rel_path"],
                "url": item["url"],
                "word_count": item["word_count"],
            }
            for item in category_articles[cat_slug]
        ]
        categories_json.append({
            "slug": cat_slug_clean,
            "title": cat_title,
            "target_count": target_count,
            "articles_folder": f"article/{cat_slug_clean}",
            "rel_path": cat_rel_path,
            "url": cat_url,
            "articles_count": len(items_summary),
            "articles": items_summary,
        })

        cards = "".join(
            f'<div class="item-card"><h4><a href="/{item["rel_path"]}">{clean_text(item["title"])}</a></h4><p>~{item["word_count"]:,} kata</p></div>'
            for item in category_articles[cat_slug]
        )
        cat_html = (
            get_header_html(
                title=f"Kategori {cat_title}",
                description=f"Kumpulan artikel dan referensi {cat_title} ({target_count} item katalog) di {SITE_NAME}.",
                keywords=f"{cat_title}, {cat_slug_clean}, {SITE_NAME}",
                canonical_url=cat_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <nav class="breadcrumb"><a href="/">Home</a><span>/</span><span>{clean_text(cat_title)}</span></nav>
                <h1>Kategori: {clean_text(cat_title)}</h1>
                <p>Slug folder: <code>article/{clean_text(cat_slug_clean)}/</code> — Target katalog: <strong>{target_count:,}</strong> item.</p>
                <div class="cards-grid">{cards}</div>
                {get_contact_form_html(f"Kategori {cat_title}")}
            </main>
            """)
            + get_footer_html()
        )
        write_file(cat_rel_path, cat_html)

    # Generate halaman tools & susun data JSON tools
    tool_cards_html = []
    tools_json: list[dict] = []
    for tool_name in TOOLS_LIST:
        t_slug = slugify(tool_name)
        t_rel_path = f"tools/{t_slug}.html"
        t_url = f"{SITE_URL}/{t_rel_path}"
        tools_json.append({
            "name": tool_name,
            "slug": t_slug,
            "rel_path": t_rel_path,
            "url": t_url,
        })
        tool_cards_html.append(
            f'<div class="item-card"><h4><a href="/{t_rel_path}">{clean_text(tool_name)}</a></h4><p>Utilitas {clean_text(tool_name)} di {SITE_NAME}.</p></div>'
        )
        single_tool_html = (
            get_header_html(
                title=tool_name,
                description=f"Halaman informasi dan panduan {tool_name} di {SITE_NAME}.",
                keywords=f"{tool_name}, tools, {SITE_NAME}",
                canonical_url=t_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <nav class="breadcrumb"><a href="/">Home</a><span>/</span><a href="/tools/all-tools.html">All Tools</a><span>/</span><span>{clean_text(tool_name)}</span></nav>
                <h1>{clean_text(tool_name)}</h1>
                <p>Bagian dari koleksi utilitas <strong>{SITE_NAME}</strong> untuk mendukung pekerjaan audio, konten, dan web.</p>
                {get_contact_form_html(f"Tool: {tool_name}")}
            </main>
            """)
            + get_footer_html()
        )
        write_file(t_rel_path, single_tool_html)

    # Generate halaman utama (index.html)
    cat_overview_cards = "".join(
        f'<div class="item-card"><h4><a href="/category/{slugify(slug)}/index.html">{clean_text(get_category_label(slug))}</a></h4><p>Folder: <code>article/{clean_text(slugify(slug))}/</code></p><p>Target katalog: {cnt:,} item</p></div>'
        for slug, cnt in CATEGORIES_MACRO.items()
    )
    latest_article_cards = "".join(
        f'<div class="item-card"><span class="pill">{clean_text(a["category_title"])}</span><h4><a href="/{a["rel_path"]}">{clean_text(a["title"])}</a></h4><p>~{a["word_count"]:,} kata</p></div>'
        for a in all_articles[:12]
    )
    index_html = (
        get_header_html(
            title="Beranda",
            description="Referensi musik, efek suara, artikel panduan audio, dan tools kreatif.",
            keywords=f"musik, audio, sound effects, loops, tools, {SITE_NAME}",
            canonical_url=f"{SITE_URL}/",
        )
        + get_navbar_html()
        + dedent(f"""\
        <main class="page-container">
            <h1>{SITE_NAME} — Direktori Artikel &amp; Kategori Audio</h1>
            <p>Total artikel ter-generate: <strong>{len(all_articles)}</strong> artikel di <strong>{len(CATEGORIES_MACRO)}</strong> folder kategori.</p>
            <h2>Artikel Terbaru</h2>
            <div class="cards-grid">{latest_article_cards}</div>
            <h2>Semua Kategori</h2>
            <div class="cards-grid">{cat_overview_cards}</div>
            <h2>Tools Tersedia</h2>
            <div class="cards-grid">{''.join(tool_cards_html)}</div>
            {get_contact_form_html("Beranda FASTSONG")}
        </main>
        """)
        + get_footer_html()
    )
    write_file("index.html", index_html)

    # Generate halaman wajib & legal
    static_pages = {
        "company/about.html": ("About Us", f"Tentang {SITE_NAME} ({DOMAIN}) dan tujuan direktori artikel serta tools kreatif."),
        "contact.html": ("Contact Us", f"Hubungi tim {SITE_NAME} untuk pertanyaan, lisensi, atau masukan."),
        "terms.html": ("Terms of Service", f"Syarat dan ketentuan penggunaan situs {SITE_NAME}."),
        "privacy.html": ("Privacy Policy", f"Kebijakan privasi untuk pengunjung {SITE_NAME}."),
    }
    for rel_path, (p_title, p_desc) in static_pages.items():
        html = (
            get_header_html(p_title, p_desc, f"{p_title}, {SITE_NAME}", f"{SITE_URL}/{rel_path}")
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <h1>{clean_text(p_title)}</h1>
                <p>{clean_text(p_desc)}</p>
                {get_contact_form_html(p_title)}
            </main>
            """)
            + get_footer_html()
        )
        write_file(rel_path, html)

    # Tulis file JSON terstruktur di dist/data/
    write_json(
        f"{DATA_DIR_REL}/articles.json",
        {
            "site_name": SITE_NAME,
            "site_url": SITE_URL,
            "updated_at": today_str,
            "total": len(all_articles),
            "articles": all_articles,
        },
    )
    write_json(
        f"{DATA_DIR_REL}/categories.json",
        {
            "site_name": SITE_NAME,
            "site_url": SITE_URL,
            "updated_at": today_str,
            "total": len(categories_json),
            "categories": categories_json,
        },
    )
    write_json(
        f"{DATA_DIR_REL}/tools.json",
        {
            "site_name": SITE_NAME,
            "site_url": SITE_URL,
            "updated_at": today_str,
            "total": len(tools_json),
            "tools": tools_json,
        },
    )
    write_json(
        f"{DATA_DIR_REL}/site-index.json",
        {
            "site_name": SITE_NAME,
            "site_url": SITE_URL,
            "domain": DOMAIN,
            "updated_at": today_str,
            "counts": {
                "articles": len(all_articles),
                "categories": len(categories_json),
                "tools": len(tools_json),
            },
            "endpoints": {
                "articles": f"/{DATA_DIR_REL}/articles.json",
                "categories": f"/{DATA_DIR_REL}/categories.json",
                "tools": f"/{DATA_DIR_REL}/tools.json",
                "sitemap": "/sitemap.xml",
                "robots": "/robots.txt",
            },
        },
    )

    # Generate sitemap.xml dan robots.txt
    urls = [f"{SITE_URL}/"] + [f"{SITE_URL}/{a['rel_path']}" for a in all_articles]
    sitemap_entries = "".join(
        f"<url><loc>{clean_text(u)}</loc><lastmod>{today_str}</lastmod></url>" for u in urls
    )
    write_file(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap_entries}</urlset>\n',
    )
    write_file(
        "robots.txt",
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
    )

    print(
        f"Selesai! {len(all_articles)} artikel HTML & file JSON ({DATA_DIR_REL}/*.json) "
        f"berhasil dibuat di '{OUTPUT_DIR.resolve()}'."
    )


if __name__ == "__main__":
    generate_all()
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent
DIST_DIR = ROOT_DIR / "dist"


def run_step(script_name: str):
    """Menjalankan skrip Python lain secara berurutan jika file-nya tersedia."""
    script_path = ROOT_DIR / script_name
    if not script_path.exists():
        print(f"[SKIP] {script_name} tidak ditemukan.")
        return

    print(f"[RUN] Menjalankan {script_name}...")
    result = subprocess.run([sys.executable, str(script_path)], cwd=ROOT_DIR)
    if result.returncode != 0:
        raise RuntimeError(f"Gagal menjalankan {script_name} (exit code {result.returncode})")


def sync_article_folders():
    """
    Menyinkronkan folder 'article' dan 'articles' di dalam dist/
    serta menyalin artikel mentah dari root jika ada.
    """
    dist_article = DIST_DIR / "article"
    dist_articles = DIST_DIR / "articles"
    root_articles = ROOT_DIR / "articles"

    # 1. Jika ada file HTML di root/articles/, salin ke dist/articles/
    if root_articles.exists() and root_articles.is_dir():
        shutil.copytree(root_articles, dist_articles, dirs_exist_ok=True)

    # 2. Sinkronisasi dua arah antara dist/article/ dan dist/articles/
    if dist_article.exists() and not dist_articles.exists():
        shutil.copytree(dist_article, dist_articles, dirs_exist_ok=True)
        print("[SYNC] Menyalin dist/article/ -> dist/articles/")
    elif dist_articles.exists() and not dist_article.exists():
        shutil.copytree(dist_articles, dist_article, dirs_exist_ok=True)
        print("[SYNC] Menyalin dist/articles/ -> dist/article/")
    elif dist_article.exists() and dist_articles.exists():
        shutil.copytree(dist_article, dist_articles, dirs_exist_ok=True)
        shutil.copytree(dist_articles, dist_article, dirs_exist_ok=True)
        print("[SYNC] Sinkronisasi dua arah dist/article/ <-> dist/articles/ selesai.")


def main():
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Urutan eksekusi pipeline FASTSONG:
    # 1. Generate 51 konten artikel
    run_step("auto_article_api.py")
    # 2. Bangun halaman beranda, kategori, tools, sitemap & robots.txt
    run_step("build_site.py")
    # 3. Bangun endpoint JSON API
    run_step("build_articles_json.py")
    # 4. Parse dokumentasi MDX (index.mdx & docs.json)
    run_step("build_mdx_docs.py")

    # 5. Pastikan folder article/ dan articles/ identik agar bebas 404
    sync_article_folders()
    print("[DONE] Seluruh proses build FASTSONG selesai!")


if __name__ == "__main__":
    main()
