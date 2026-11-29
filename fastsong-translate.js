/* FASTSONG: pilihan bahasa terjemahan otomatis (Google Translate) di semua halaman */
(function () {
  var LANGS = [
    ["en", "English"], ["id", "Bahasa Indonesia"], ["ar", "العربية"], ["ru", "Русский"],
    ["ja", "日本語"], ["es", "Español"], ["fr", "Français"], ["de", "Deutsch"],
    ["pt", "Português"], ["zh-CN", "中文"], ["ko", "한국어"], ["hi", "हिन्दी"],
    ["tr", "Türkçe"], ["it", "Italiano"], ["nl", "Nederlands"], ["ms", "Bahasa Melayu"],
    ["th", "ไทย"], ["vi", "Tiếng Việt"]
  ];

  function currentLang() {
    var m = document.cookie.match(/(?:^|;\s*)googtrans=\/[^/]*\/([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "en";
  }

  function setCookie(value) {
    var host = location.hostname;
    var parts = host.split(".");
    var base = parts.length > 1 ? "." + parts.slice(-2).join(".") : host;
    var exp = value ? "" : "; expires=Thu, 01 Jan 1970 00:00:00 GMT";
    var v = value ? "googtrans=" + value : "googtrans=";
    document.cookie = v + "; path=/" + exp;
    document.cookie = v + "; path=/; domain=" + host + exp;
    document.cookie = v + "; path=/; domain=" + base + exp;
  }

  function changeLang(code) {
    var combo = document.querySelector("select.goog-te-combo");
    if (combo && code !== "en") {
      combo.value = code;
      combo.dispatchEvent(new Event("change"));
      setCookie("/en/" + code);
      return;
    }
    if (code === "en") setCookie(null);
    else setCookie("/en/" + code);
    location.reload();
  }

  function addStyles() {
    if (document.getElementById("fs-translate-style")) return;
    var st = document.createElement("style");
    st.id = "fs-translate-style";
    st.textContent =
      "#fs-translate{position:fixed;bottom:16px;left:16px;z-index:2147483647;pointer-events:auto;" +
      "display:flex;align-items:center;gap:6px;background:#0d6efd;color:#fff;border-radius:999px;" +
      "padding:6px 12px;box-shadow:0 4px 14px rgba(0,0,0,.25);font:600 13px system-ui,sans-serif;}" +
      "#fs-translate select{pointer-events:auto;cursor:pointer;background:#fff;color:#111;border:none;" +
      "border-radius:999px;padding:4px 8px;font:500 13px system-ui,sans-serif;outline:none;}" +
      "#fs-translate select option{color:#111;background:#fff;}" +
      "#google_translate_element{display:none !important;}" +
      ".goog-te-banner-frame,iframe.skiptranslate,#goog-gt-tt,.goog-te-balloon-frame{display:none !important;}" +
      "body{top:0 !important;position:static !important;}" +
      ".goog-text-highlight{background:none !important;box-shadow:none !important;}";
    document.head.appendChild(st);
  }

  function addWidget() {
    if (document.getElementById("fs-translate")) return;
    var box = document.createElement("div");
    box.id = "fs-translate";
    box.className = "notranslate";
    box.setAttribute("translate", "no");

    var label = document.createElement("span");
    label.textContent = "🌐 Translate";
    box.appendChild(label);

    var sel = document.createElement("select");
    sel.setAttribute("aria-label", "Pilih bahasa");
    var cur = currentLang();
    LANGS.forEach(function (l) {
      var o = document.createElement("option");
      o.value = l[0];
      o.textContent = l[1];
      if (l[0] === cur) o.selected = true;
      sel.appendChild(o);
    });
    sel.addEventListener("change", function () { changeLang(sel.value); });
    box.appendChild(sel);

    var holder = document.createElement("div");
    holder.id = "google_translate_element";
    box.appendChild(holder);

    document.body.appendChild(box);
  }

  window.fsTranslateInit = function () {
    try {
      new window.google.translate.TranslateElement(
        { pageLanguage: "en", includedLanguages: LANGS.map(function (l) { return l[0]; }).join(","), autoDisplay: false },
        "google_translate_element"
      );
    } catch (e) {}
  };

  function loadGoogle() {
    if (document.querySelector("script[data-fs-translate]")) return;
    var s = document.createElement("script");
    s.src = "https://translate.google.com/translate_a/element.js?cb=fsTranslateInit";
    s.async = true;
    s.setAttribute("data-fs-translate", "1");
    document.head.appendChild(s);
  }

  function init() {
    addStyles();
    addWidget();
    loadGoogle();
  }

  init();
  window.addEventListener("mintlify:navigate", function () { setTimeout(init, 300); });
})();
