# FASTSONG — Static Site, JSON & API Article Generator

[![View Live Site](https://img.shields.io/badge/View-fastsong.eu.org-2563eb?style=for-the-badge&logo=googlechrome&logoColor=white)](https://fastsong.eu.org)
[![Download Source](https://img.shields.io/badge/Download-Source%20ZIP-16a34a?style=for-the-badge&logo=github&logoColor=white)](https://github.com/pawarta/fastsong-website/archive/refs/heads/main.zip)
[![Repository](https://img.shields.io/badge/GitHub-pawarta%2Ffastsong--website-181717?style=for-the-badge&logo=github)](https://github.com/pawarta/fastsong-website)

Generator artikel otomatis berbasis **Python** untuk situs **FASTSONG** (`https://fastsong.eu.org`). Skrip ini menghasilkan artikel panjang (~3.000 kata) berstruktur heading **H1–H6**, gambar, video, kontrol **Listen (Text-to-Speech)**, **artikel terkait**, **navbar dropdown**, **halaman kategori & tools**, **halaman wajib**, `robots.txt`, `sitemap.xml`, `ads.txt`, serta berkas **JSON** dan dukungan **API eksternal**.

> **Akses Cepat:**
> - **View (Live Website):** [https://fastsong.eu.org](https://fastsong.eu.org)
> - **Download (Unduh Kode Sumber ZIP):** [Unduh `main.zip`](https://github.com/pawarta/fastsong-website/archive/refs/heads/main.zip) · [Repositori GitHub](https://github.com/pawarta/fastsong-website)

---

## Ilustrasi & Alur Build

![Ilustrasi Static Site Generator](https://rizalconsulting.id/media/yootheme/cache/98/ilustrasi-static-page-generator-98a445e2.webp?src=images/2023/12/ilustrasi-static-page-generator.webp&thumbnail=610,610,&hash=6de1e0c5)

```text
[topics.json / API Eksternal]
              │
              ▼
┌───────────────────────────┐
│      auto_article_api.py  │ ──► Output HTML: dist/articles/<slug>.html (dengan fallback lokal)
└───────────────────────────┘
              │
              ▼
┌───────────────────────────┐
│       build_site.py       │ ──► Situs statis HTML, CSS/JS, kategori, tools, sitemap.xml, robots.txt
└───────────────────────────┘
              │
              ▼
┌───────────────────────────┐
│  build_articles_json.py   │ ──► Berkas JSON: dist/api/articles.json & per artikel
└───────────────────────────┘
