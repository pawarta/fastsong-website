from pathlib import Path
import json
import re
import frontmatter
import markdown

ROOT_DIR = Path(__file__).parent
DIST_DIR = ROOT_DIR / "dist"
DOCS_JSON_PATH = ROOT_DIR / "docs.json"
SNIPPETS_DIR = ROOT_DIR / "snippets"


def load_docs_json() -> dict:
    """Membaca konfigurasi Mintlify dari docs.json."""
    if not DOCS_JSON_PATH.exists():
        return {
            "name": "FASTSONG Docs",
            "colors": {"primary": "#2563eb"},
            "navigation": {"groups": []}
        }
    return json.loads(DOCS_JSON_PATH.read_text(encoding="utf-8"))


def resolve_snippets(mdx_content: str) -> str:
    """Menyisipkan konten dari folder snippets/ jika ada import MDX."""
    # Menghapus baris import standar lalu menyisipkan file snippet bila dipanggil sebagai <NamaSnippet />
    imports = dict(re.findall(r'import\s+(\w+)\s+from\s+["\'](?:\.?/)?snippets/([^"\']+)["\'];?', mdx_content))
    mdx_content = re.sub(r'^import\s+.*?;\s*$', '', mdx_content, flags=re.MULTILINE)

    for comp_name, rel_file in imports.items():
        snippet_path = SNIPPETS_DIR / rel_file
        if snippet_path.exists():
            snippet_raw = snippet_path.read_text(encoding="utf-8")
            mdx_content = re.sub(rf'<{comp_name}\s*/?>', snippet_raw, mdx_content)
    return mdx_content


def parse_mintlify_jsx(mdx_content: str, md_parser: markdown.Markdown) -> str:
    """Mengonversi tag JSX khas Mintlify menjadi elemen HTML interaktif."""
    mdx_content = resolve_snippets(mdx_content)

    # 1. <Tabs> dan <Tab title="...">
    def _replace_tabs(m):
        inner = m.group(1)
        tab_items = re.findall(r'<Tab\s+title="([^"]+)"[^>]*>(.*?)</Tab>', inner, flags=re.DOTALL)
        if not tab_items:
            return inner

        buttons = []
        panels = []
        for idx, (tab_title, tab_body) in enumerate(tab_items):
            active_cls = " active" if idx == 0 else ""
            display_style = "block" if idx == 0 else "none"
            md_parser.reset()
            rendered_body = md_parser.convert(tab_body.strip())
            buttons.append(
                f'<button type="button" class="mint-tab-btn{active_cls}" '
                f'onclick="switchMintTab(this, {idx})">{tab_title}</button>'
            )
            panels.append(
                f'<div class="mint-tab-panel" style="display:{display_style};">{rendered_body}</div>'
            )

        return (
            f'<div class="mint-tabs">'
            f'<div class="mint-tab-bar">{"".join(buttons)}</div>'
            f'<div class="mint-tab-contents">{"".join(panels)}</div>'
            f'</div>'
        )

    mdx_content = re.sub(r'<Tabs[^>]*>(.*?)</Tabs>', _replace_tabs, mdx_content, flags=re.DOTALL)

    # 2. <Steps> dan <Step title="...">
    def _replace_steps(m):
        inner = m.group(1)
        step_items = re.findall(r'<Step\s+title="([^"]+)"[^>]*>(.*?)</Step>', inner, flags=re.DOTALL)
        if not step_items:
            return inner

        steps_html = ['<div class="mint-steps">']
        for idx, (step_title, step_body) in enumerate(step_items, start=1):
            md_parser.reset()
            rendered_body = md_parser.convert(step_body.strip())
            steps_html.append(
                f'<div class="mint-step">'
                f'<div class="mint-step-num">{idx}</div>'
                f'<div class="mint-step-content">'
                f'<div class="mint-step-title">{step_title}</div>'
                f'<div class="mint-step-body">{rendered_body}</div>'
                f'</div></div>'
            )
        steps_html.append('</div>')
        return "\n".join(steps_html)

    mdx_content = re.sub(r'<Steps[^>]*>(.*?)</Steps>', _replace_steps, mdx_content, flags=re.DOTALL)

    # 3. <ParamField path="..." type="..." required> & <ResponseField name="..." type="...">
    def _replace_field(m, is_param=True):
        attrs = m.group(1) or ""
        body = m.group(2).strip()
        name_m = re.search(r'(?:path|name|query|body|header)="([^"]+)"', attrs)
        type_m = re.search(r'type="([^"]+)"', attrs)
        default_m = re.search(r'default="([^"]+)"', attrs)
        is_req = "required" in attrs

        field_name = name_m.group(1) if name_m else "parameter"
        field_type = f'<span class="mint-field-type">{type_m.group(1)}</span>' if type_m else ""
        req_badge = '<span class="mint-field-req">required</span>' if is_req else ""
        def_badge = f'<span class="mint-field-def">default: {default_m.group(1)}</span>' if default_m else ""

        md_parser.reset()
        rendered_body = md_parser.convert(body) if body else ""
        return (
            f'<div class="mint-field">'
            f'<div class="mint-field-header"><code>{field_name}</code> {field_type} {req_badge} {def_badge}</div>'
            f'<div class="mint-field-desc">{rendered_body}</div>'
            f'</div>'
        )

    mdx_content = re.sub(r'<ParamField([^>]*)>(.*?)</ParamField>', lambda m: _replace_field(m, True), mdx_content, flags=re.DOTALL)
    mdx_content = re.sub(r'<ResponseField([^>]*)>(.*?)</ResponseField>', lambda m: _replace_field(m, False), mdx_content, flags=re.DOTALL)

    # 4. <Expandable title="...">
    def _replace_expandable(m):
        title_m = re.search(r'title="([^"]+)"', m.group(1) or "")
        title = title_m.group(1) if title_m else "Lihat detail"
        md_parser.reset()
        body = md_parser.convert(m.group(2).strip())
        return f'<details class="mint-expandable"><summary>{title}</summary><div class="mint-exp-body">{body}</div></details>'

    mdx_content = re.sub(r'<Expandable([^>]*)>(.*?)</Expandable>', _replace_expandable, mdx_content, flags=re.DOTALL)

    # 5. <Update label="..." description="...">
    def _replace_update(m):
        attrs = m.group(1) or ""
        label_m = re.search(r'label="([^"]+)"', attrs)
        desc_m = re.search(r'description="([^"]+)"', attrs)
        label = label_m.group(1) if label_m else "Update"
        desc = f'<span class="mint-upd-desc">{desc_m.group(1)}</span>' if desc_m else ""
        md_parser.reset()
        body = md_parser.convert(m.group(2).strip())
        return (
            f'<div class="mint-update">'
            f'<div class="mint-upd-head"><span class="mint-upd-badge">{label}</span> {desc}</div>'
            f'<div class="mint-upd-body">{body}</div>'
            f'</div>'
        )

    mdx_content = re.sub(r'<Update([^>]*)>(.*?)</Update>', _replace_update, mdx_content, flags=re.DOTALL)

    # 6. <CardGroup cols={2}> & <Card title="..." href="...">
    def _card_group(m):
        attrs = m.group(1) or ""
        cols = re.search(r'cols=\{?(\d+)\}?', attrs)
        col_num = cols.group(1) if cols else "2"
        return f'<div class="mint-grid" style="--cols:{col_num};">\n{m.group(2)}\n</div>'

    mdx_content = re.sub(r'<CardGroup([^>]*)>(.*?)</CardGroup>', _card_group, mdx_content, flags=re.DOTALL)

    def _card(m):
        attrs = m.group(1) or ""
        body = m.group(2).strip()
        title_m = re.search(r'title="([^"]+)"', attrs)
        href_m = re.search(r'href="([^"]+)"', attrs)
        icon_m = re.search(r'icon="([^"]+)"', attrs)

        title = title_m.group(1) if title_m else ""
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

    # 7. Callout boxes: <Note>, <Tip>, <Info>, <Warning>, <Check>
    for tag in ["Note", "Tip", "Info", "Warning", "Check"]:
        mdx_content = re.sub(
            rf'<{tag}[^>]*>(.*?)</{tag}>',
            lambda m, t=tag.lower(): f'<div class="mint-callout mint-{t}"><strong>{t.upper()}:</strong> {m.group(1).strip()}</div>',
            mdx_content,
            flags=re.DOTALL
        )

    # 8. <AccordionGroup> & <Accordion title="...">
    mdx_content = re.sub(r'</?AccordionGroup[^>]*>', '', mdx_content)
    mdx_content = re.sub(
        r'<Accordion\s+title="([^"]+)"[^>]*>(.*?)</Accordion>',
        r'<details class="mint-accordion"><summary>\1</summary><div class="mint-acc-body">\2</div></details>',
        mdx_content,
        flags=re.DOTALL
    )

    # 9. <Frame> & <CodeGroup>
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

Gunakan kode dengan hati-hati.
return f"""




{title} — {site_name}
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
.main {{ flex: 1; padding: 2rem; max-width: 860px; }}
/* Cards & Callouts */
.mint-grid {{ display: grid; grid-template-columns: repeat(var(--cols, 2), minmax(0, 1fr)); gap: 1rem; margin: 1.25rem 0; }}
.mint-card {{ display: block; padding: 1rem; border: 1px solid var(--border); border-radius: 10px; text-decoration: none; color: inherit; background: #f8fafc; transition: 0.2s; }}
.mint-card:hover {{ border-color: var(--primary); transform: translateY(-2px); }}
.mint-card-title {{ font-weight: 700; color: var(--primary); margin-bottom: 0.3rem; }}
.mint-callout {{ padding: 0.85rem 1rem; border-left: 4px solid var(--primary); background: #f1f5f9; border-radius: 6px; margin: 1rem 0; }}
.mint-warning {{ border-left-color: #f59e0b; background: #fffbeb; }}
.mint-tip {{ border-left-color: #10b981; background: #ecfdf5; }}
/* Tabs */
.mint-tabs {{ border: 1px solid var(--border); border-radius: 10px; margin: 1.25rem 0; overflow: hidden; }}
.mint-tab-bar {{ display: flex; flex-wrap: wrap; background: #f8fafc; border-bottom: 1px solid var(--border); padding: 0 0.5rem; }}
.mint-tab-btn {{ background: none; border: none; padding: 0.65rem 1rem; cursor: pointer; font-weight: 600; color: var(--muted); border-bottom: 2px solid transparent; }}
.mint-tab-btn.active {{ color: var(--primary); border-bottom-color: var(--primary); }}
.mint-tab-panel {{ padding: 1rem 1.25rem; }}
/* Steps */
.mint-steps {{ margin: 1.5rem 0; border-left: 2px solid var(--border); padding-left: 1.5rem; }}
.mint-step {{ position: relative; margin-bottom: 1.5rem; }}
.mint-step-num {{ position: absolute; left: -2.35rem; top: 0; width: 1.65rem; height: 1.65rem; border-radius: 999px; background: var(--primary); color: #fff; font-size: 0.82rem; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
.mint-step-title {{ font-weight: 700; font-size: 1.05rem; margin-bottom: 0.25rem; }}
/* ParamField & ResponseField */
.mint-field {{ border-bottom: 1px solid var(--border); padding: 1rem 0; }}
.mint-field-header {{ display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }}
.mint-field-header code {{ font-weight: 700; color: var(--primary); background: #eff6ff; padding: 0.15rem 0.45rem; border-radius: 4px; }}
.mint-field-type {{ font-size: 0.8rem; color: var(--muted); background: #f1f5f9; padding: 0.1rem 0.4rem; border-radius: 4px; }}
.mint-field-req {{ font-size: 0.75rem; color: #dc2626; font-weight: 700; }}
.mint-field-def {{ font-size: 0.75rem; color: var(--muted); }}
/* Accordion & Expandable & Update */
.mint-accordion, .mint-expandable {{ border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem 1rem; margin: 0.75rem 0; }}
.mint-accordion summary, .mint-expandable summary {{ font-weight: 600; cursor: pointer; }}
.mint-update {{ border-left: 3px solid var(--primary); padding-left: 1rem; margin: 1.25rem 0; }}
.mint-upd-badge {{ background: var(--primary); color: #fff; font-size: 0.78rem; font-weight: 700; padding: 0.15rem 0.55rem; border-radius: 999px; }}
pre {{ background: #0f172a; color: #f8fafc; padding: 1rem; border-radius: 8px; overflow-x: auto; }}
@media (max-width: 768px) {{
.wrap {{ flex-direction: column; }}
.side {{ width: 100%; border-right: none; border-bottom: 1px solid var(--border); min-height: auto; }}
.mint-grid {{ grid-template-columns: 1fr; }}
}}


♪ FASTSONG

Beranda
Docs



{sidebar}

{title}
{f'{desc}' if desc else ''}
{html_body}



function switchMintTab(btn, index) {{
const container = btn.closest('.mint-tabs');
container.querySelectorAll('.mint-tab-btn').forEach((b, i) => b.classList.toggle('active', i === index));
container.querySelectorAll('.mint-tab-panel').forEach((p, i) => p.style.display = i === index ? 'block' : 'none');
}}



"""
def build_mdx_docs():
docs_cfg = load_docs_json()
md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "attr_list"])
mdx_out_dir = DIST_DIR / "docs"
mdx_out_dir.mkdir(parents=True, exist_ok=True)
for mdx_file in ROOT_DIR.rglob("*.mdx"):
if "dist" in mdx_file.parts or "snippets" in mdx_file.parts or any(p.startswith(".") for p in mdx_file.parts):
continue
rel_path = mdx_file.relative_to(ROOT_DIR)
slug = str(rel_path.with_suffix("")).replace("\", "/")
post = frontmatter.load(mdx_file)
title = post.metadata.get("title", rel_path.stem.replace("-", " ").title())
desc = post.metadata.get("description", "")
processed_jsx = parse_mintlify_jsx(post.content, md)
md.reset()
html_body = md.convert(processed_jsx)
full_html = render_page(title, desc, html_body, docs_cfg, slug)
target_file = mdx_out_dir / rel_path.with_suffix(".html")
target_file.parent.mkdir(parents=True, exist_ok=True)
target_file.write_text(full_html, encoding="utf-8")
print(f"[MDX] Built: {rel_path} -> {target_file.relative_to(ROOT_DIR)}")
if name == "main":
build_mdx_docs()
