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

# Jumlah artikel yang di-generate per kategori (bisa dinaikkan sesuai kebutuhan build)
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
    text_only = re.sub(r"<[^>]+>", " ", html_fragment)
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
    Menyusun artikel panjang (~3000 kata) yang membahas topik sesuai judul & kategori
    dengan struktur heading lengkap (H1-H6), gambar, Listen bar, dan artikel terkait.
    """
    img_hero = IMAGE_POOL[(article_index + len(category_slug)) % len(IMAGE_POOL)]
    img_mid_1 = IMAGE_POOL[(article_index + 1) % len(IMAGE_POOL)]
    img_mid_2 = IMAGE_POOL[(article_index + 2) % len(IMAGE_POOL)]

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

        # Paragraf utama yang kaya konteks judul & kategori
        p_main_1 = (
            f"Dalam pembahasan mengenai <strong>{clean_text(title)}</strong> pada kategori "
            f"<strong>{clean_text(category_title)}</strong> (edisi ke-{article_index} dari katalog referensi {target_count} entri), "
            f"aspek paling mendasar adalah bagaimana elemen audio mampu {sec_focus}. Kreator modern sering kali memperlakukan suara "
            f"sebagai lapisan tambahan di akhir proses editing, padahal keputusan terkait {clean_text(category_title.lower())} "
            f"seharusnya sudah dipertimbangkan sejak tahap perancangan konsep dan naskah."
        )
        p_main_2 = (
            f"Ketika seseorang membuka konten yang mengangkat topik {clean_text(title.lower())}, perhatian awal audiens terbentuk "
            f"dari kombinasi visual dan karakter akustik yang menyertainya. Jika pemilihan trek atau efek suara pada kategori "
            f"{clean_text(category_title)} terlalu ramai, audiens akan cepat lelah; sebaliknya, jika terlalu datar atau kurang "
            f"terarah, pesan utama bisa kehilangan momentum. Oleh karena itu, pendekatan analitis dan eksperimental perlu berjalan "
            f"bersamaan agar setiap elemen audio benar-benar mendukung tujuan komunikasi."
        )
        p_main_3 = (
            f"Dalam praktik produksi harian, tim editorial, pembuat video pendek, hingga produser podcast memanfaatkan "
            f"kurasi {clean_text(category_title.lower())} untuk mempercepat waktu pengerjaan tanpa mengorbankan standar kualitas. "
            f"Dengan memahami karakteristik {clean_text(title)}, Anda dapat menyusun pustaka referensi yang konsisten sehingga "
            f"setiap proyek baru memiliki identitas suara yang jelas, terukur, dan mudah direplikasi."
        )

        # Tambahan paragraf terarah agar total panjang artikel mencapai sekitar ~3.000 kata
        elaboration_blocks = []
        for rep in range(1, 6):
            elaboration_blocks.append(
                f"<p><strong>Analisis Konteks #{idx}.{rep} ({clean_text(title)}):</strong> "
                f"Penerapan {clean_text(category_title.lower())} dalam skenario {sec_focus.lower()} menuntut ketelitian pada "
                f"detail durasi, titik masuk (*entry point*), dan titik keluar (*fade/cut*). Pada proyek yang membahas "
                f"{clean_text(title.lower())}, perhatikan bagaimana perubahan suasana memengaruhi kejelasan informasi. "
                f"Misalnya, saat transisi dari pembukaan menuju inti pembahasan, penyesuaian volume dan karakter bunyi "
                f"membantu telinga pendengar beradaptasi secara alami. Evaluasi berulang pada beberapa perangkat keluaran "
                f"—seperti laptop, earphone nirkabel, dan televisi—sangat dianjurkan agar hasil akhir pada "
                f"{clean_text(category_title)} tetap seimbang dan tidak memunculkan distorsi tak terduga.</p>"
            )

        chapter_block = dedent(f"""\
        <section class="article-chapter">
            <h2 id="{sec_id}">{clean_text(sec_heading)}</h2>
            <p>{p_main_1}</p>
            <p>{p_main_2}</p>
            <p>{p_main_3}</p>

            <h3 id="{h3_1_id}">Alur Implementasi {clean_text(title)}</h3>
            <p>Mulailah dengan menetapkan tujuan utama konten: apakah fokusnya edukasi mendalam, hiburan cepat, promosi produk, atau dokumentasi naratif. Setelah tujuan jelas, pilih referensi dari kategori <strong>{clean_text(category_title)}</strong> yang memiliki karakter tempo dan tekstur paling selaras.</p>
            {''.join(elaboration_blocks[:3])}

            <h3 id="{h3_2_id}">Praktik Terbaik &amp; Evaluasi Kualitas</h3>
            <p>Lakukan pengujian *A/B listening* dengan dan tanpa lapisan audio pendukung untuk menilai apakah kehadirannya memperkuat pemahaman audiens. Catat kombinasi yang paling efektif agar dapat dijadikan standar kerja berikutnya.</p>
            {''.join(elaboration_blocks[3:])}

            <h4 id="{h4_1_id}">Checklist Singkat Penerapan</h4>
            <ul>
                <li>Sesuaikan karakter {clean_text(category_title.lower())} dengan emosi utama pembahasan {clean_text(title)}.</li>
                <li>Jaga keseimbangan *loudness* agar suara utama atau narasi tetap terdengar jelas.</li>
                <li>Periksa kelengkapan metadata, judul, dan tautan pendukung sebelum publikasi.</li>
            </ul>

            <h5 id="{h5_1_id}">Catatan Teknis Tambahan</h5>
            <p>Dokumentasikan format file, resolusi audio, serta konteks penggunaan pada setiap proyek terkait <strong>{clean_text(title)}</strong> guna memudahkan pembaruan di masa mendatang.</p>

            <h6 id="{h6_1_id}">Ringkasan Bagian</h6>
            <p>Bagian <em>{clean_text(sec_heading)}</em> menegaskan bahwa keberhasilan {clean_text(title)} bertumpu pada keselarasan antara konsep kreatif, ketepatan teknis, dan konsistensi publikasi.</p>
        </section>
        """)
        chapters_html.append(chapter_block)

    # Sisipkan gambar tengah artikel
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

    # Bagian FAQ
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
            "Klik tombol Listen Article di bagian atas artikel untuk memutar pembacaan teks otomatis melalui browser Anda.",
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

    # Bagian Artikel Terkait (Related Articles)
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
                    <span class="pill pill-muted">Updated 2026</span>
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

    # Tambahkan paragraf ekstensi terukur jika jumlah kata masih di bawah TARGET_ARTICLE_WORDS (~3000 kata)
    current_words = count_words_plain(body_without_wordcount)
    extra_paragraphs = []
    ext_idx = 1
    while count_words_plain(body_without_wordcount + "".join(extra_paragraphs)) < TARGET_ARTICLE_WORDS:
        extra_paragraphs.append(
            f"<p><strong>Catatan Pendalaman #{ext_idx} ({clean_text(category_title)}):</strong> "
            f"Dalam pengembangan materi yang berfokus pada {clean_text(title.lower())}, konsistensi antara struktur "
            f"pembuka, isi utama, dan penutup menentukan seberapa mudah pembaca menyerap inti informasi. Menggabungkan "
            f"referensi audio {clean_text(category_title.lower())} dengan tata letak halaman yang bersih, navigasi yang "
            f"jelas, serta dukungan fitur mendengarkan dan menerjemahkan bahasa akan memperluas jangkauan konten "
            f"ke audiens yang lebih beragam di berbagai perangkat.</p>"
        )
        ext_idx += 1
        if ext_idx > 120:
            break

    final_html = body_without_wordcount.replace(
        '<section class="faq-section" id="faq-section">',
        f'<section class="article-extended"><h3>Pendalaman Materi &amp; Studi Kasus {clean_text(title)}</h3>{"".join(extra_paragraphs)}</section>\n<section class="faq-section" id="faq-section">',
        1,
    )
    total_words = count_words_plain(final_html)
    final_html = final_html.replace("~3,000 Words", f"~{total_words:,} Words", 1)
    return final_html, total_words


def create_file(relative_path: str, content: str) -> None:
    target_path = OUTPUT_DIR / relative_path
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")


def generate_website() -> None:
    print(f"Memulai build situs {SITE_NAME} ke folder '{OUTPUT_DIR}/'...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. File Verifikasi, Ads.txt, Manifest, CNAME, dan Robots.txt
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
    create_file("manifest.json", json.dumps(manifest_data, indent=2))

    # 2. Stylesheet Responsif & Modern
    create_file(
        "assets/css/style.css",
        dedent("""\
        :root {
          --bg: #f1f5f9;
          --surface: #ffffff;
          --ink: #0f172a;
          --muted: #475569;
          --primary: #0d6efd;
          --primary-dark: #0a58ca;
          --border: #e2e8f0;
          --radius: 12px;
        }

        * { box-sizing: border-box; }
        html { scroll-behavior: smooth; }
        body {
          margin: 0;
          font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background: var(--bg);
          color: var(--ink);
          line-height: 1.75;
        }

        img { max-width: 100%; height: auto; display: block; border-radius: 8px; }
        a { color: var(--primary); text-decoration: none; }
        a:hover { text-decoration: underline; }

        .sr-only {
          position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px;
          overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0;
        }

        .gt-hidden-bar { text-align: right; padding: 0.25rem 1rem; background: #020617; font-size: 0.8rem; }

        /* Header & Dropdown Navbar */
        .site-header {
          position: sticky; top: 0; z-index: 1000;
          background: #0f172a; color: #f8fafc;
          border-bottom: 1px solid #1e293b;
        }
        .header-inner {
          max-width: 1280px; margin: 0 auto; padding: 0.75rem 1.25rem;
          display: flex; align-items: center; justify-content: space-between; gap: 1rem; flex-wrap: wrap;
        }
        .brand-area { display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; }
        .brand-link { display: inline-flex; align-items: center; gap: 0.5rem; color: #fff; font-weight: 800; font-size: 1.2rem; text-decoration: none; }
        .brand-badge { background: var(--primary); color: #fff; padding: 0.2rem 0.55rem; border-radius: 8px; }
        .nav-toggle {
          display: none; background: #1e293b; color: #fff; border: 1px solid #334155;
          border-radius: 8px; padding: 0.4rem 0.7rem; font-size: 1.1rem; cursor: pointer;
        }

        .nav-list { list-style: none; display: flex; align-items: center; gap: 0.4rem; margin: 0; padding: 0; flex-wrap: wrap; }
        .nav-list > li { position: relative; }
        .nav-list > li > a, .dropdown-btn {
          display: inline-flex; align-items: center; gap: 0.25rem;
          color: #e2e8f0; background: transparent; border: none;
          padding: 0.5rem 0.7rem; border-radius: 8px; font-size: 0.92rem; font-weight: 500; cursor: pointer;
        }
        .nav-list > li > a:hover, .dropdown-btn:hover { background: #1e293b; color: #fff; text-decoration: none; }

        .dropdown-menu {
          display: none; position: absolute; top: 100%; left: 0; min-width: 220px;
          background: #ffffff; color: var(--ink); border: 1px solid var(--border);
          border-radius: 10px; box-shadow: 0 12px 30px rgba(15, 23, 42, 0.16);
          padding: 0.45rem; z-index: 1200;
        }
        .dropdown-menu a {
          display: block; padding: 0.48rem 0.75rem; color: var(--ink); border-radius: 6px; font-size: 0.88rem;
        }
        .dropdown-menu a:hover { background: #eff6ff; color: var(--primary); text-decoration: none; }
        .has-dropdown.open .dropdown-menu,
        .has-dropdown:hover .dropdown-menu { display: block; }
        .dropdown-wide { min-width: 260px; max-height: 340px; overflow-y: auto; }

        .lang-select, .rate-select {
          background: #1e293b; color: #fff; border: 1px solid #334155;
          border-radius: 8px; padding: 0.42rem 0.65rem; font-size: 0.88rem; cursor: pointer;
        }

        .adsense-banner { max-width: 1280px; margin: 0.75rem auto 0; padding: 0 1.25rem; }

        /* Page Container */
        .page-container {
          max-width: 1280px; margin: 1.5rem auto; padding: 1.75rem;
          background: var(--surface); border-radius: var(--radius);
          border: 1px solid var(--border); box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
        }

        /* Article Layout */
        .article-layout {
          max-width: 1280px; margin: 1.5rem auto; padding: 0 1.25rem;
          display: grid; grid-template-columns: minmax(0, 1fr) 310px; gap: 1.5rem; align-items: start;
        }
        .article-main {
          background: var(--surface); border-radius: var(--radius);
          border: 1px solid var(--border); padding: 2rem;
          box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
        }
        .breadcrumb { display: flex; flex-wrap: wrap; gap: 0.45rem; font-size: 0.86rem; color: var(--muted); margin-bottom: 1rem; }
        .article-badges { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem; }
        .pill { background: #dbeafe; color: #1d4ed8; font-size: 0.78rem; font-weight: 700; padding: 0.2rem 0.65rem; border-radius: 999px; }
        .pill-muted { background: #f1f5f9; color: var(--muted); }
        .article-main h1 { font-size: clamp(1.65rem, 3vw, 2.35rem); line-height: 1.25; margin: 0.25rem 0 0.75rem; }
        .article-lead { font-size: 1.05rem; color: var(--muted); margin-bottom: 1.25rem; }

        /* Listen Bar */
        .listen-bar {
          display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.75rem;
          background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 0.85rem 1rem; margin-bottom: 1.5rem;
        }
        .listen-info span { display: block; font-size: 0.82rem; color: var(--muted); }
        .listen-controls { display: flex; flex-wrap: wrap; gap: 0.45rem; align-items: center; }
        .btn-listen, .btn-primary, .btn-secondary {
          border: none; border-radius: 8px; padding: 0.5rem 0.9rem; font-weight: 600; font-size: 0.88rem; cursor: pointer;
        }
        .btn-listen, .btn-primary { background: var(--primary); color: #fff; }
        .btn-listen:hover, .btn-primary:hover { background: var(--primary-dark); }
        .btn-secondary { background: #e2e8f0; color: var(--ink); }
        .btn-secondary:hover { background: #cbd5e1; }

        .article-hero-figure { margin: 0 0 1.5rem; }
        .article-hero-figure img { width: 100%; max-height: 460px; object-fit: cover; }
        figcaption { font-size: 0.84rem; color: var(--muted); margin-top: 0.45rem; }

        .toc-card {
          background: #f8fafc; border: 1px solid var(--border); border-radius: 10px;
          padding: 1rem 1.25rem; margin-bottom: 1.75rem;
        }
        .toc-card h2 { font-size: 1.05rem; margin: 0 0 0.5rem; }
        .toc-list { margin: 0; padding-left: 1.25rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.35rem 1rem; font-size: 0.92rem; }

        .article-content h2 { font-size: 1.5rem; margin-top: 2.2rem; padding-bottom: 0.35rem; border-bottom: 1px solid var(--border); }
        .article-content h3 { font-size: 1.22rem; margin-top: 1.5rem; color: #1e293b; }
        .article-content h4 { font-size: 1.05rem; margin-top: 1.15rem; color: #334155; }
        .article-content h5 { font-size: 0.96rem; margin-top: 1rem; color: #475569; }
        .article-content h6 { font-size: 0.88rem; margin-top: 0.85rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em; }

        .article-gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; margin: 1.75rem 0; }
        .article-gallery img { width: 100%; height: 210px; object-fit: cover; }

        .faq-section, .related-section, .contact-box, .article-extended { margin-top: 2.25rem; padding-top: 1.5rem; border-top: 1px solid var(--border); }
        .faq-grid, .related-grid, .cards-grid {
          display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem;
        }
        .faq-card, .related-card, .info-card {
          background: #f8fafc; border: 1px solid var(--border); border-radius: 10px; padding: 1rem;
        }
        .faq-card h4, .related-card h4 { margin: 0.35rem 0 0.45rem; font-size: 1rem; }
        .badge-cat { display: inline-block; font-size: 0.75rem; font-weight: 700; color: var(--primary); background: #eff6ff; padding: 0.15rem 0.55rem; border-radius: 999px; }

        /* Sidebar */
        .article-sidebar { position: sticky; top: 4.75rem; display: flex; flex-direction: column; gap: 1rem; }
        .sidebar-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.15rem; }
        .sidebar-card h3 { margin: 0 0 0.65rem; font-size: 1rem; }
        .sidebar-links { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0.45rem; font-size: 0.92rem; }
        .ad-label { display: block; font-size: 0.72rem; text-transform: uppercase; color: var(--muted); margin-bottom: 0.4rem; }

        /* Contact Form */
        .contact-form { display: flex; flex-direction: column; gap: 0.9rem; margin-top: 1rem; }
        .form-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.9rem; }
        .form-group { display: flex; flex-direction: column; gap: 0.35rem; }
        .form-group label { font-size: 0.88rem; font-weight: 600; }
        .form-group input, .form-group select, .form-group textarea {
          width: 100%; padding: 0.6rem 0.75rem; border: 1px solid #cbd5e1; border-radius: 8px;
          font-family: inherit; font-size: 0.92rem; background: #fff; color: var(--ink);
        }
        .form-status { font-size: 0.9rem; font-weight: 600; color: #15803d; }

        /* Footer */
        .site-footer { background: #0f172a; color: #cbd5e1; margin-top: 3rem; padding: 2.5rem 1.25rem 1.25rem; }
        .footer-grid { max-width: 1280px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1.75rem; }
        .footer-col h3 { color: #fff; font-size: 1rem; margin: 0 0 0.75rem; }
        .footer-col ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0.4rem; font-size: 0.9rem; }
        .footer-col a { color: #93c5fd; }
        .footer-bottom {
          max-width: 1280px; margin: 2rem auto 0; padding-top: 1rem;
          border-top: 1px solid #1e293b; text-align: center; font-size: 0.88rem; color: #94a3b8;
        }

        /* Responsive Breakpoints */
        @media (max-width: 960px) {
          .article-layout { grid-template-columns: 1fr; }
          .article-sidebar { position: static; }
        }

        @media (max-width: 768px) {
          .nav-toggle { display: inline-flex; }
          .main-nav { display: none; width: 100%; }
          .main-nav.open { display: block; }
          .nav-list { flex-direction: column; align-items: stretch; }
          .dropdown-menu { position: static; box-shadow: none; border: none; background: #1e293b; margin-top: 0.25rem; }
          .dropdown-menu a { color: #e2e8f0; }
          .dropdown-menu a:hover { background: #334155; color: #fff; }
          .article-main, .page-container { padding: 1.15rem; }
        }
        """),
    )

    # 3. JavaScript untuk Navbar Dropdown, Translate, Listen Article (TTS), & Contact Form
    create_file(
        "assets/js/site.js",
        dedent("""\
        (function () {
          // 1. Mobile nav & dropdown menus
          const navToggle = document.getElementById("navToggle");
          const mainNav = document.getElementById("mainNav");
          if (navToggle && mainNav) {
            navToggle.addEventListener("click", () => {
              const isOpen = mainNav.classList.toggle("open");
              navToggle.setAttribute("aria-expanded", String(isOpen));
            });
          }

          document.querySelectorAll(".has-dropdown .dropdown-btn").forEach((btn) => {
            btn.addEventListener("click", (e) => {
              e.preventDefault();
              const parent = btn.closest(".has-dropdown");
              const shouldOpen = !parent.classList.contains("open");
              document.querySelectorAll(".has-dropdown").forEach((item) => item.classList.remove("open"));
              if (shouldOpen) {
                parent.classList.add("open");
                btn.setAttribute("aria-expanded", "true");
              } else {
                btn.setAttribute("aria-expanded", "false");
              }
            });
          });

          document.addEventListener("click", (e) => {
            if (!e.target.closest(".has-dropdown")) {
              document.querySelectorAll(".has-dropdown").forEach((item) => item.classList.remove("open"));
            }
          });

          // 2. Language switcher synced with Google Translate cookie/combo
          const langSelect = document.getElementById("langSelect");
          function triggerGoogleTranslate(langCode) {
            const combo = document.querySelector(".goog-te-combo");
            if (combo) {
              combo.value = langCode;
              combo.dispatchEvent(new Event("change"));
              return true;
            }
            return false;
          }

          if (langSelect) {
            langSelect.addEventListener("change", () => {
              const targetLang = langSelect.value;
              document.cookie = `googtrans=/en/${targetLang}; path=/`;
              if (!triggerGoogleTranslate(targetLang)) {
                setTimeout(() => triggerGoogleTranslate(targetLang), 800);
              }
            });
          }

          // 3. Listen Article (Web Speech Synthesis API)
          const btnPlay = document.getElementById("btnListenPlay");
          const btnPause = document.getElementById("btnListenPause");
          const btnStop = document.getElementById("btnListenStop");
          const rateSelect = document.getElementById("listenRate");
          const statusEl = document.getElementById("listenStatus");
          const readSource = document.getElementById("articleReadBody") || document.querySelector("main");

          if (btnPlay && readSource && "speechSynthesis" in window) {
            btnPlay.addEventListener("click", () => {
              window.speechSynthesis.cancel();
              const cleanText = (readSource.innerText || "").replace(/\\s+/g, " ").trim();
              if (!cleanText) return;

              const utterance = new SpeechSynthesisUtterance(cleanText);
              utterance.rate = rateSelect ? parseFloat(rateSelect.value || "1") : 1;
              utterance.onstart = () => {
                if (statusEl) statusEl.textContent = "Sedang membacakan artikel...";
              };
              utterance.onend = () => {
                if (statusEl) statusEl.textContent = "Selesai dibacakan.";
              };
              utterance.onerror = () => {
                if (statusEl) statusEl.textContent = "Pemutar suara tidak tersedia di browser ini.";
              };
              window.speechSynthesis.speak(utterance);
            });

            if (btnPause) {
              btnPause.addEventListener("click", () => {
                if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
                  window.speechSynthesis.pause();
                  if (statusEl) statusEl.textContent = "Dijeda (Paused).";
                } else if (window.speechSynthesis.paused) {
                  window.speechSynthesis.resume();
                  if (statusEl) statusEl.textContent = "Melanjutkan pembacaan...";
                }
              });
            }

            if (btnStop) {
              btnStop.addEventListener("click", () => {
                window.speechSynthesis.cancel();
                if (statusEl) statusEl.textContent = "Dihentikan.";
              });
            }
          } else if (btnPlay && statusEl) {
            btnPlay.addEventListener("click", () => {
              statusEl.textContent = "Fitur Listen tidak didukung pada browser ini.";
            });
          }

          // 4. Contact Form handler
          document.querySelectorAll("#fastsongContactForm").forEach((form) => {
            form.addEventListener("submit", (e) => {
              e.preventDefault();
              const nameInput = form.querySelector('input[name="name"]');
              const statusBox = form.querySelector(".form-status");
              if (statusBox) {
                const sender = nameInput && nameInput.value ? nameInput.value : "Pengguna";
                statusBox.textContent = `Terima kasih, ${sender}. Pesan Anda telah tercatat di formulir kontak.`;
              }
              form.reset();
            });
          });
        })();
        """),
    )

    sitemap_urls = [f"{SITE_URL}/"]
    category_cards_html = []
    all_generated_articles = []  # (title, category_title, relative_path)

    # Siapkan daftar artikel terlebih dahulu agar setiap artikel punya "Artikel Terkait" yang relevan
    cat_keys = list(CATEGORIES_MACRO.keys())
    for c_idx, category_slug in enumerate(cat_keys):
        cat_title = category_slug.replace("-", " ").title()
        for i in range(1, ARTICLES_PER_CATEGORY + 1):
            rel_path = f"category/{category_slug}/article-{i}.html"
            art_title = f"{cat_title}: Panduan Lengkap, Strategi & Referensi #{i}"
            all_generated_articles.append((art_title, cat_title, rel_path))

    # 4. Generate Halaman Artikel & Halaman Indeks per Kategori
    for c_idx, category_slug in enumerate(cat_keys):
        target_count = CATEGORIES_MACRO[category_slug]
        cat_title = category_slug.replace("-", " ").title()
        cat_dir_rel = f"category/{category_slug}"
        cat_img = IMAGE_POOL[c_idx % len(IMAGE_POOL)]

        category_cards_html.append(
            dedent(f"""\
            <div class="info-card">
                <img src="{cat_img}" alt="{clean_text(cat_title)}" loading="lazy" onerror="this.src='{IMAGE_POOL[0]}'">
                <span class="badge-cat">{target_count} Items</span>
                <h3><a href="/{cat_dir_rel}/index.html">{clean_text(cat_title)}</a></h3>
                <p>Artikel mendalam, panduan penggunaan, serta referensi {clean_text(cat_title.lower())}.</p>
            </div>
            """)
        )

        cat_article_cards = []
        for i in range(1, ARTICLES_PER_CATEGORY + 1):
            article_rel = f"{cat_dir_rel}/article-{i}.html"
            article_url = f"{SITE_URL}/{article_rel}"
            sitemap_urls.append(article_url)

            article_title = f"{cat_title}: Panduan Lengkap, Strategi & Referensi #{i}"
            article_desc = (
                f"Artikel lengkap (~3000 kata) tentang {article_title} pada kategori {cat_title} "
                f"dengan struktur H1-H6, gambar, fitur Listen, terjemahan bahasa, dan artikel terkait."
            )

            # Pilih artikel terkait (dari kategori yang sama + kategori lain)
            same_cat = [
                item for item in all_generated_articles
                if item[1] == cat_title and item[2] != article_rel
            ]
            other_cat = [
                item for item in all_generated_articles
                if item[1] != cat_title
            ]
            rotated_other = other_cat[(c_idx * 3 + i) % max(1, len(other_cat)):] + other_cat[:(c_idx * 3 + i) % max(1, len(other_cat))]
            related_for_article = (same_cat + rotated_other)[:4]

            article_body_html, word_total = build_long_article_content(
                title=article_title,
                category_slug=category_slug,
                category_title=cat_title,
                article_index=i,
                target_count=target_count,
                related_items=related_for_article,
            )

            full_article_page = (
                get_header_html(
                    title=article_title,
                    description=article_desc,
                    keywords=f"{category_slug}, {cat_title.lower()}, artikel musik, royalty free, fastsong",
                    canonical_url=article_url,
                    og_type="article",
                )
                + get_navbar_html()
                + article_body_html
                + get_footer_html()
            )
            create_file(article_rel, full_article_page)

            cat_article_cards.append(
                dedent(f"""\
                <div class="info-card">
                    <span class="badge-cat">~{word_total:,} Words</span>
                    <h4><a href="/{article_rel}">{clean_text(article_title)}</a></h4>
                    <p>{clean_text(article_desc)}</p>
                </div>
                """)
            )

        # Halaman index kategori
        cat_index_rel = f"{cat_dir_rel}/index.html"
        cat_index_url = f"{SITE_URL}/{cat_index_rel}"
        sitemap_urls.append(cat_index_url)

        cat_index_html = (
            get_header_html(
                title=f"{cat_title} Articles",
                description=f"Kumpulan artikel dan panduan lengkap pada kategori {cat_title}.",
                keywords=f"{category_slug}, {cat_title.lower()}, artikel, fastsong",
                canonical_url=cat_index_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <nav class="breadcrumb">
                    <a href="/">Home</a><span>/</span><span>{clean_text(cat_title)}</span>
                </nav>
                <h1>Kategori: {clean_text(cat_title)}</h1>
                <p>Jelajahi artikel panduan lengkap pada kategori <strong>{clean_text(cat_title)}</strong> (target katalog: {target_count} item).</p>
                <div class="cards-grid">
                    {''.join(cat_article_cards)}
                </div>
                {get_contact_form_html(f"Kategori {cat_title}")}
            </main>
            """)
            + get_footer_html()
        )
        create_file(cat_index_rel, cat_index_html)

    # 5. Generate Halaman Tools
    tool_cards_html = []
    for t_idx, tool in enumerate(TOOLS_LIST):
        tool_slug = slugify(tool)
        tool_rel = f"tools/{tool_slug}.html"
        tool_url = f"{SITE_URL}/{tool_rel}"
        sitemap_urls.append(tool_url)

        if t_idx < 12:
            tool_cards_html.append(
                dedent(f"""\
                <div class="info-card">
                    <h3><a href="/{tool_rel}">{clean_text(tool)}</a></h3>
                    <p>Utilitas daring {clean_text(tool.lower())} untuk membantu alur kerja kreator.</p>
                </div>
                """)
            )

        tool_html = (
            get_header_html(
                title=f"{tool} - Online Tool",
                description=f"Gunakan {tool} secara gratis dan responsif di {SITE_NAME}.",
                keywords=f"{tool.lower()}, online tool, audio tool, fastsong",
                canonical_url=tool_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <nav class="breadcrumb">
                    <a href="/">Home</a><span>/</span><span>Tools</span><span>/</span><span>{clean_text(tool)}</span>
                </nav>
                <h1>{clean_text(tool)}</h1>
                <p>Halaman utilitas <strong>{clean_text(tool)}</strong> pada platform {SITE_NAME}.</p>
                <h2>Panduan Penggunaan</h2>
                <p>Pilih parameter sesuai kebutuhan proyek audio, konten, atau analisis Anda, lalu terapkan hasilnya pada alur kerja produksi.</p>
                {get_contact_form_html(f"Tool: {tool}")}
            </main>
            """)
            + get_footer_html()
        )
        create_file(tool_rel, tool_html)

    # 6. Generate Halaman Wajib (About Us, Contact Us, Terms of Service, Privacy Policy)
    mandatory_pages = {
        "company/about.html": (
            "About Us",
            "Tentang FASTSONG, misi platform, serta standar editorial dan referensi audio untuk kreator.",
            dedent(f"""\
            <h2>Tentang {SITE_NAME}</h2>
            <p>{SITE_NAME} ({DOMAIN}) hadir untuk menyediakan artikel panduan mendalam, kurasi kategori suara, serta berbagai utilitas web yang membantu kreator konten, editor, dan pengembang bekerja lebih efisien.</p>
            <h3>Komitmen Kualitas &amp; Aksesibilitas</h3>
            <p>Setiap halaman dirancang agar responsif di berbagai ukuran layar, mendukung pembacaan audio (Text-to-Speech), serta terjemahan multi bahasa agar dapat diakses oleh pembaca global.</p>
            """),
        ),
        "contact.html": (
            "Contact Us",
            "Hubungi tim FASTSONG melalui formulir kontak resmi untuk pertanyaan, kerja sama, dan dukungan.",
            dedent(f"""\
            <h2>Hubungi Kami</h2>
            <p>Silakan gunakan formulir kontak di bawah ini untuk menyampaikan pertanyaan, koreksi artikel, permohonan lisensi, maupun kerja sama dengan tim {SITE_NAME}.</p>
            """),
        ),
        "terms.html": (
            "Terms of Service",
            "Syarat dan ketentuan penggunaan layanan, artikel, dan tools di FASTSONG.",
            dedent(f"""\
            <h2>Syarat dan Ketentuan Layanan</h2>
            <p>Dengan mengakses dan menggunakan situs {SITE_NAME} ({SITE_URL}), Anda setuju untuk mematuhi ketentuan penggunaan yang berlaku serta menggunakan materi dan tools secara bertanggung jawab.</p>
            <h3>Penggunaan Konten &amp; Tautan</h3>
            <p>Artikel dan panduan bersifat informatif. Untuk aset audio atau tautan pihak ketiga, pengguna wajib memeriksa ketentuan lisensi masing-masing sumber sebelum publikasi komersial.</p>
            """),
        ),
        "privacy.html": (
            "Privacy Policy",
            "Kebijakan privasi FASTSONG mengenai pengelolaan data, cookie, analitik, dan iklan.",
            dedent(f"""\
            <h2>Kebijakan Privasi</h2>
            <p>{SITE_NAME} menghargai privasi pengunjung. Kami tidak meminta kata sandi sensitif melalui formulir kontak umum dan hanya menggunakan informasi yang diperlukan untuk meningkatkan pengalaman pengguna.</p>
            <h3>Cookie, Terjemahan &amp; Iklan</h3>
            <p>Situs ini dapat menggunakan layanan pihak ketiga seperti Google Translate dan Google AdSense yang mungkin menggunakan cookie sesuai preferensi peramban dan pengaturan privasi Anda.</p>
            """),
        ),
    }

    for page_rel, (p_title, p_desc, p_body) in mandatory_pages.items():
        page_url = f"{SITE_URL}/{page_rel}"
        sitemap_urls.append(page_url)
        page_html = (
            get_header_html(
                title=p_title,
                description=p_desc,
                keywords=f"{p_title.lower()}, {SITE_NAME.lower()}, kebijakan, kontak",
                canonical_url=page_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="page-container">
                <nav class="breadcrumb">
                    <a href="/">Home</a><span>/</span><span>{clean_text(p_title)}</span>
                </nav>
                <h1>{clean_text(p_title)}</h1>
                <p>{clean_text(p_desc)}</p>
                {p_body}
                {get_contact_form_html(p_title)}
            </main>
            """)
            + get_footer_html()
        )
        create_file(page_rel, page_html)

    # 7. Generate Halaman Utama (index.html)
    featured_article_cards = []
    for art_title, art_cat, art_path in all_generated_articles[:12]:
        featured_article_cards.append(
            dedent(f"""\
            <div class="info-card">
                <span class="badge-cat">{clean_text(art_cat)}</span>
                <h3><a href="/{clean_text(art_path)}">{clean_text(art_title)}</a></h3>
                <p>Artikel panjang (~3,000 kata) lengkap dengan heading H1-H6, gambar, fitur Listen, dan artikel terkait.</p>
            </div>
            """)
        )

    home_html = (
        get_header_html(
            title="Royalty Free Music, Articles & Creator Tools",
            description="Jelajahi artikel mendalam, kategori musik & suara, fitur Listen, terjemahan multi bahasa, dan tools kreatif di FASTSONG.",
            keywords="royalty free music, free music download, sound effects, artikel musik, fastsong",
            canonical_url=f"{SITE_URL}/",
        )
        + get_navbar_html()
        + dedent(f"""\
        <main class="page-container">
            <h1>{SITE_NAME} — Artikel, Musik &amp; Tools Kreator</h1>
            <p>Baca artikel panduan lengkap dengan struktur heading H1–H6, gambar ilustrasi, artikel terkait, fitur <strong>Listen</strong>, serta <strong>Translate multi bahasa</strong>.</p>

            <h2>Artikel Pilihan</h2>
            <div class="cards-grid">
                {''.join(featured_article_cards)}
            </div>

            <h2>Kategori Artikel</h2>
            <div class="cards-grid">
                {''.join(category_cards_html)}
            </div>

            <h2>Tools Kreator</h2>
            <div class="cards-grid">
                {''.join(tool_cards_html)}
            </div>

            {get_contact_form_html("Beranda FASTSONG")}
        </main>
        """)
        + get_footer_html()
    )
    create_file("index.html", home_html)

    # 8. Generate sitemap.xml
    url_entries = "\n".join(f"  <url><loc>{clean_text(u)}</loc></url>" for u in sitemap_urls)
    create_file(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}\n</urlset>\n',
    )

    print(f"Selesai! Total halaman pada sitemap.xml: {len(sitemap_urls)} (termasuk {len(all_generated_articles)} halaman artikel).")


if __name__ == "__main__":
    generate_website()
