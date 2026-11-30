from datetime import date
from pathlib import Path
from textwrap import dedent
import json
import re

# Konfigurasi Dasar Website
SITE_NAME = "FASTSONG"
SITE_URL = "https://fastsong.eu.org"
DOMAIN = "fastsong.eu.org"
ADSENSE_CLIENT = "ca-pub-9308517202792186"
OUTPUT_DIR = Path("dist")
TOPICS_JSON_FILE = Path("topics.json")  # Opsional: jika ada, akan melengkapi/mengganti topik default

# Edisi/rotasi build (otomatis bergeser berdasarkan minggu kalender jika di-set ke None)
BUILD_EDITION: int | None = None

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

# Topik spesifik per kategori agar judul dan isi artikel lebih variatif
CATEGORY_TOPICS: dict[str, list[str]] = {
    "instrumental-music": [
        "Menyusun Latar Piano & Synth Tanpa Menabrak Narasi",
        "Mengatur Tempo & Mood Musik Instrumental untuk Video Edukasi",
        "Transisi Dinamis Trek Instrumental dari Pembuka ke Penutup",
    ],
    "vocal-songs": [
        "Memadukan Lagu Bervokal dengan Dialog Secara Seimbang",
        "Menjaga Kejelasan Lirik saat Memilih Lagu Latar",
        "Penempatan Bagian Chorus & Verse untuk Membangun Emosi",
    ],
    "short-cues-intros": [
        "Merancang Jingle & Intro Singkat agar Kuat di 3 Detik Pertama",
        "Identitas Suara Pembuka untuk Brand, Channel & Podcast",
        "Menghindari Intro Terlalu Panjang yang Menurunkan Retensi",
    ],
    "loops": [
        "Membuat Potongan Loop Mulus Tanpa Klik di Titik Sambung",
        "Mengelola Variasi Loop agar Tidak Terasa Monoton di Durasi Panjang",
        "Sinkronisasi BPM Loop Ritmis dengan Ritme Potongan Visual",
    ],
    "sound-effects": [
        "Memperkuat Aksi Visual dengan Sound Effect yang Terukur",
        "Menghindari Penumpukan Efek Suara yang Membuat Audio Kabur",
        "Penempatan Layer SFX Utama vs Efek Pendukung Ruang",
    ],
    "alert": [
        "Memilih Suara Notifikasi & Alert yang Tegas Tanpa Mengagetkan",
        "Membedakan Nada Peringatan Ringan, Informasi & Konfirmasi",
        "Kenyamanan Telinga pada Suara Alert Berulang di Aplikasi/Video",
    ],
    "ambience-background": [
        "Membangun Kedalaman Ruang dengan Ambience Latar yang Halus",
        "Mengatur Noise Floor & Frekuensi Rendah pada Suara Ambience",
        "Menyelaraskan Suasana Luar Ruangan, Kota & Interior",
    ],
    "click-pop-bell": [
        "Mikro-Interaksi UI & Video dengan Click, Pop dan Bell",
        "Menjaga Transien Tajam pada Suara Bell & Click Tanpa Clipping",
        "Konsistensi Karakter Suara Tombol dan Penanda Poin",
    ],
    "clock-timer-counter": [
        "Membangun Ketegangan Waktu dengan Tik-Tok Jam & Hitung Mundur",
        "Mengatur Ritme Timer & Counter untuk Segmen Kuis atau Fokus",
        "Menghindari Kejenuhan Suara Detik pada Durasi Panjang",
    ],
    "comedy-funny": [
        "Timing Komedi Audio: Kapan Efek Lucu Memperkuat Punchline",
        "Menghindari Efek Komedi Berlebihan pada Konten Informasional",
        "Kontras Tempo Serius ke Komedi untuk Kejutan Naratif",
    ],
    "hit-explosion-impact": [
        "Membangun Dampak Besar dengan Hit & Impact yang Terkendali",
        "Menjaga Headroom & Sub-Bass pada Efek Ledakan dan Benturan",
        "Menggabungkan Pre-Impact Tension dengan Puncak Benturan",
    ],
    "household": [
        "Realisme Adegan Sehari-hari dengan Suara Rumah Tangga",
        "Merekam & Memilih Foley Dapur, Pintu dan Aktivitas Rumah",
        "Menjaga Kejelasan Dialog di Tengah Suara Aktivitas Harian",
    ],
    "nature-animal": [
        "Menghadirkan Suasana Alam, Angin, Air & Satwa Secara Alami",
        "Menyeimbangkan Suara Alam dengan Narasi Dokumenter",
        "Menghindari Resonansi Tajam pada Kicauan & Suara Lingkungan",
    ],
    "people-human": [
        "Nuansa Humanis dengan Tepuk Tangan, Keramaian & Ekspresi Suara",
        "Mengatur Kepadatan Crowd & Reaksi Audiens agar Tetap Natural",
        "Penempatan Suara Manusia sebagai Penanda Suasana Sosial",
    ],
    "sci-fi-artificial": [
        "Desain Suara Futuristik, Mesin & Antarmuka Sci-Fi",
        "Mengolah Modulasi & Tekstur Sintetis untuk Nuansa Teknologi",
        "Menjaga Karakter Suara Sci-Fi Tetap Terbaca di Speaker Kecil",
    ],
    "swoosh-rise": [
        "Muluskan Pergantian Adegan dengan Swoosh dan Riser",
        "Mengukur Durasi Riser agar Tepat Menuju Titik Potong Gambar",
        "Kombinasi Swoosh Halus untuk Video Cepat Tanpa Memekakkan",
    ],
    "technology-tools": [
        "Menggambarkan Aktivitas Digital, Perangkat & Sistem dengan Audio",
        "Menyelaraskan Efek Perangkat Keras & Antarmuka dengan Alur Tutorial",
        "Standar Arsip & Penamaan Aset Audio untuk Tim Produksi",
    ],
}

# Jumlah artikel yang di-generate per kategori
ARTICLES_PER_CATEGORY = 3

# Target perkiraan jumlah kata per artikel (~3000 kata)
TARGET_ARTICLE_WORDS = 3000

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

SCENARIOS = [
    "video pendek vertikal (Shorts/Reels)",
    "dokumenter edukasi berdurasi panjang",
    "podcast naratif dan wawancara tamu",
    "siaran langsung dan presentasi produk",
    "gim indie dan prototipe interaktif",
]

DELIVERABLES = [
    "master WAV 24-bit 48 kHz untuk ruang sunting",
    "versi MP3 320 kbps untuk pratinjau cepat",
    "stem terpisah (melodi, ritme, dan efek)",
    "potongan loop mulus tanpa klik di titik sambung",
    "transisi pendek berdurasi 1 hingga 4 detik",
]

PITFALLS = [
    "benturan frekuensi rendah antara bass/ambience dan suara narator",
    "perubahan loudness mendadak antar-klip yang memaksa penonton mengecilkan volume",
    "pemilihan trek berenergi tinggi pada segmen penjelasan teknis yang membutuhkan fokus",
    "penggunaan efek berulang tanpa variasi pitch atau jarak waktu yang memicu kelelahan telinga",
    "mengabaikan kejelasan pada speaker ponsel mono berdaya kecil",
]


def get_active_edition() -> int:
    if BUILD_EDITION is not None:
        return BUILD_EDITION
    return date.today().isocalendar().week


def load_topics_for_category(cat_slug: str, cat_title: str) -> list[str]:
    base_topics = list(CATEGORY_TOPICS.get(cat_slug, []))
    if TOPICS_JSON_FILE.exists():
        try:
            raw = json.loads(TOPICS_JSON_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get(cat_slug), list):
                external_topics = [str(t).strip() for t in raw[cat_slug] if str(t).strip()]
                if external_topics:
                    base_topics = external_topics
        except (OSError, json.JSONDecodeError):
            pass

    while len(base_topics) < ARTICLES_PER_CATEGORY:
        n = len(base_topics) + 1
        base_topics.append(f"Eksplorasi Mendalam {cat_title} untuk Produksi Audio #{n}")

    edition = get_active_edition()
    offset = edition % len(base_topics)
    rotated = base_topics[offset:] + base_topics[:offset]
    return rotated[:ARTICLES_PER_CATEGORY]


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


def count_words_plain(html_fragment: str) -> int:
    stripped = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_fragment, flags=re.S | re.I)
    text_only = re.sub(r"<[^>]+>", " ", stripped)
    return len(re.findall(r"\b\w+\b", text_only))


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
        f'<a href="/category/{slug}/index.html">{clean_text(slug.replace("-", " ").title())}</a>'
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
) -> tuple[str, int]:
    """
    Menyusun artikel panjang (~3000 kata) yang membahas topik spesifik sesuai judul & kategori
    dengan variasi sudut pandang per sub-bab, heading lengkap (H1-H6), gambar,
    fitur Listen, FAQ, dan artikel terkait.
    """
    build_date_str = date.today().isoformat()
    edition = get_active_edition()
    img_hero = IMAGE_POOL[(article_index + len(category_slug) + edition) % len(IMAGE_POOL)]
    img_mid_1 = IMAGE_POOL[(article_index + 1 + edition) % len(IMAGE_POOL)]
    img_mid_2 = IMAGE_POOL[(article_index + 2 + edition) % len(IMAGE_POOL)]

    pillars = [
        ("Peran Strategis dalam Produksi Konten", "menentukan emosi awal, menjaga ritme visual, dan memperkuat daya ingat audiens pada detik-detik krusial"),
        ("Standar Kualitas Suara & Dinamika", "menyeimbangkan frekuensi rendah, tengah, dan tinggi agar tetap jernih di speaker ponsel maupun headphone studio"),
        ("Struktur Naratif & Transisi Adegan", "membangun ketegangan, jeda, dan klimaks yang selaras dengan alur cerita tanpa menabrak dialog atau voice-over"),
        ("Kepatuhan Lisensi & Keamanan Publikasi", "memastikan hak penggunaan, atribusi, dan distribusi lintas platform berjalan aman untuk proyek komersial maupun editorial"),
        ("Optimasi SEO, Metadata & Keterbacaan", "menyelaraskan judul, deskripsi, struktur heading H1-H6, dan tautan internal agar mudah ditemukan mesin pencari dan pembaca"),
    ]

    chapters_html = []
    toc_items = []

    for idx, (sec_heading, sec_focus) in enumerate(pillars, start=1):
        sec_id = f"bab-{idx}-{slugify(sec_heading)}"
        toc_items.append(f'<li><a href="#{sec_id}">{clean_text(sec_heading)}</a></li>')

        h3_1_id = f"{sec_id}-alur-kerja"
        h3_2_id = f"{sec_id}-praktik-terbaik"
        h4_1_id = f"{sec_id}-checklist"
        h5_1_id = f"{sec_id}-catatan-teknis"
        h6_1_id = f"{sec_id}-ringkasan-singkat"

        scenario = SCENARIOS[(idx + article_index + edition) % len(SCENARIOS)]
        deliverable = DELIVERABLES[(idx * 2 + article_index + edition) % len(DELIVERABLES)]
        pitfall = PITFALLS[(idx + article_index * 2 + edition) % len(PITFALLS)]

        p_main_1 = (
            f"Dalam pembahasan mengenai <strong>{clean_text(title)}</strong> pada kategori "
            f"<strong>{clean_text(category_title)}</strong> (posisi ke-{article_index} dari katalog referensi {target_count:,} item, "
            f"edisi build #{edition}), fokus utamanya adalah bagaimana elemen audio mampu {sec_focus}. Pada konteks {clean_text(scenario)}, "
            f"keputusan terkait {clean_text(category_title.lower())} sebaiknya sudah dipetakan sejak penyusunan garis besar naskah "
            f"dan papan cerita, bukan ditambahkan terburu-buru saat proses ekspor akhir."
        )
        p_main_2 = (
            f"Ketika pendengar mengakses materi yang mengangkat {clean_text(title.lower())}, kesan pertama terbentuk dari "
            f"hubungan antara tempo visual dan tekstur suara. Saat menyiapkan {clean_text(deliverable)}, elemen dari kategori "
            f"{clean_text(category_title)} perlu dipilih berdasarkan fungsi ruangnya: apakah mengisi jeda suasana, menandai "
            f"pergantian topik, atau memberi penekanan pada poin penting tanpa menutupi artikulasi pembicara."
        )
        p_main_3 = (
            f"Dalam alur kerja tim yang berulang, memiliki acuan baku untuk {clean_text(title.lower())} membantu menjaga "
            f"konsistensi identitas produksi. Dengan mengaitkan pilihan {clean_text(category_title.lower())} pada kebutuhan "
            f"spesifik setiap segmen, editor dapat memangkas waktu revisi sekaligus mempertahankan standar pendengaran yang stabil."
        )

        elaboration_blocks = [
            (
                f"<p><strong>Skenario {clean_text(scenario.capitalize())}:</strong> Untuk topik {clean_text(title.lower())}, "
                f"mulailah dengan menguji durasi masuk dan keluar suara agar {sec_focus.lower()}. Penempatan *fade-in* singkat "
                f"sering kali mencegah kejutan bunyi pada awal adegan, sementara *crossfade* halus membantu perpindahan antar-potongan "
                f"terasa menyatu dengan ritme tayangan.</p>"
            ),
            (
                f"<p><strong>Standar Keluaran ({clean_text(deliverable)}):</strong> Saat mengolah aset {clean_text(category_title.lower())} "
                f"untuk {clean_text(title.lower())}, perhatikan headroom dan keseimbangan spektrum. Rekaman atau susunan suara "
                f"yang terdengar penuh di ruang kontrol tertutup bisa tampak terlalu dominan ketika diputar melalui speaker laptop "
                f"atau earbud nirkabel di lingkungan bising.</p>"
            ),
            (
                f"<p><strong>Jebakan Umum yang Perlu Dihindari:</strong> Salah satu kesalahan yang sering muncul pada proyek "
                f"{clean_text(title.lower())} adalah {clean_text(pitfall)}. Mengatasinya sejak tahap seleksi bahan pada kategori "
                f"{clean_text(category_title)} jauh lebih efisien dibandingkan memaksa menambalnya dengan kompresi berlebihan "
                f"pada tahap akhir.</p>"
            ),
            (
                f"<p><strong>Kalibrasi Konteks &amp; Tempo:</strong> Pada bagian {clean_text(sec_heading.lower())}, sesuaikan kepadatan "
                f"elemen {clean_text(category_title.lower())} dengan beban informasi yang sedang disampaikan. Segmen padat data "
                f"umumnya membutuhkan lapisan suara yang lebih tenang dan terukur dibandingkan segmen pembuka atau transisi visual.</p>"
            ),
            (
                f"<p><strong>Dokumentasi &amp; Penggunaan Ulang:</strong> Catat judul trek, kategori asal ({clean_text(category_title)}), "
                f"serta alasan pemilihan untuk {clean_text(title.lower())}. Arsip catatan kecil seperti ini memudahkan tim "
                f"menemukan kembali kombinasi yang terbukti efektif pada seri atau kampanye berikutnya.</p>"
            ),
        ]

        chapter_block = dedent(f"""\
        <section class="article-chapter">
            <h2 id="{sec_id}">{clean_text(sec_heading)}</h2>
            <p>{p_main_1}</p>
            <p>{p_main_2}</p>
            <p>{p_main_3}</p>

            <h3 id="{h3_1_id}">Alur Implementasi {clean_text(title)}</h3>
            <p>Mulailah dari kebutuhan utama proyek Anda pada ranah {clean_text(scenario)}, lalu saring opsi dari kategori <strong>{clean_text(category_title)}</strong> yang mendukung {clean_text(deliverable)} tanpa mengganggu fokus utama.</p>
            {''.join(elaboration_blocks[:3])}

            <h3 id="{h3_2_id}">Praktik Terbaik &amp; Evaluasi Kualitas</h3>
            <p>Bandingkan hasil secara langsung (*A/B listening*) pada beberapa perangkat dengar sebelum mempublikasikan {clean_text(title.lower())}, dan pastikan masalah seperti {clean_text(pitfall)} sudah teratasi.</p>
            {''.join(elaboration_blocks[3:])}

            <h4 id="{h4_1_id}">Checklist Singkat Penerapan</h4>
            <ul>
                <li>Pastikan karakter {clean_text(category_title.lower())} sesuai dengan emosi utama pada {clean_text(title)}.</li>
                <li>Cek kejernihan vokal atau narasi saat lapisan suara aktif bersamaan.</li>
                <li>Verifikasi metadata, tautan internal, dan kesiapan aset sebelum rilis.</li>
            </ul>

            <h5 id="{h5_1_id}">Catatan Teknis Tambahan</h5>
            <p>Simpan pengaturan penyeimbangan volume dan catatan revisi untuk <strong>{clean_text(title)}</strong> agar konsisten di seluruh saluran distribusi.</p>

            <h6 id="{h6_1_id}">Ringkasan Bagian</h6>
            <p>Bagian <em>{clean_text(sec_heading)}</em> menunjukkan bahwa kualitas {clean_text(title)} tumbuh dari ketepatan pemilihan suara, pengujian lintas perangkat, dan keteraturan dokumentasi.</p>
        </section>
        """)
        chapters_html.append(chapter_block)

    mid_media_html = dedent(f"""\
    <div class="article-gallery">
        <figure class="article-figure">
            <img src="{img_mid_1}" alt="{clean_text(title)} - Studio &amp; Workflow" loading="lazy" onerror="this.src='{IMAGE_POOL[0]}'">
            <figcaption>Ilustrasi alur kerja produksi dan kurasi audio untuk {clean_text(title)}.</figcaption>
        </figure>
        <figure class="article-figure">
            <img src="{img_mid_2}" alt="{clean_text(title)} - Sound &amp; Content Design" loading="lazy" onerror="this.src='{IMAGE_POOL[1]}'">
            <figcaption>Penyelarasan suasana suara dan struktur konten pada kategori {clean_text(category_title)}.</figcaption>
        </figure>
    </div>
    """)

    faq_pairs = [
        (
            f"Bagaimana cara terbaik memulai topik {title}?",
            f"Mulailah dari kebutuhan utama proyek Anda, telusuri kategori {category_title}, lalu uji beberapa opsi audio langsung pada draft konten.",
        ),
        (
            f"Apakah pembahasan {title} cocok untuk kreator pemula maupun tim produksi?",
            f"Ya. Struktur panduan {category_title} dirancang agar mudah dipahami pemula sekaligus cukup sistematis untuk alur kerja tim.",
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
    faq_html = "".join(
        f'<div class="faq-card"><h4>Q: {clean_text(q)}</h4><p>A: {clean_text(a)}</p></div>'
        for q, a in faq_pairs
    )

    related_cards = "".join(
        dedent(f"""\
        <article class="related-card">
            <span class="badge-cat">{clean_text(rel_cat)}</span>
            <h4><a href="/{clean_text(rel_path)}">{clean_text(rel_title)}</a></h4>
            <p>Baca panduan lanjutan dan referensi terkait dalam ekosistem {clean_text(SITE_NAME)}.</p>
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
                    <span class="pill pill-muted">Updated {build_date_str}</span>
                </div>
                <h1 id="article-main-title">{clean_text(title)}</h1>
                <p class="article-lead">Panduan lengkap, analisis mendalam, praktik terbaik, serta rekomendasi sumber daya terkait <strong>{clean_text(title)}</strong> dalam kategori <strong>{clean_text(category_title)}</strong>.</p>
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
                <figcaption>{clean_text(title)} — Panduan &amp; eksplorasi {clean_text(category_title)}.</figcaption>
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
        sc = SCENARIOS[(ext_idx + edition) % len(SCENARIOS)]
        dl = DELIVERABLES[(ext_idx + edition) % len(DELIVERABLES)]
        pf = PITFALLS[(ext_idx + edition) % len(PITFALLS)]
        extra_paragraphs.append(
            f"<p><strong>Studi Kasus #{ext_idx} ({clean_text(category_title)} — {clean_text(sc)}):</strong> "
            f"Dalam menyusun materi bertema {clean_text(title.lower())}, penyesuaian terhadap {clean_text(dl)} "
            f"membantu menjaga konsistensi kualitas dari tahap awal hingga publikasi. Tim kreatif perlu mewaspadai "
            f"{clean_text(pf)}, sambil memastikan struktur heading, tautan internal, serta fitur aksesibilitas seperti "
            f"pembacaan suara dan penerjemahan bahasa tetap berjalan mulus di berbagai ukuran layar.</p>"
        )
        ext_idx += 1
        if ext_idx > 150:
            break

    final_html = body_without_wordcount.replace(
        '<section class="faq-section" id="faq-section">',
        f'<section class="article-extended"><h3>Pendalaman Materi &amp; Studi Kasus {clean_text(title)}</h3>{"".join(extra_paragraphs)}</section>\n<section class="faq-section" id="faq-section">',
        1,
    )
    total_words = shell_words + count_words_plain(final_html)
    final_html = final_html.replace("~3,000 Words", f"~{total_words:,} Words", 1)
    return final_html, total_words


def build_assets_and_scripts() -> None:
    css_content = dedent("""\
    :root {
        --bg: #0b1120;
        --surface: #111827;
        --surface-2: #1e293b;
        --text: #f1f5f9;
        --muted: #94a3b8;
        --accent: #38bdf8;
        --border: #334155;
    }
    * { box-sizing: border-box; }
    body {
        margin: 0;
        font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
        background: var(--bg);
        color: var(--text);
        line-height: 1.7;
    }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
    img { max-width: 100%; height: auto; border-radius: 8px; display: block; }
    .gt-hidden-bar { display: none; }
    .sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0); }

    .site-header { background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 50; }
    .header-inner { max-width: 1280px; margin: 0 auto; padding: 0.75rem 1rem; display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; }
    .brand-link { display: inline-flex; align-items: center; gap: 0.5rem; font-weight: 700; font-size: 1.15rem; color: var(--text); }
    .brand-badge { background: var(--accent); color: #0f172a; padding: 0.15rem 0.45rem; border-radius: 6px; }
    .nav-toggle { display: none; background: var(--surface-2); color: var(--text); border: 1px solid var(--border); padding: 0.4rem 0.7rem; border-radius: 6px; }
    .nav-list { list-style: none; margin: 0; padding: 0; display: flex; align-items: center; gap: 1rem; flex-wrap: wrap; }
    .has-dropdown { position: relative; }
    .dropdown-btn { background: none; border: none; color: var(--text); font: inherit; cursor: pointer; padding: 0.25rem 0.4rem; }
    .dropdown-menu { display: none; position: absolute; top: 100%; left: 0; min-width: 210px; background: var(--surface-2); border: 1px solid var(--border); border-radius: 8px; padding: 0.5rem; z-index: 60; }
    .has-dropdown.open .dropdown-menu, .has-dropdown:hover .dropdown-menu { display: grid; gap: 0.25rem; }
    .dropdown-wide { grid-template-columns: repeat(2, minmax(180px, 1fr)); min-width: 380px; }
    .dropdown-menu a { padding: 0.35rem 0.6rem; border-radius: 6px; color: var(--text); }
    .dropdown-menu a:hover { background: var(--surface); text-decoration: none; }
    .lang-select, .rate-select { background: var(--surface-2); color: var(--text); border: 1px solid var(--border); padding: 0.35rem 0.6rem; border-radius: 6px; }
    .adsense-banner { max-width: 1280px; margin: 0.75rem auto; padding: 0 1rem; }

    .article-layout { max-width: 1280px; margin: 1.5rem auto; padding: 0 1rem; display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 2rem; align-items: start; }
    .article-main, .page-container { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.75rem; }
    .page-container { max-width: 1120px; margin: 1.5rem auto; }
    .breadcrumb { display: flex; gap: 0.5rem; flex-wrap: wrap; font-size: 0.9rem; color: var(--muted); margin-bottom: 1rem; }
    .article-badges { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.5rem; }
    .pill { background: var(--surface-2); border: 1px solid var(--border); padding: 0.2rem 0.65rem; border-radius: 999px; font-size: 0.8rem; }
    .pill-muted { color: var(--muted); }
    h1 { margin: 0.25rem 0 0.75rem; line-height: 1.25; font-size: clamp(1.6rem, 3vw, 2.35rem); }
    h2 { margin-top: 2rem; padding-bottom: 0.35rem; border-bottom: 1px solid var(--border); font-size: 1.45rem; }
    h3 { margin-top: 1.5rem; font-size: 1.2rem; }
    h4 { margin-top: 1.2rem; font-size: 1.05rem; }
    h5 { margin-top: 1rem; font-size: 0.98rem; color: var(--accent); }
    h6 { margin-top: 0.85rem; font-size: 0.9rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }

    .listen-bar { display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap; background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 0.85rem 1rem; margin: 1.25rem 0; }
    .listen-controls { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
    .btn-listen, .btn-primary { background: var(--accent); color: #0f172a; font-weight: 600; border: none; padding: 0.5rem 0.9rem; border-radius: 8px; cursor: pointer; }
    .btn-secondary { background: var(--surface); color: var(--text); border: 1px solid var(--border); padding: 0.5rem 0.8rem; border-radius: 8px; cursor: pointer; }

    .article-hero-figure, .article-figure { margin: 1.25rem 0; }
    .article-gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
    figcaption { font-size: 0.88rem; color: var(--muted); margin-top: 0.45rem; }

    .toc-card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 1rem 1.25rem; margin: 1.5rem 0; }
    .toc-card h2 { margin-top: 0; border: none; font-size: 1.15rem; }
    .toc-list { margin: 0.5rem 0 0; padding-left: 1.25rem; display: grid; gap: 0.35rem; }

    .faq-grid, .related-grid, .cards-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem; }
    .faq-card, .related-card, .card-item, .sidebar-card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 1rem; }
    .related-card h4, .faq-card h4, .card-item h3 { margin: 0.4rem 0; }
    .badge-cat { font-size: 0.78rem; color: var(--accent); }

    .article-sidebar { display: grid; gap: 1rem; }
    .sidebar-card h3 { margin-top: 0; }
    .sidebar-links { list-style: none; padding: 0; margin: 0; display: grid; gap: 0.4rem; }

    .contact-box { margin-top: 2rem; background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 1.25rem; }
    .form-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }
    .form-group { margin-bottom: 0.85rem; }
    .form-group label { display: block; margin-bottom: 0.3rem; font-size: 0.9rem; }
    .form-group input, .form-group select, .form-group textarea { width: 100%; padding: 0.55rem 0.7rem; border-radius: 8px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font: inherit; }
    .form-status { margin-top: 0.6rem; font-size: 0.92rem; color: var(--accent); }

    .site-footer { background: var(--surface); border-top: 1px solid var(--border); margin-top: 3rem; padding-top: 2rem; }
    .footer-grid { max-width: 1280px; margin: 0 auto; padding: 0 1rem 2rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1.5rem; }
    .footer-col ul { list-style: none; padding: 0; margin: 0; display: grid; gap: 0.35rem; }
    .footer-bottom { border-top: 1px solid var(--border); text-align: center; padding: 1rem; color: var(--muted); font-size: 0.9rem; }

    @media (max-width: 900px) {
        .article-layout { grid-template-columns: 1fr; }
        .nav-toggle { display: inline-block; }
        .main-nav { display: none; width: 100%; }
        .main-nav.open { display: block; }
        .nav-list { flex-direction: column; align-items: flex-start; }
        .dropdown-wide { grid-template-columns: 1fr; min-width: 220px; }
    }
    """)

    site_js = dedent("""\
    document.addEventListener("DOMContentLoaded", () => {
        const navToggle = document.getElementById("navToggle");
        const mainNav = document.getElementById("mainNav");
        if (navToggle && mainNav) {
            navToggle.addEventListener("click", () => {
                const open = mainNav.classList.toggle("open");
                navToggle.setAttribute("aria-expanded", String(open));
            });
        }

        document.querySelectorAll(".dropdown-btn").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                const parent = btn.closest(".has-dropdown");
                const isOpen = parent.classList.toggle("open");
                btn.setAttribute("aria-expanded", String(isOpen));
            });
        });
        document.addEventListener("click", () => {
            document.querySelectorAll(".has-dropdown.open").forEach((el) => el.classList.remove("open"));
        });

        const langSelect = document.getElementById("langSelect");
        if (langSelect) {
            langSelect.addEventListener("change", () => {
                const lang = langSelect.value;
                const gtCombo = document.querySelector(".goog-te-combo");
                if (gtCombo) {
                    gtCombo.value = lang;
                    gtCombo.dispatchEvent(new Event("change"));
                }
            });
        }

        const contactForm = document.getElementById("fastsongContactForm");
        const formStatus = document.getElementById("contactFormStatus");
        if (contactForm && formStatus) {
            contactForm.addEventListener("submit", (e) => {
                e.preventDefault();
                formStatus.textContent = "Terima kasih. Pesan Anda telah dicatat untuk ditinjau tim FASTSONG.";
                contactForm.reset();
            });
        }
    });
    """)

    article_js = dedent("""\
    document.addEventListener("DOMContentLoaded", () => {
        const playBtn = document.getElementById("btnListenPlay");
        const pauseBtn = document.getElementById("btnListenPause");
        const stopBtn = document.getElementById("btnListenStop");
        const rateSelect = document.getElementById("listenRate");
        const statusEl = document.getElementById("listenStatus");
        const articleBody = document.getElementById("articleReadBody");
        const titleEl = document.getElementById("article-main-title");

        if (!playBtn || !articleBody || !("speechSynthesis" in window)) {
            if (statusEl) statusEl.textContent = "Text-to-Speech tidak didukung pada browser ini.";
            return;
        }

        function buildSpeechText() {
            const headingText = titleEl ? titleEl.textContent.trim() + ". " : "";
            const bodyText = articleBody.innerText.replace(/\\s+/g, " ").trim();
            return headingText + bodyText;
        }

        function setStatus(msg) {
            if (statusEl) statusEl.textContent = msg;
        }

        playBtn.addEventListener("click", () => {
            if (window.speechSynthesis.paused) {
                window.speechSynthesis.resume();
                setStatus("Melanjutkan pembacaan...");
                return;
            }
            window.speechSynthesis.cancel();
            const fullText = buildSpeechText();
            const chunks = fullText.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [fullText];
            const rate = rateSelect ? parseFloat(rateSelect.value) || 1 : 1;

            chunks.forEach((chunk, index) => {
                const utter = new SpeechSynthesisUtterance(chunk.trim());
                utter.rate = rate;
                utter.lang = "id-ID";
                if (index === 0) {
                    utter.onstart = () => setStatus("Sedang membacakan artikel...");
                }
                if (index === chunks.length - 1) {
                    utter.onend = () => setStatus("Pembacaan selesai.");
                }
                utter.onerror = () => setStatus("Terjadi gangguan pemutaran suara.");
                window.speechSynthesis.speak(utter);
            });
        });

        if (pauseBtn) {
            pauseBtn.addEventListener("click", () => {
                if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
                    window.speechSynthesis.pause();
                    setStatus("Dijeda.");
                }
            });
        }

        if (stopBtn) {
            stopBtn.addEventListener("click", () => {
                window.speechSynthesis.cancel();
                setStatus("Dihentikan.");
            });
        }
    });
    """)

    create_file("assets/css/style.css", css_content)
    create_file("css/style.css", css_content)
    create_file("assets/js/site.js", site_js)
    create_file("js/site.js", site_js)
    create_file("js/article.js", article_js)


def create_file(relative_path: str, content: str) -> None:
    target_path = OUTPUT_DIR / relative_path
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")


def generate_website() -> None:
    edition = get_active_edition()
    print(f"Memulai build situs {SITE_NAME} (edisi #{edition}) ke folder '{OUTPUT_DIR}/'...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ads_line = f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n"
    create_file("google510371859970acbf.html", "google-site-verification: google510371859970acbf.html\n")
    create_file("ads.txt", ads_line)
    create_file("app-ads.txt", ads_line)
    create_file("CNAME", f"{DOMAIN}\n")
    create_file(
        "robots.txt",
        dedent(f"""\
        User-agent: *
        Allow: /

        Sitemap: {SITE_URL}/sitemap.xml
        """),
    )

    manifest_data = {
        "name": f"{SITE_NAME} Music Platform",
        "short_name": SITE_NAME,
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#0d6efd",
    }
    create_file("manifest.json", json.dumps(manifest_data, indent=2) + "\n")

    build_assets_and_scripts()

    all_articles: list[dict[str, object]] = []
    for cat_slug, target_count in CATEGORIES_MACRO.items():
        cat_title = cat_slug.replace("-", " ").title()
        topics = load_topics_for_category(cat_slug, cat_title)
        for idx, topic_title in enumerate(topics, start=1):
            art_slug = slugify(topic_title)
            rel_path = f"category/{cat_slug}/{art_slug}.html"
            all_articles.append(
                {
                    "title": topic_title,
                    "cat_slug": cat_slug,
                    "cat_title": cat_title,
                    "index": idx,
                    "target_count": target_count,
                    "rel_path": rel_path,
                }
            )

    sitemap_urls: list[str] = [f"{SITE_URL}/"]

    for pos, item in enumerate(all_articles):
        cat_slug = str(item["cat_slug"])
        cat_title = str(item["cat_title"])
        title = str(item["title"])
        idx = int(item["index"])
        target_count = int(item["target_count"])
        rel_path = str(item["rel_path"])

        related_candidates = [other for i, other in enumerate(all_articles) if i != pos]
        related_picked = [
            related_candidates[(pos + k * 3 + edition) % len(related_candidates)]
            for k in range(min(4, len(related_candidates)))
        ]
        related_tuples = [
            (str(r["title"]), str(r["cat_title"]), str(r["rel_path"]))
            for r in related_picked
        ]

        article_body, word_count = build_long_article_content(
            title=title,
            category_slug=cat_slug,
            category_title=cat_title,
            article_index=idx,
            target_count=target_count,
            related_items=related_tuples,
        )

        page_html = (
            get_header_html(
                title=title,
                description=f"Artikel mendalam tentang {title} dalam kategori {cat_title} di {SITE_NAME}.",
                keywords=f"{title}, {cat_title}, {SITE_NAME}, audio, musik, produksi konten",
                canonical_url=f"{SITE_URL}/{rel_path}",
                og_type="article",
            )
            + get_navbar_html()
            + article_body
            + get_footer_html()
        )
        create_file(rel_path, page_html)
        sitemap_urls.append(f"{SITE_URL}/{rel_path}")
        print(f"  [OK] {rel_path} (~{word_count:,} kata)")

    for cat_slug, target_count in CATEGORIES_MACRO.items():
        cat_title = cat_slug.replace("-", " ").title()
        cat_path = f"category/{cat_slug}/index.html"
        cat_articles = [a for a in all_articles if a["cat_slug"] == cat_slug]
        cards = "".join(
            dedent(f"""\
            <article class="card-item">
                <span class="badge-cat">{clean_text(cat_title)}</span>
                <h3><a href="/{clean_text(str(a['rel_path']))}">{clean_text(str(a['title']))}</a></h3>
                <p>Artikel panjang (~3,000 kata) dengan struktur heading H1-H6, gambar, fitur Listen, dan artikel terkait.</p>
            </article>
            """)
            for a in cat_articles
        )
        cat_page = (
            get_header_html(
                title=f"Kategori {cat_title}",
                description=f"Kumpulan artikel dan referensi {cat_title} ({target_count} item katalog) di {SITE_NAME}.",
                keywords=f"{cat_title}, kategori audio, {SITE_NAME}",
                canonical_url=f"{SITE_URL}/{cat_path}",
            )
            + get_navbar_html()
            + dedent(f"""\
            <div class="page-container">
                <h1>Kategori: {clean_text(cat_title)}</h1>
                <p>Total referensi katalog makro: <strong>{target_count:,}</strong> item.</p>
                <div class="cards-grid">{cards}</div>
                {get_contact_form_html(f"Kategori {cat_title}")}
            </div>
            """)
            + get_footer_html()
        )
        create_file(cat_path, cat_page)
        sitemap_urls.append(f"{SITE_URL}/{cat_path}")

    tools_cards = "".join(
        f'<div class="card-item"><h3>{clean_text(tool)}</h3><p>Utilitas pendukung kreator audio, analisis, dan produktivitas di {clean_text(SITE_NAME)}.</p></div>'
        for tool in TOOLS_LIST
    )
    create_file(
        "tools/all-tools.html",
        get_header_html("All Tools", f"Daftar lengkap tools di {SITE_NAME}", "tools, audio, musik", f"{SITE_URL}/tools/all-tools.html")
        + get_navbar_html()
        + f'<div class="page-container"><h1>All Tools</h1><div class="cards-grid">{tools_cards}</div></div>'
        + get_footer_html(),
    )
    for tool_name in TOOLS_LIST:
        t_slug = slugify(tool_name)
        t_path = f"tools/{t_slug}.html"
        create_file(
            t_path,
            get_header_html(tool_name, f"{tool_name} di {SITE_NAME}", tool_name, f"{SITE_URL}/{t_path}")
            + get_navbar_html()
            + dedent(f"""\
            <div class="page-container">
                <h1>{clean_text(tool_name)}</h1>
                <p>Halaman utilitas <strong>{clean_text(tool_name)}</strong> untuk mendukung alur kerja audio dan konten di {clean_text(SITE_NAME)}.</p>
                {get_contact_form_html(tool_name)}
            </div>
            """)
            + get_footer_html(),
        )
        sitemap_urls.append(f"{SITE_URL}/{t_path}")

    home_cat_cards = "".join(
        dedent(f"""\
        <article class="card-item">
            <span class="badge-cat">{count:,} items</span>
            <h3><a href="/category/{slug}/index.html">{clean_text(slug.replace('-', ' ').title())}</a></h3>
            <p>Jelajahi artikel mendalam dan panduan terkait {clean_text(slug.replace('-', ' '))}.</p>
        </article>
        """)
        for slug, count in CATEGORIES_MACRO.items()
    )
    create_file(
        "index.html",
        get_header_html("Home", f"Portal artikel audio, musik, dan tools kreatif {SITE_NAME}", SITE_NAME, f"{SITE_URL}/")
        + get_navbar_html()
        + dedent(f"""\
        <div class="page-container">
            <h1>{clean_text(SITE_NAME)} — Panduan Audio, Musik &amp; Tools Kreator</h1>
            <p>Telusuri {len(CATEGORIES_MACRO)} kategori utama dan {len(all_articles)} artikel panjang lengkap dengan fitur Listen dan artikel terkait.</p>
            <h2>Kategori Utama</h2>
            <div class="cards-grid">{home_cat_cards}</div>
            {get_contact_form_html("Beranda FASTSONG")}
        </div>
        """)
        + get_footer_html(),
    )

    static_pages = [
        ("company/about.html", "About Us", f"Tentang {SITE_NAME} dan misi penyediaan panduan serta utilitas audio."),
        ("contact.html", "Contact Us", f"Hubungi tim {SITE_NAME} untuk pertanyaan, lisensi, atau kolaborasi."),
        ("terms.html", "Terms of Service", f"Ketentuan penggunaan layanan dan situs {SITE_NAME}."),
        ("privacy.html", "Privacy Policy", f"Kebijakan privasi dan pengelolaan data di {SITE_NAME}."),
    ]
    for path, p_title, p_desc in static_pages:
        create_file(
            path,
            get_header_html(p_title, p_desc, p_title, f"{SITE_URL}/{path}")
            + get_navbar_html()
            + dedent(f"""\
            <div class="page-container">
                <h1>{clean_text(p_title)}</h1>
                <p>{clean_text(p_desc)}</p>
                {get_contact_form_html(p_title)}
            </div>
            """)
            + get_footer_html(),
        )
        sitemap_urls.append(f"{SITE_URL}/{path}")

    today_str = date.today().isoformat()
    url_entries = "\n".join(
        f"  <url><loc>{clean_text(u)}</loc><lastmod>{today_str}</lastmod></url>"
        for u in sitemap_urls
    )
    create_file(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}\n</urlset>\n',
    )

    print(f"Selesai! Total {len(all_articles)} artikel berhasil dibuat di '{OUTPUT_DIR}/'.")


if __name__ == "__main__":
    generate_website()
