from pathlib import Path
from textwrap import dedent
import json
import os
import re

# Konfigurasi Dasar Website
SITE_NAME = "FASTSONG"
SITE_URL = "https://fastsong.eu.org"
DOMAIN = "fastsong.eu.org"
ADSENSE_CLIENT = "ca-pub-9308517202792186"
OUTPUT_DIR = Path("dist")

# Kategori Artikel Makro & Global beserta jumlah target artikel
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

# Jumlah sampel artikel per kategori agar proses build cepat & stabil
ARTICLES_PER_CATEGORY = 3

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


def get_header_html(title: str, description: str, keywords: str, canonical_url: str) -> str:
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

        <!-- Open Graph / Social Share -->
        <meta property="og:title" content="{clean_text(title)} - {SITE_NAME}">
        <meta property="og:description" content="{clean_text(description)}">
        <meta property="og:url" content="{clean_text(canonical_url)}">
        <meta property="og:type" content="website">
        <meta property="og:image" content="{SITE_URL}/assets/img/meta-image.jpg">

        <!-- PWA Manifest -->
        <link rel="manifest" href="/manifest.json">
        <meta name="theme-color" content="#0d6efd">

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
    </head>
    <body>
    """)


def get_navbar_html() -> str:
    return dedent(f"""\
    <header class="site-header">
        <div class="logo-container">
            <a href="/"><span>{SITE_NAME}</span></a>
        </div>
        <nav class="main-nav" aria-label="Main navigation">
            <ul>
                <li><a href="/">Home</a></li>
                <li><a href="/tools/playlist-generator.html">Playlist Generator</a></li>
                <li><a href="/tools/genre-finder.html">Genre Finder</a></li>
                <li><a href="/tools/practice-timer.html">Practice Timer</a></li>
                <li><a href="/tools/pitch-pipe.html">Pitch Pipe</a></li>
                <li><a href="/company/about.html">About</a></li>
                <li><a href="/contact.html">Contact</a></li>
                <li><a href="/terms.html">Terms</a></li>
                <li><a href="/privacy.html">Privacy Policy</a></li>
            </ul>
        </nav>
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


def get_footer_html() -> str:
    return dedent(f"""\
    <footer class="site-footer">
        <div class="footer-grid">
            <div class="footer-col">
                <h3>{SITE_NAME}</h3>
                <p>Platform musik bebas royalti, efek suara, dan utilitas audio untuk kreator konten.</p>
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
                <h3>Legal & Sitemap</h3>
                <ul>
                    <li><a href="/">Home</a></li>
                    <li><a href="/company/about.html">About Us</a></li>
                    <li><a href="/sitemap.xml">Sitemap XML</a></li>
                    <li><a href="/robots.txt">Robots TXT</a></li>
                    <li><a href="/contact.html">Contact Us</a></li>
                    <li><a href="/privacy.html">Privacy Policy</a></li>
                    <li><a href="/terms.html">Terms of Service</a></li>
                </ul>
            </div>
        </div>
        <div class="footer-bottom">
            <p>&copy; <a href="{SITE_URL}">{SITE_NAME}</a> - All Rights Reserved - Powered by <a href="https://relmusic.github.io">Relmusic</a></p>
        </div>
    </footer>
    </body>
    </html>
    """)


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
        "background_color": "#ffffff",
        "theme_color": "#0d6efd",
    }
    create_file("manifest.json", json.dumps(manifest_data, indent=2))

    # CSS dasar agar halaman tidak polos
    create_file(
        "assets/css/style.css",
        dedent("""\
        body { font-family: system-ui, -apple-system, sans-serif; margin: 0; line-height: 1.6; color: #1e293b; background: #f8fafc; }
        .site-header { background: #0f172a; color: #fff; padding: 1rem 1.5rem; display: flex; flex-wrap: wrap; gap: 1rem; align-items: center; justify-content: space-between; }
        .site-header a { color: #e2e8f0; text-decoration: none; font-size: 0.95rem; }
        .main-nav ul { list-style: none; display: flex; flex-wrap: wrap; gap: 1rem; margin: 0; padding: 0; }
        .container { max-width: 1024px; margin: 2rem auto; padding: 0 1.25rem; background: #fff; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); padding-top: 1.5rem; padding-bottom: 2rem; }
        .category-list, .article-list, .tool-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1rem; margin-top: 1rem; }
        .card { border: 1px solid #e2e8f0; border-radius: 6px; padding: 1rem; background: #fff; }
        .card a { display: inline-block; margin-top: 0.5rem; color: #0d6efd; font-weight: 600; text-decoration: none; }
        .site-footer { background: #0f172a; color: #cbd5e1; padding: 2rem 1.5rem; margin-top: 3rem; }
        .site-footer a { color: #93c5fd; text-decoration: none; }
        .footer-grid { max-width: 1024px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1.5rem; }
        .footer-bottom { max-width: 1024px; margin: 1.5rem auto 0; padding-top: 1rem; border-top: 1px solid #334155; text-align: center; font-size: 0.9rem; }
        """),
    )

    sitemap_urls = [f"{SITE_URL}/"]
    category_cards_html = []
    featured_article_links = []

    # 2. Generate Halaman Artikel & Halaman Indeks per Kategori
    for category_slug, target_count in CATEGORIES_MACRO.items():
        cat_title = category_slug.replace("-", " ").title()
        cat_dir_rel = f"category/{category_slug}"
        category_cards_html.append(
            f'<div class="card"><strong>{clean_text(cat_title)}</strong>'
            f'<p>Target katalog: {target_count} item</p>'
            f'<a href="/{cat_dir_rel}/index.html">Buka Kategori →</a></div>'
        )

        cat_article_items = []
        for i in range(1, ARTICLES_PER_CATEGORY + 1):
            article_rel = f"{cat_dir_rel}/article-{i}.html"
            article_url = f"{SITE_URL}/{article_rel}"
            sitemap_urls.append(article_url)

            article_title = f"{cat_title} Guide & Free Download #{i}"
            article_desc = f"Panduan lengkap {cat_title.lower()} bagian #{i} beserta FAQ dan referensi penggunaan."

            article_html = (
                get_header_html(
                    article_title,
                    article_desc,
                    f"{category_slug}, music, royalty free, fastsong",
                    article_url,
                )
                + get_navbar_html()
                + dedent(f"""\
                <main class="container article-page">
                    <p><a href="/">Home</a> / <a href="/{cat_dir_rel}/index.html">{clean_text(cat_title)}</a></p>
                    <h1>{clean_text(article_title)}</h1>
                    <p><strong>Kategori:</strong> {clean_text(cat_title)} | <strong>Edisi:</strong> #{i}</p>
                    <h2>Ringkasan &amp; Panduan</h2>
                    <p>Artikel ini membahas penerapan <strong>{clean_text(cat_title)}</strong> untuk kebutuhan produksi audio, video, podcast, dan konten digital modern.</p>
                    <p>Pilih karakter suara, tempo, serta suasana yang selaras dengan alur cerita agar pesan utama tersampaikan dengan jelas tanpa mengganggu narasi.</p>
                    <h2>Pertanyaan Umum (FAQ)</h2>
                    <ul>
                        <li><strong>Apakah materi pada kategori {clean_text(cat_title)} bisa dipakai untuk proyek konten?</strong> Ya, pastikan selalu menyesuaikan dengan ketentuan lisensi yang tercantum pada sumber audio.</li>
                        <li><strong>Bagaimana cara melihat artikel atau kategori lainnya?</strong> Kembali ke <a href="/{cat_dir_rel}/index.html">halaman {clean_text(cat_title)}</a> atau <a href="/">beranda utama</a>.</li>
                    </ul>
                    <h2>Kesimpulan</h2>
                    <p>Penggunaan <strong>{clean_text(cat_title)}</strong> yang terstruktur membantu meningkatkan kualitas produksi dan pengalaman pendengar secara konsisten.</p>
                </main>
                """)
                + get_footer_html()
            )
            create_file(article_rel, article_html)

            link_html = f'<li><a href="/{article_rel}">{clean_text(article_title)}</a></li>'
            cat_article_items.append(link_html)
            if i == 1:
                featured_article_links.append(link_html)

        # Halaman index tiap kategori
        cat_index_rel = f"{cat_dir_rel}/index.html"
        cat_index_url = f"{SITE_URL}/{cat_index_rel}"
        sitemap_urls.append(cat_index_url)

        cat_index_html = (
            get_header_html(
                f"{cat_title} Articles",
                f"Daftar artikel dan panduan pada kategori {cat_title}.",
                f"{category_slug}, articles, music, fastsong",
                cat_index_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="container category-page">
                <p><a href="/">Home</a> / {clean_text(cat_title)}</p>
                <h1>{clean_text(cat_title)}</h1>
                <p>Pilih artikel di bawah ini untuk membaca panduan lengkap:</p>
                <ul>
                    {''.join(cat_article_items)}
                </ul>
            </main>
            """)
            + get_footer_html()
        )
        create_file(cat_index_rel, cat_index_html)

    # 3. Generate Halaman Tools
    tool_cards_html = []
    for tool in TOOLS_LIST[:9]:
        tool_slug = slugify(tool)
        tool_cards_html.append(
            f'<div class="card"><strong>{clean_text(tool)}</strong>'
            f'<p>Utilitas daring {clean_text(tool.lower())} untuk kreator.</p>'
            f'<a href="/tools/{tool_slug}.html">Buka Tool →</a></div>'
        )

    for tool in TOOLS_LIST:
        tool_slug = slugify(tool)
        tool_rel = f"tools/{tool_slug}.html"
        tool_url = f"{SITE_URL}/{tool_rel}"
        sitemap_urls.append(tool_url)

        tool_html = (
            get_header_html(
                f"{tool} - Online Tool",
                f"Gunakan {tool} secara gratis di {SITE_NAME}.",
                f"{tool.lower()}, online tool, fastsong",
                tool_url,
            )
            + get_navbar_html()
            + dedent(f"""\
            <main class="container tool-page">
                <p><a href="/">Home</a> / Tools / {clean_text(tool)}</p>
                <h1>{clean_text(tool)}</h1>
                <p>Halaman utilitas untuk <strong>{clean_text(tool)}</strong>.</p>
                <h2>Cara Menggunakan</h2>
                <p>Tentukan kebutuhan proyek audio atau konten Anda, lalu sesuaikan parameter sesuai alur kerja produksi.</p>
            </main>
            """)
            + get_footer_html()
        )
        create_file(tool_rel, tool_html)

    # 4. Generate Halaman Statis / Legal
    static_pages = {
        "contact.html": ("Contact Us", "Hubungi tim FASTSONG."),
        "terms.html": ("Terms of Service", "Syarat dan ketentuan penggunaan FASTSONG."),
        "privacy.html": ("Privacy Policy", "Kebijakan privasi pengguna FASTSONG."),
        "company/about.html": ("About Us", "Tentang platform FASTSONG."),
    }
    for page_rel, (p_title, p_desc) in static_pages.items():
        page_url = f"{SITE_URL}/{page_rel}"
        sitemap_urls.append(page_url)
        page_html = (
            get_header_html(p_title, p_desc, f"{p_title.lower()}, fastsong", page_url)
            + get_navbar_html()
            + dedent(f"""\
            <main class="container">
                <h1>{clean_text(p_title)}</h1>
                <p>{clean_text(p_desc)}</p>
                <p>Informasi resmi terkait {clean_text(p_title.lower())} untuk pengguna {SITE_NAME}.</p>
            </main>
            """)
            + get_footer_html()
        )
        create_file(page_rel, page_html)

    # 5. Generate Halaman Utama (index.html)
    home_html = (
        get_header_html(
            "Royalty Free Music & Audio Generator",
            "Jelajahi kategori musik bebas royalti, efek suara, artikel panduan, dan tools kreator di FASTSONG.",
            "royalty free music, free music download, sound effects, fastsong",
            f"{SITE_URL}/",
        )
        + get_navbar_html()
        + dedent(f"""\
        <main class="container">
            <h1>FASTSONG - Free Music, Articles &amp; Creator Tools</h1>
            <p>Akses artikel panduan, kategori suara, dan tools kreatif langsung dari satu tempat.</p>

            <h2>Artikel Terbaru</h2>
            <ul>
                {''.join(featured_article_links)}
            </ul>

            <h2>Kategori Artikel</h2>
            <div class="category-list">
                {''.join(category_cards_html)}
            </div>

            <h2>Tools Populer</h2>
            <div class="tool-grid">
                {''.join(tool_cards_html)}
            </div>
        </main>
        """)
        + get_footer_html()
    )
    create_file("index.html", home_html)

    # 6. Generate sitemap.xml
    url_entries = "\n".join(f"  <url><loc>{clean_text(u)}</loc></url>" for u in sitemap_urls)
    create_file(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{url_entries}\n</urlset>\n',
    )

    print(f"Selesai! Total halaman tercatat di sitemap.xml: {len(sitemap_urls)}")


if __name__ == "__main__":
    generate_website()
