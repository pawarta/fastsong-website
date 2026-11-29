// FASTSONG AdSense: loader + banner (8374036730) + in-article (2701142262) on every page except 404 pages.
(function () {
  var CLIENT = "ca-pub-9308517202792186";
  if (typeof window === "undefined" || typeof document === "undefined") return;

  // 1. Load adsbygoogle.js once.
  if (!document.querySelector('script[data-fastsong-adsense="true"]')) {
    var s = document.createElement("script");
    s.async = true;
    s.crossOrigin = "anonymous";
    s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + CLIENT;
    s.setAttribute("data-fastsong-adsense", "true");
    document.head.appendChild(s);
  }

  function isNotFound() {
    return !!document.querySelector(".not-found-container");
  }

  function makeAd(type) {
    var wrap = document.createElement("div");
    wrap.className = "fastsong-ad fastsong-ad-" + type;
    wrap.setAttribute("data-fastsong-ad", type);
    wrap.style.margin = "24px 0";
    wrap.style.minHeight = "90px";
    wrap.style.textAlign = "center";

    var ins = document.createElement("ins");
    ins.className = "adsbygoogle";
    ins.setAttribute("data-ad-client", CLIENT);
    if (type === "banner") {
      // Banners ads
      ins.style.display = "block";
      ins.setAttribute("data-ad-slot", "8374036730");
      ins.setAttribute("data-ad-format", "auto");
      ins.setAttribute("data-full-width-responsive", "true");
    } else {
      // In-article ads
      ins.style.display = "block";
      ins.style.textAlign = "center";
      ins.setAttribute("data-ad-layout", "in-article");
      ins.setAttribute("data-ad-format", "fluid");
      ins.setAttribute("data-ad-slot", "2701142262");
    }
    wrap.appendChild(ins);
    return wrap;
  }

  function push() {
    try {
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    } catch (e) {}
  }

  function placeAds() {
    if (isNotFound()) return;
    var content = document.getElementById("content");
    if (!content) return;

    // Banner at the top of the page content.
    if (!content.querySelector('[data-fastsong-ad="banner"]')) {
      content.insertBefore(makeAd("banner"), content.firstChild);
      push();
    }

    // In-article ad before the second H2 (or at the end of content).
    if (!content.querySelector('[data-fastsong-ad="in-article"]')) {
      var headings = content.querySelectorAll("h2");
      var ad = makeAd("in-article");
      var target = headings.length > 1 ? headings[1] : null;
      if (target) {
        var block = target.closest("#content > *") || target;
        block.parentNode.insertBefore(ad, block);
      } else {
        content.appendChild(ad);
      }
      push();
    }
  }

  function run() {
    // Wait a moment so the new page has rendered.
    setTimeout(placeAds, 300);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
  window.addEventListener("mintlify:navigate", run);
})();
