(function () {
  const articleBody = document.getElementById("articleReadBody");
  if (!articleBody) return;

  // 1. Reading Progress Bar di bagian atas layar
  const progressBar = document.createElement("div");
  progressBar.id = "articleProgressBar";
  progressBar.setAttribute("aria-hidden", "true");
  Object.assign(progressBar.style, {
    position: "fixed",
    top: "0",
    left: "0",
    width: "0%",
    height: "4px",
    background: "#0d6efd",
    zIndex: "2000",
    transition: "width 0.12s ease-out",
    pointerEvents: "none",
  });
  document.body.appendChild(progressBar);

  function updateReadingProgress() {
    const scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
    const docHeight =
      document.documentElement.scrollHeight - document.documentElement.clientHeight;
    if (docHeight <= 0) {
      progressBar.style.width = "0%";
      return;
    }
    const pct = Math.min(100, Math.max(0, (scrollTop / docHeight) * 100));
    progressBar.style.width = `${pct.toFixed(1)}%`;
  }

  window.addEventListener("scroll", updateReadingProgress, { passive: true });
  updateReadingProgress();

  // 2. Hitung jumlah kata aktual & estimasi waktu baca (~200 kata/menit)
  const plainText = (articleBody.innerText || "").replace(/\s+/g, " ").trim();
  const words = plainText ? plainText.split(" ").length : 0;
  const readMinutes = Math.max(1, Math.round(words / 200));

  const badgeEl = document.getElementById("wordCountBadge");
  if (badgeEl && words > 0) {
    badgeEl.textContent = `${words.toLocaleString("id-ID")} Words · ~${readMinutes} min read`;
  }

  // 3. Highlight link TOC sesuai posisi heading saat scroll
  const tocLinks = Array.from(document.querySelectorAll(".toc-list a[href^='#']"));
  const headings = tocLinks
    .map((link) => {
      const id = link.getAttribute("href").slice(1);
      const target = document.getElementById(id);
      return target ? { id, el: target, link } : null;
    })
    .filter(Boolean);

  if (headings.length > 0) {
    window.addEventListener(
      "scroll",
      () => {
        const offset = window.scrollY + 140;
        let activeItem = null;
        for (const item of headings) {
          if (item.el.offsetTop <= offset) {
            activeItem = item;
          }
        }
        tocLinks.forEach((a) => {
          a.style.fontWeight = "";
          a.style.color = "";
        });
        if (activeItem) {
          activeItem.link.style.fontWeight = "700";
          activeItem.link.style.color = "#0a58ca";
        }
      },
      { passive: true }
    );
  }

  // 4. Tombol Salin Link Artikel di dekat Listen Bar
  const listenBar = document.getElementById("listenBar");
  if (listenBar && navigator.clipboard) {
    const controls = listenBar.querySelector(".listen-controls") || listenBar;
    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "btn-secondary";
    copyBtn.textContent = "🔗 Salin Link";

    copyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(window.location.href);
        const prevText = copyBtn.textContent;
        copyBtn.textContent = "✓ Tersalin";
        setTimeout(() => {
          copyBtn.textContent = prevText;
        }, 1800);
      } catch (_) {
        copyBtn.textContent = "Gagal menyalin";
      }
    });

    controls.appendChild(copyBtn);
  }

  // 5. Tombol Back to Top melayang di kanan bawah
  const backTopBtn = document.createElement("button");
  backTopBtn.type = "button";
  backTopBtn.textContent = "↑ Top";
  backTopBtn.setAttribute("aria-label", "Kembali ke atas artikel");
  Object.assign(backTopBtn.style, {
    position: "fixed",
    right: "18px",
    bottom: "18px",
    zIndex: "1500",
    padding: "0.55rem 0.85rem",
    borderRadius: "999px",
    border: "1px solid #cbd5e1",
    background: "#0f172a",
    color: "#ffffff",
    fontWeight: "600",
    fontSize: "0.85rem",
    cursor: "pointer",
    display: "none",
    boxShadow: "0 6px 18px rgba(15, 23, 42, 0.2)",
  });

  backTopBtn.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  window.addEventListener(
    "scroll",
    () => {
      backTopBtn.style.display = window.scrollY > 450 ? "inline-flex" : "none";
    },
    { passive: true }
  );

  document.body.appendChild(backTopBtn);
})();
