from datetime import date
from pathlib import Path
import json
import re

SITE_NAME = "FASTSONG"
SITE_URL = "https://fastsong.eu.org"
OUTPUT_DIR = Path("dist")
API_DIR = OUTPUT_DIR / "api"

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
}

ARTICLES_PER_CATEGORY = 2  # Naikkan sesuai kebutuhan build
TARGET_ARTICLE_WORDS = 3000

IMAGE_POOL = [
    {
        "url": "https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&w=1200&q=80",
        "alt": "Perangkat produksi musik dan instrumen studio",
        "caption": "Ilustrasi studio dan eksplorasi audio.",
    },
    {
        "url": "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&w=1200&q=80",
        "alt": "Konsol mixing dan ruang kontrol audio",
        "caption": "Penyeimbangan dinamika dan frekuensi suara.",
    },
    {
        "url": "https://images.unsplash.com/photo-1516280440614-37939bbacd81?auto=format&fit=crop&w=1200&q=80",
        "alt": "Sesi rekaman dan produksi vokal/musik",
        "caption": "Alur kerja produksi konten audio-visual.",
    },
    {
        "url": "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?auto=format&fit=crop&w=1200&q=80",
        "alt": "Suasana panggung dan tata cahaya audio",
        "caption": "Energi panggung, ritme, dan emosi audiens.",
    },
    {
        "url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1200&q=80",
        "alt": "Headphone monitor untuk evaluasi detail suara",
        "caption": "Evaluasi detail audio menggunakan headphone monitor.",
    },
]

# Daftar video contoh (MP4 sample publik + poster gambar)
VIDEO_POOL = [
    {
        "title": "Demonstrasi Alur Audio & Ritme Konten",
        "mp4_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
        "poster": "https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&w=1200&q=80",
        "duration_sec": 15,
        "provider": "mp4",
    },
    {
        "title": "Transisi Visual & Penyelarasan Suasana",
        "mp4_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerEscapes.mp4",
        "poster": "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?auto=format&fit=crop&w=1200&q=80",
        "duration_sec": 15,
        "provider": "mp4",
    },
    {
        "title": "Studi Gerak, Jeda & Momentum Adegan",
        "mp4_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerFun.mp4",
        "poster": "https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?auto=format&fit=crop&w=1200&q=80",
        "duration_sec": 60,
        "provider": "mp4",
    },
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


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9\s-]", "", value)
    value = re.sub(r"[\s_-]+", "-", value)
    return value.strip("-")


def count_words_from_html(html_str: str) -> int:
    text_only = re.sub(r"<[^>]+>", " ", html_str)
    return len(re.findall(r"\b\w+\b", text_only))


def get_topics(cat_slug: str, cat_title: str) -> list[str]:
    topics = list(CATEGORY_TOPICS.get(cat_slug, []))
    while len(topics) < ARTICLES_PER_CATEGORY:
        idx = len(topics) + 1
        topics.append(f"Panduan {cat_title}: Strategi & Praktik Terbaik #{idx}")
    return topics[:ARTICLES_PER_CATEGORY]


def build_full_article_json(
    title: str,
    cat_slug: str,
    cat_title: str,
    index: int,
    target_count: int,
    related_items: list[dict[str, str]],
) -> dict:
    edition = date.today().isocalendar().week
    today_str = date.today().isoformat()
    art_slug = slugify(title)

    hero_img = IMAGE_POOL[(index + len(cat_slug)) % len(IMAGE_POOL)]
    mid_img_1 = IMAGE_POOL[(index + 1) % len(IMAGE_POOL)]
    mid_img_2 = IMAGE_POOL[(index + 2) % len(IMAGE_POOL)]

    primary_video = VIDEO_POOL[(index + len(cat_slug)) % len(VIDEO_POOL)]
    secondary_video = VIDEO_POOL[(index + 1) % len(VIDEO_POOL)]

    article_images = [
        {"role": "hero", **hero_img},
        {"role": "gallery-1", **mid_img_1},
        {"role": "gallery-2", **mid_img_2},
    ]

    article_videos = [
        {
            "id": f"vid-{art_slug}-1",
            "role": "primary",
            **primary_video,
        },
        {
            "id": f"vid-{art_slug}-2",
            "role": "companion",
            **secondary_video,
        },
    ]

    pillars = [
        ("Peran Strategis dalam Produksi Konten", "menentukan emosi awal, menjaga ritme visual, dan memperkuat daya ingat audiens pada detik-detik krusial"),
        ("Standar Kualitas Suara & Dinamika", "menyeimbangkan frekuensi rendah, tengah, dan tinggi agar tetap jernih di speaker ponsel maupun headphone studio"),
        ("Struktur Naratif & Transisi Adegan", "membangun ketegangan, jeda, dan klimaks yang selaras dengan alur cerita tanpa menabrak dialog atau voice-over"),
        ("Kepatuhan Lisensi & Keamanan Publikasi", "memastikan hak penggunaan, atribusi, dan distribusi lintas platform berjalan aman untuk proyek komersial maupun editorial"),
        ("Optimasi SEO, Metadata & Keterbacaan", "menyelaraskan judul, deskripsi, struktur heading H1-H6, dan tautan internal agar mudah ditemukan mesin pencari dan pembaca"),
    ]

    sections_data = []
    html_parts = []

    for sec_idx, (h2_text, focus_text) in enumerate(pillars, start=1):
        sec_id = f"bab-{sec_idx}-{slugify(h2_text)}"
        scenario = SCENARIOS[(sec_idx + index + edition) % len(SCENARIOS)]
        deliverable = DELIVERABLES[(sec_idx * 2 + index + edition) % len(DELIVERABLES)]
        pitfall = PITFALLS[(sec_idx + index * 2 + edition) % len(PITFALLS)]

        h3_1_title = f"Alur Implementasi {title}"
        h3_2_title = "Praktik Terbaik & Evaluasi Kualitas"
        h4_title = "Checklist Singkat Penerapan"
        h5_title = "Catatan Teknis Tambahan"
        h6_title = "Ringkasan Bagian"

        p1 = (
            f"Dalam pembahasan mengenai <strong>{title}</strong> pada kategori <strong>{cat_title}</strong> "
            f"(entri ke-{index} dari katalog {target_count:,} item, edisi #{edition}), inti utamanya adalah bagaimana "
            f"elemen audio mampu {focus_text}. Pada skenario {scenario}, keputusan terkait {cat_title.lower()} "
            f"sebaiknya sudah dirancang sejak tahap penyusunan naskah dan alur adegan."
        )
        p2 = (
            f"Ketika audiens menyimak materi yang mengangkat {title.lower()}, perhatian terbentuk dari keterpaduan "
            f"antara visual, tempo, dan karakter suara. Saat menyiapkan {deliverable}, materi {cat_title.lower()} "
            f"perlu dipilih sesuai fungsi: mengisi jeda suasana, menandai transisi, atau mempertegas poin utama."
        )
        p3 = (
            f"Dalam alur kerja berulang, standar yang jelas untuk {title.lower()} membantu menjaga konsistensi kualitas "
            f"dan mempercepat proses penyuntingan lintas proyek."
        )

        extra_paras = []
        for k in range(1, 6):
            sc_k = SCENARIOS[(sec_idx + k + edition) % len(SCENARIOS)]
            dl_k = DELIVERABLES[(sec_idx + k * 2 + edition) % len(DELIVERABLES)]
            pf_k = PITFALLS[(sec_idx * 2 + k + edition) % len(PITFALLS)]
            extra_paras.append(
                f"<p><strong>Analisis #{sec_idx}.{k} ({title} — {sc_k}):</strong> "
                f"Penerapan {cat_title.lower()} untuk {dl_k} menuntut perhatian pada durasi masuk, *fade*, "
                f"serta keseimbangan volume agar {focus_text.lower()}. Hindari masalah umum seperti {pf_k}, "
                f"dan uji hasil akhir pada perangkat speaker maupun headphone sebelum publikasi.</p>"
            )

        sec_html = (
            f'<section id="{sec_id}">'
            f"<h2>{h2_text}</h2>"
            f"<p>{p1}</p><p>{p2}</p><p>{p3}</p>"
            f"<h3>{h3_1_title}</h3>"
            f"<p>Mulailah dari kebutuhan utama pada {scenario} dan pilih aset {cat_title.lower()} yang mendukung {deliverable}.</p>"
            f"{''.join(extra_paras[:3])}"
            f"<h3>{h3_2_title}</h3>"
            f"<p>Lakukan evaluasi *A/B listening* dan pastikan kendala seperti {pitfall} telah ditangani.</p>"
            f"{''.join(extra_paras[3:])}"
            f"<h4>{h4_title}</h4>"
            f"<ul><li>Sesuaikan karakter {cat_title.lower()} dengan emosi {title}.</li>"
            f"<li>Jaga kejernihan suara utama atau narasi.</li>"
            f"<li>Periksa metadata dan tautan sebelum rilis.</li></ul>"
            f"<h5>{h5_title}</h5>"
            f"<p>Dokumentasikan format file, *loudness*, dan konteks penggunaan untuk {title}.</p>"
            f"<h6>{h6_title}</h6>"
            f"<p>{h2_text} menegaskan bahwa kualitas {title} bergantung pada ketepatan pemilihan suara dan evaluasi konsisten.</p>"
            f"</section>"
        )
        html_parts.append(sec_html)

        sections_data.append(
            {
                "id": sec_id,
                "h2": h2_text,
                "h3": [h3_1_title, h3_2_title],
                "h4": [h4_title],
                "h5": [h5_title],
                "h6": [h6_title],
            }
        )

    # Sisipkan blok media gambar & video di tengah artikel
    media_block_html = (
        f'<div class="article-media-embed">'
        f'<figure><img src="{mid_img_1["url"]}" alt="{mid_img_1["alt"]}"><figcaption>{mid_img_1["caption"]}</figcaption></figure>'
        f'<figure><img src="{mid_img_2["url"]}" alt="{mid_img_2["alt"]}"><figcaption>{mid_img_2["caption"]}</figcaption></figure>'
        f'<figure><video controls preload="metadata" poster="{primary_video["poster"]}" src="{primary_video["mp4_url"]}"></video>'
        f'<figcaption>Video: {primary_video["title"]}</figcaption></figure>'
        f"</div>"
    )

    combined_body_html = (
        f"<h1>{title}</h1>"
        f'<figure class="hero-media"><img src="{hero_img["url"]}" alt="{hero_img["alt"]}"><figcaption>{hero_img["caption"]}</figcaption></figure>'
        f"{html_parts[0]}{html_parts[1]}{media_block_html}{html_parts[2]}{html_parts[3]}{html_parts[4]}"
    )

    # Tambah paragraf ekstensi hingga mendekati TARGET_ARTICLE_WORDS (~3.000 kata)
    ext_idx = 1
    ext_paras = []
    while count_words_from_html(combined_body_html + "".join(ext_paras)) < TARGET_ARTICLE_WORDS:
        sc_e = SCENARIOS[(ext_idx + edition) % len(SCENARIOS)]
        dl_e = DELIVERABLES[(ext_idx + edition) % len(DELIVERABLES)]
        pf_e = PITFALLS[(ext_idx + edition) % len(PITFALLS)]
        ext_paras.append(
            f"<p><strong>Studi Kasus Lanjutan #{ext_idx} ({cat_title} — {sc_e}):</strong> "
            f"Dalam pengembangan materi bertema {title.lower()}, perhatian terhadap {dl_e} membantu menjaga "
            f"kualitas audio dan alur cerita tetap konsisten. Hindari {pf_e}, serta pastikan materi visual, "
            f"gambar, video, dan fitur pembacaan suara (Listen) tersaji rapi untuk pengguna.</p>"
        )
        ext_idx += 1
        if ext_idx > 160:
            break

    full_html = (
        combined_body_html
        + f'<section id="studi-kasus-lanjutan"><h3>Pendalaman &amp; Studi Kasus {title}</h3>{"".join(ext_paras)}</section>'
    )
    word_count = count_words_from_html(full_html)

    faq_list = [
        {
            "question": f"Bagaimana cara terbaik memulai topik {title}?",
            "answer": f"Mulailah dari kebutuhan utama proyek Anda, telusuri kategori {cat_title}, lalu uji beberapa opsi pada draft konten.",
        },
        {
            "question": f"Apakah panduan {title} cocok untuk kreator pemula maupun tim?",
            "answer": f"Ya, struktur pembahasan {cat_title} dirancang agar mudah diterapkan pemula sekaligus konsisten untuk alur kerja tim.",
        },
        {
            "question": "Bagaimana cara menggunakan fitur Listen pada artikel ini?",
            "answer": "Gunakan kontrol Listen (Play, Pause, Stop, dan kecepatan baca) untuk mendengarkan teks artikel melalui Text-to-Speech.",
        },
    ]

    return {
        "id": f"{cat_slug}-{art_slug}",
        "slug": art_slug,
        "title": title,
        "h1": title,
        "category": {
            "slug": cat_slug,
            "name": cat_title,
            "catalog_count": target_count,
            "url": f"{SITE_URL}/category/{cat_slug}/index.html",
        },
        "site": {
            "name": SITE_NAME,
            "url": SITE_URL,
        },
        "meta": {
            "description": f"Artikel lengkap tentang {title} dalam kategori {cat_title} di {SITE_NAME}.",
            "keywords": [title, cat_title, SITE_NAME, "audio", "musik", "artikel json"],
            "canonical_url": f"{SITE_URL}/category/{cat_slug}/{art_slug}.html",
            "json_url": f"{SITE_URL}/api/articles/{cat_slug}/{art_slug}.json",
            "published_date": today_str,
            "updated_date": today_str,
            "edition": edition,
            "word_count": word_count,
            "reading_time_minutes": max(1, round(word_count / 200)),
        },
        "listen": {
            "enabled": True,
            "engine": "Web Speech API (speechSynthesis)",
            "default_lang": "id-ID",
            "available_rates": [0.85, 1.0, 1.15, 1.3],
            "plain_text": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", full_html)).strip(),
        },
        "images": article_images,
        "videos": article_videos,
        "sections": sections_data,
        "content_html": full_html,
        "faq": faq_list,
        "related_articles": related_items,
    }


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    print(f"Menghasilkan artikel JSON penuh di '{API_DIR}/'...")

    # Kumpulkan daftar awal semua artikel agar related_articles bisa saling terhubung
    skeletons = []
    for cat_slug, target_count in CATEGORIES_MACRO.items():
        cat_title = cat_slug.replace("-", " ").title()
        topics = get_topics(cat_slug, cat_title)
        for idx, topic_title in enumerate(topics, start=1):
            art_slug = slugify(topic_title)
            skeletons.append(
                {
                    "slug": art_slug,
                    "title": topic_title,
                    "cat_slug": cat_slug,
                    "cat_title": cat_title,
                    "index": idx,
                    "target_count": target_count,
                    "json_rel_path": f"articles/{cat_slug}/{art_slug}.json",
                    "html_url": f"{SITE_URL}/category/{cat_slug}/{art_slug}.html",
                }
            )

    index_items = []
    for pos, item in enumerate(skeletons):
        related_candidates = [other for i, other in enumerate(skeletons) if i != pos]
        related_picked = [
            related_candidates[(pos + k * 3) % len(related_candidates)]
            for k in range(min(4, len(related_candidates)))
        ]
        related_payload = [
            {
                "slug": r["slug"],
                "title": r["title"],
                "category": r["cat_title"],
                "json_url": f"{SITE_URL}/api/{r['json_rel_path']}",
                "html_url": r["html_url"],
            }
            for r in related_picked
        ]

        full_article = build_full_article_json(
            title=item["title"],
            cat_slug=item["cat_slug"],
            cat_title=item["cat_title"],
            index=item["index"],
            target_count=item["target_count"],
            related_items=related_payload,
        )

        article_file = API_DIR / item["json_rel_path"]
        write_json(article_file, full_article)

        index_items.append(
            {
                "id": full_article["id"],
                "slug": full_article["slug"],
                "title": full_article["title"],
                "category": full_article["category"],
                "meta": full_article["meta"],
                "images": full_article["images"],
                "videos": full_article["videos"],
                "json_url": f"{SITE_URL}/api/{item['json_rel_path']}",
            }
        )
        print(f"  [OK] {article_file} ({full_article['meta']['word_count']:,} kata, {len(full_article['images'])} gambar, {len(full_article['videos'])} video)")

    write_json(
        API_DIR / "articles.json",
        {
            "site": SITE_NAME,
            "site_url": SITE_URL,
            "generated_date": date.today().isoformat(),
            "total_articles": len(index_items),
            "articles": index_items,
        },
    )
    print(f"Selesai! Indeks tersimpan di '{API_DIR / 'articles.json'}'.")


if __name__ == "__main__":
    main()
