from datetime import date
from pathlib import Path
from textwrap import dedent
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
import os
import re

SITE_NAME = "FASTSONG"
SITE_URL = "https://fastsong.eu.org"
OUTPUT_DIR = Path("dist")
API_OUT_DIR = OUTPUT_DIR / "api"

# Konfigurasi API eksternal (isi lewat environment variable atau langsung di bawah)
# Contoh endpoint yang mengembalikan daftar item JSON:
# GNews / NewsAPI / REST endpoint milik Anda
API_ENDPOINT = os.getenv("ARTICLE_API_URL", "").strip()
API_KEY = os.getenv("ARTICLE_API_KEY", "").strip()
API_QUERY = os.getenv("ARTICLE_API_QUERY", "music audio production").strip()
TARGET_ARTICLE_WORDS = 3000

DEFAULT_IMAGE = "https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&w=1200&q=80"
DEFAULT_VIDEO = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"

# Data awal siap pakai jika API_ENDPOINT kosong atau sedang tidak terjangkau
FALLBACK_ITEMS = [
    {
        "title": "Menyusun Latar Piano & Synth Tanpa Menabrak Narasi",
        "category": "Instrumental Music",
        "summary": "Panduan menyeimbangkan musik latar instrumental agar dialog atau voice-over tetap jelas.",
        "image": "https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&w=1200&q=80",
        "video": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
        "source_url": "https://fastsong.eu.org/",
    },
    {
        "title": "Membuat Potongan Loop Mulus Tanpa Klik di Titik Sambung",
        "category": "Loops",
        "summary": "Teknik menyelaraskan titik awal, akhir, dan transien agar loop terdengar alami berulang kali.",
        "image": "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&w=1200&q=80",
        "video": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
        "source_url": "https://fastsong.eu.org/",
    },
    {
        "title": "Memperkuat Aksi Visual dengan Sound Effect yang Terukur",
        "category": "Sound Effects",
        "summary": "Cara memilih dan menempatkan efek suara agar mendukung transisi serta emosi tayangan.",
        "image": "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?auto=format&fit=crop&w=1200&q=80",
        "video": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4",
        "source_url": "https://fastsong.eu.org/",
    },
]


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-") or "artikel"


def count_words(html_str: str) -> int:
    text = re.sub(r"<[^>]+>", " ", html_str)
    return len(re.findall(r"\b\w+\b", text))


def fetch_items_from_api() -> list[dict]:
    """Mengambil item dari API JSON eksternal; jatuh ke FALLBACK_ITEMS bila belum dikonfigurasi."""
    if not API_ENDPOINT:
        print("[INFO] API_ENDPOINT belum diisi. Memakai data siap pakai bawaan.")
        return FALLBACK_ITEMS

    params = {}
    if API_QUERY:
        params["q"] = API_QUERY
    if API_KEY:
        params["apikey"] = API_KEY

    url = f"{API_ENDPOINT}?{urlencode(params)}" if params else API_ENDPOINT
    headers = {"User-Agent": f"{SITE_NAME}-ArticleGenerator/1.0"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[WARN] Gagal mengambil dari API ({exc}). Memakai data bawaan.")
        return FALLBACK_ITEMS

    # Normalisasi berbagai bentuk respons API (articles, items, data, atau list langsung)
    raw_list = []
    if isinstance(payload, list):
        raw_list = payload
    elif isinstance(payload, dict):
        for key in ("articles", "items", "data", "results"):
            if isinstance(payload.get(key), list):
                raw_list = payload[key]
                break

    normalized = []
    for row in raw_list:
        if not isinstance(row, dict):
            continue
        title = (row.get("title") or row.get("name") or "").strip()
        if not title:
            continue
        summary = (
            row.get("description")
            or row.get("summary")
            or row.get("content")
            or f"Pembahasan mendalam mengenai {title}."
        ).strip()
        image = (row.get("image") or row.get("urlToImage") or DEFAULT_IMAGE).strip()
        video = (row.get("video") or DEFAULT_VIDEO).strip()
        category = (row.get("category") or "Audio & Media").strip()
        source_url = (row.get("url") or row.get("link") or SITE_URL).strip()
        normalized.append(
            {
                "title": title,
                "category": category,
                "summary": summary,
                "image": image,
                "video": video,
                "source_url": source_url,
            }
        )

    return normalized if normalized else FALLBACK_ITEMS


def expand_article_html(item: dict, related: list[dict]) -> tuple[str, int]:
    title = item["title"]
    category = item["category"]
    summary = item["summary"]
    image = item["image"]
    video = item["video"]
    source_url = item["source_url"]

    pillars = [
        ("Ringkasan Topik & Konteks Utama", "memahami inti bahasan, relevansi bagi kreator, dan arah penerapan praktisnya"),
        ("Langkah Implementasi Teknis", "menata struktur produksi, kualitas keluaran, serta alur kerja yang efisien"),
        ("Evaluasi Kualitas & Kendala Umum", "menguji hasil pada berbagai perangkat dan mencegah kesalahan yang sering terjadi"),
        ("Strategi Distribusi, SEO & Aksesibilitas", "menyiapkan metadata, tautan internal, serta fitur Listen agar mudah diakses"),
    ]

    sections_html = []
    for idx, (h2_title, focus) in enumerate(pillars, start=1):
        sec_id = f"bagian-{idx}-{slugify(h2_title)}"
        paras = []
        for p_num in range(1, 7):
            paras.append(
                f"<p><strong>Poin {idx}.{p_num} ({title}):</strong> Dalam konteks kategori <strong>{category}</strong>, "
                f"fokus pada aspek {focus} membantu tim menyusun hasil yang lebih terukur. Ringkasan acuan awal: "
                f"<em>{summary}</em>. Menyesuaikan detail tempo, kejelasan informasi, serta kesiapan aset pendukung "
                f"memastikan materi tetap relevan di berbagai kanal publikasi.</p>"
            )

        sections_html.append(
            f'<section id="{sec_id}">'
            f"<h2>{h2_title}</h2>"
            f"{''.join(paras[:3])}"
            f"<h3>Penerapan Praktis {title}</h3>"
            f"{''.join(paras[3:])}"
            f"<h4>Checklist Singkat</h4>"
            f"<ul><li>Pastikan tujuan utama konten selaras dengan topik {title}.</li>"
            f"<li>Uji kejernihan audio dan tampilan visual sebelum rilis.</li>"
            f"<li>Periksa tautan referensi serta metadata halaman.</li></ul>"
            f"<h5>Catatan Referensi</h5>"
            f'<p>Sumber acuan terkait: <a href="{source_url}" target="_blank" rel="noopener noreferrer">{source_url}</a>.</p>'
            f"<h6>Ringkasan Sub-Bagian</h6>"
            f"<p>{h2_title} menekankan konsistensi eksekusi dan evaluasi berkelanjutan.</p>"
            f"</section>"
        )

    related_html = "".join(
        f'<li><a href="/articles/{r["slug"]}.html">{r["title"]}</a> ({r["category"]})</li>'
        for r in related
    )

    base_html = dedent(f"""\
    <article class="auto-article">
        <header>
            <p class="cat-label">{category} • {date.today().isoformat()}</p>
            <h1 id="articleTitle">{title}</h1>
            <p class="lead">{summary}</p>
        </header>

        <div class="listen-bar">
            <button type="button" id="btnPlay">▶ Listen</button>
            <button type="button" id="btnStop">⏹ Stop</button>
            <span id="listenStatus">Siap dibacakan</span>
        </div>

        <figure>
            <img src="{image}" alt="{title}" loading="lazy">
            <figcaption>{title} — {category}</figcaption>
        </figure>

        <div id="articleContent">
            {sections_html[0]}
            {sections_html[1]}
            <figure>
                <video controls preload="metadata" poster="{image}" src="{video}"></video>
                <figcaption>Video pendukung untuk topik {title}</figcaption>
            </figure>
            {sections_html[2]}
            {sections_html[3]}
        </div>

        <section class="related">
            <h2>Artikel Terkait</h2>
            <ul>{related_html}</ul>
        </section>
    </article>
    """)

    ext_idx = 1
    ext_blocks = []
    while count_words(base_html + "".join(ext_blocks)) < TARGET_ARTICLE_WORDS:
        ext_blocks.append(
            f"<p><strong>Pendalaman #{ext_idx} ({category}):</strong> Penerapan {title} secara konsisten "
            f"memerlukan peninjauan ulang terhadap struktur informasi, kualitas media gambar dan video, serta "
            f"kenyamanan pembaca saat menggunakan fitur Listen maupun navigasi artikel terkait.</p>"
        )
        ext_idx += 1
        if ext_idx > 160:
            break

    final_html = base_html.replace(
        '<section class="related">',
        f'<section class="deep-dive"><h3>Pendalaman Materi {title}</h3>{"".join(ext_blocks)}</section>\n<section class="related">',
        1,
    )
    return final_html, count_words(final_html)


def wrap_html_page(title: str, article_html: str) -> str:
    return dedent(f"""\
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{title} - {SITE_NAME}</title>
        <style>
            body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.7; background: #0f172a; color: #f8fafc; }}
            a {{ color: #38bdf8; }}
            img, video {{ max-width: 100%; border-radius: 8px; display: block; }}
            .listen-bar {{ display: flex; gap: 0.5rem; align-items: center; background: #1e293b; padding: 0.75rem 1rem; border-radius: 8px; margin: 1rem 0; }}
            button {{ background: #38bdf8; color: #0f172a; border: none; padding: 0.45rem 0.8rem; border-radius: 6px; font-weight: 600; cursor: pointer; }}
        </style>
    </head>
    <body>
        {article_html}
        <script>
            const btnPlay = document.getElementById("btnPlay");
            const btnStop = document.getElementById("btnStop");
            const statusEl = document.getElementById("listenStatus");
            const bodyEl = document.getElementById("articleContent");
            if (btnPlay && bodyEl && "speechSynthesis" in window) {{
                btnPlay.addEventListener("click", () => {{
                    window.speechSynthesis.cancel();
                    const text = bodyEl.innerText.replace(/\\s+/g, " ").trim();
                    const chunks = text.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [text];
                    chunks.forEach((c, i) => {{
                        const u = new SpeechSynthesisUtterance(c.trim());
                        u.lang = "id-ID";
                        if (i === 0) u.onstart = () => statusEl.textContent = "Membacakan...";
                        if (i === chunks.length - 1) u.onend = () => statusEl.textContent = "Selesai.";
                        window.speechSynthesis.speak(u);
                    }});
                }});
                btnStop.addEventListener("click", () => {{
                    window.speechSynthesis.cancel();
                    statusEl.textContent = "Dihentikan.";
                }});
            }}
        </script>
    </body>
    </html>
    """)


def run() -> None:
    items = fetch_items_from_api()
    prepared = []
    for idx, row in enumerate(items, start=1):
        s = f"{slugify(row['title'])}-{idx}"
        prepared.append({**row, "slug": s})

    api_index = []
    for pos, item in enumerate(prepared):
        related = [other for i, other in enumerate(prepared) if i != pos][:4]
        art_html, wc = expand_article_html(item, related)

        html_file = OUTPUT_DIR / "articles" / f"{item['slug']}.html"
        html_file.parent.mkdir(parents=True, exist_ok=True)
        html_file.write_text(wrap_html_page(item["title"], art_html), encoding="utf-8")

        json_payload = {
            "slug": item["slug"],
            "title": item["title"],
            "category": item["category"],
            "summary": item["summary"],
            "image": item["image"],
            "video": item["video"],
            "source_url": item["source_url"],
            "word_count": wc,
            "generated_date": date.today().isoformat(),
            "related_articles": [
                {"slug": r["slug"], "title": r["title"], "category": r["category"]}
                for r in related
            ],
            "content_html": art_html,
        }
        json_file = API_OUT_DIR / "articles" / f"{item['slug']}.json"
        json_file.parent.mkdir(parents=True, exist_ok=True)
        json_file.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")

        api_index.append(
            {
                "slug": item["slug"],
                "title": item["title"],
                "category": item["category"],
                "image": item["image"],
                "video": item["video"],
                "word_count": wc,
                "html_path": f"/articles/{item['slug']}.html",
                "json_path": f"/api/articles/{item['slug']}.json",
            }
        )
        print(f"[OK] {item['slug']} (~{wc:,} kata)")

    API_OUT_DIR.mkdir(parents=True, exist_ok=True)
    (API_OUT_DIR / "articles.json").write_text(
        json.dumps(
            {
                "site": SITE_NAME,
                "site_url": SITE_URL,
                "generated_date": date.today().isoformat(),
                "total": len(api_index),
                "articles": api_index,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Selesai. Output tersimpan di '{OUTPUT_DIR}/'.")


if __name__ == "__main__":
    run()
