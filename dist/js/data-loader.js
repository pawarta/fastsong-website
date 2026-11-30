def write_data_loader_js() -> None:
    loader_js = """\
async function loadFastSongData() {
  const [siteRes, catsRes, artsRes, toolsRes] = await Promise.all([
    fetch("/data/site-data.json"),
    fetch("/data/categories.json"),
    fetch("/data/articles.json"),
    fetch("/data/tools.json"),
  ]);
  return {
    site: await siteRes.json(),
    categories: await catsRes.json(),
    articles: await artsRes.json(),
    tools: await toolsRes.json(),
  };
}

document.addEventListener("DOMContentLoaded", async function () {
  const container = document.getElementById("jsonCatalogApp");
  if (!container) return;
  try {
    const data = await loadFastSongData();
    container.innerHTML = `<p>Memuat <strong>${data.articles.length}</strong> artikel dari <strong>${data.categories.length}</strong> kategori via JSON.</p>`;
  } catch (err) {
    container.innerHTML = `<p>Gagal memuat data JSON: ${err.message}</p>`;
  }
});
"""
    js_path = OUTPUT_DIR / "js" / "data-loader.js"
    js_path.parent.mkdir(parents=True, exist_ok=True)
    js_path.write_text(loader_js, encoding="utf-8")
