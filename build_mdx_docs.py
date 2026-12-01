from pathlib import Path
import json
import re
import frontmatter
import markdown

ROOT_DIR = Path(__file__).parent
DIST_DIR = ROOT_DIR / "dist"
DOCS_JSON_PATH = ROOT_DIR / "docs.json"

def load_docs_json() -> dict:
    """Membaca konfigurasi Mintlify dari docs.json."""
    if not DOCS_JSON_PATH.exists():
        return {
            "name": "FASTSONG Docs",
            "colors": {"primary": "#2563eb"},
            "navigation": {"groups": []}
        }
    return json.loads(DOCS_JSON_PATH.read_text(encoding="utf-8"))

def parse_mintlify_jsx(mdx_content: str) -> str:
    """Mengonversi tag JSX khas Mintlify menjadi HTML bersih."""
    # <CardGroup cols={2}>
    def _card_group(m):
        attrs = m.group(1) or ""
        cols = re.search(r'cols=\{?(\d+)\}?', attrs)
        col_num = cols.group(1) if cols else "2"
        return f'<div class="mint-grid" style="--cols:{col_num};">\n{m.group(2)}\n</div>'

    mdx_content = re.sub(r'<CardGroup([^>]*)>(.*?)</CardGroup>', _card_group, mdx_content, flags=re.DOTALL)

    # <Card title="..." icon="..." href="...">
    def _card(m):
        attrs = m.group(1) or ""
        body = m.group(2).strip()
        title = (re.search(r'title="([^"]+)"', attrs) or [None, ""])[1]
        href_m = re.search(r'href="([^"]+)"', attrs)
        icon_m = re.search(r'icon="([^"]+)"', attrs)

        tag = "a" if href_m else "div"
        href_attr = f' href="{href_m.group(1)}"' if href_m else ""
        icon_html = f'<span class="mint-badge">{icon_m.group(1)}</span> ' if icon_m else ""
        return (
            f'<{tag}{href_attr} class="mint-card">'
            f'<div class="mint-card-title">{icon_html}{title}</div>'
            f'<div class="mint-card-desc">{body}</div>'
            f'</{tag}>'
        )

    mdx_content = re.sub(r'<Card([^>]*)>(.*?)</Card>', _card, mdx_content, flags=re.DOTALL)

    # Callout boxes: <Note>, <Tip>, <Info>, <Warning>, <Check>
    for tag in ["Note", "Tip", "Info", "Warning", "Check"]:
        mdx_content = re.sub(
            rf'<{tag}[^>]*>(.*?)</{tag}>',
            lambda m, t=tag.lower(): f'<div class="mint-callout mint-{t}"><strong>{t.upper()}:</strong> {m.group(1).strip()}</div>',
            mdx_content,
            flags=re.DOTALL
        )

    # <Accordion title="...">
    mdx_content = re.sub(
        r'<Accordion\s+title="([^"]+)"[^>]*>(.*?)</Accordion>',
        r'<details class="mint-accordion"><summary>\1</summary><div class="mint-acc-body">\2</div></details>',
        mdx_content,
        flags=re.DOTALL
    )

    # <Frame> & <CodeGroup>
    mdx_content = re.sub(r'<Frame[^>]*>(.*?)</Frame>', r'<figure class="mint-frame">\1</figure>', mdx_content, flags=re.DOTALL)
    mdx_content = re.sub(r'<CodeGroup[^>]*>(.*?)</CodeGroup>', r'<div class="mint-codegroup">\1</div>', mdx_content, flags=re.DOTALL)

    return mdx_content

def build_navigation(docs_cfg: dict, active_slug: str) -> str:
    """Membuat menu sidebar dari navigation di docs.json."""
    nav = docs_cfg.get("navigation", {})
    groups = list(nav.get("groups", []))
    for tab in nav.get("tabs", []):
        groups.extend(tab.get("groups", []))

    items = []
    for grp in groups:
        grp_title = grp.get("group", "Dokumentasi")
        items.append(f'<div class="nav-heading">{grp_title}</div><ul>')
        for page in grp.get("pages", []):
            if isinstance(page, str):
                url = "/docs/index.html" if page == "index" else f"/docs/{page}.html"
                label = page.split("/")[-1].replace("-", " ").title()
                cls = ' class="active"' if page == active_slug else ""
                items.append(f'<li><a href="{url}"{cls}>{label}</a></li>')
        items.append("</ul>")
    return "\n".join(items)

def render_page(title: str, desc: str, html_body: str, docs_cfg: dict, active_slug: str) -> str:
    site_name = docs_cfg.get("name", "FASTSONG")
    primary = docs_cfg.get("colors", {}).get("primary", "#2563eb")
    sidebar = build_navigation(docs_cfg, active_slug)

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} — {site_name}</title>
  <meta name="description" content="{desc}" />
  <link rel="stylesheet" href="/fastsong-top.css" />
  <style>
    :root {{ --primary: {primary}; --border: #e2e8f0; --text: #0f172a; --muted: #64748b; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; color: var(--text); line-height: 1.65; }}
    .top-nav {{ display: flex; justify-content: space-between; align-items: center; padding: 0.85rem 1.5rem; border-bottom: 1px solid var(--border); position: sticky; top: 0; background: #fff; z-index: 10; }}
    .top-nav a {{ text-decoration: none; color: var(--text); font-weight: 600; }}
    .top-nav a.brand {{ color: var(--primary); font-size: 1.15rem; font-weight: 800; }}
    .wrap {{ display: flex; max-width: 1240px; margin: 0 auto; }}
    .side {{ width: 250px; flex-shrink: 0; border-right: 1px solid var(--border); padding: 1.25rem; min-height: calc(100vh - 58px); }}
    .nav-heading {{ font-size: 0.75rem; font-weight: 700; text-transform: uppercase; color: var(--muted); margin: 1rem 0 0.4rem; }}
    .side ul {{ list-style: none; padding: 0; margin: 0; }}
    .side li a {{ display: block; padding: 0.35rem 0.6rem; border-radius: 6px; text-decoration: none; color: var(--text); font-size: 0.92rem; }}
    .side li a:hover, .side li a.active {{ background: #eff6ff; color: var(--primary); font-weight: 600; }}
    .main {{ flex: 1; padding: 2rem; max-width: 840px; }}
    .mint-grid {{ display: grid; grid-template-columns: repeat(var(--cols, 2), minmax(0, 1fr)); gap: 1rem; margin: 1.25rem 0; }}
    .mint-card {{ display: block; padding: 1rem; border: 1px solid var(--border); border-radius: 10px; text-decoration: none; color: inherit; background: #f8fafc; }}
    .mint-card:hover {{ border-color: var(--primary); }}
    .mint-card-title {{ font-weight: 700; color: var(--primary); margin-bottom: 0.3rem; }}
    .mint-callout {{ padding: 0.85rem 1rem; border-left: 4px solid var(--primary); background: #f1f5f9; border-radius: 6px; margin: 1rem 0; }}
    .mint-warning {{ border-left-color: #f59e0b; background: #fffbeb; }}
    .mint-tip {{ border-left-color: #10b981; background: #ecfdf5; }}
    pre {{ background: #0f172a; color: #f8fafc; padding: 1rem; border-radius: 8px; overflow-x: auto; }}
    @media (max-width: 768px) {{
      .wrap {{ flex-direction: column; }}
      .side {{ width: 100%; border-right: none; border-bottom: 1px solid var(--border); min-height: auto; }}
      .mint-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header class="top-nav">
    <a href="/" class="brand">♪ FASTSONG</a>
    <nav style="display:flex;gap:1rem;">
      <a href="/">Beranda</a>
      <a href="/docs/index.html">Docs</a>
    </nav>
  </header>
  <div class="wrap">
    <aside class="side">{sidebar}</aside>
    <main class="main">
      <h1>{title}</h1>
      {f'<p style="color:var(--muted);font-size:1.05rem;">{desc}</p>' if desc else ''}
      {html_body}
    </main>
  </div>
  <script src="/fastsong-top.js"></script>
</body>
</html>"""

def build_mdx_docs():
    docs_cfg = load_docs_json()
    md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "attr_list"])
    mdx_out_dir = DIST_DIR / "docs"
    mdx_out_dir.mkdir(parents=True, exist_ok=True)

    for mdx_file in ROOT_DIR.rglob("*.mdx"):
        if "dist" in mdx_file.parts or any(p.startswith(".") for p in mdx_file.parts):
            continue

        rel_path = mdx_file.relative_to(ROOT_DIR)
        slug = str(rel_path.with_suffix("")).replace("\\", "/")

        post = frontmatter.load(mdx_file)
        title = post.metadata.get("title", rel_path.stem.replace("-", " ").title())
        desc = post.metadata.get("description", "")

        md.reset()
        html_body = md.convert(parse_mintlify_jsx(post.content))
        full_html = render_page(title, desc, html_body, docs_cfg, slug)

        target_file = mdx_out_dir / rel_path.with_suffix(".html")
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(full_html, encoding="utf-8")
        print(f"[MDX] Built: {rel_path} -> {target_file.relative_to(ROOT_DIR)}")

if __name__ == "__main__":
    build_mdx_docs()
