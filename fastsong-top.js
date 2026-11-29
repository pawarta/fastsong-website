/* FASTSONG: blok atas di semua halaman (teks ketik, Listen, slider artikel terbaru). */
(function () {
  var PHRASES = [
    "Free royalty-free music for creators",
    "Sound effects, loops & ambience",
    "100+ free online audio tools",
    "New articles every week on FASTSONG"
  ];

  var ARTICLES = [
    ["loops/bass-loops", "Loops", "Bass Loops"],
    ["instrumental-music/acoustic-guitar-instrumentals", "Instrumental Music", "Acoustic Guitar Instrumentals"],
    ["vocal-songs/a-cappella-and-vocal-loops", "Vocal Songs", "A Cappella and Vocal Loops"],
    ["short-cues-intros/creating-youtube-intros", "Short Cues & Intros", "Creating YouTube Intros"],
    ["sound-effects/alert-and-notification-sounds", "Sound Effects", "Alert and Notification Sounds"],
    ["ambience-background/ambience-for-meditation", "Ambience & Background", "Ambience for Meditation"],
    ["hit-explosion-impact/cinematic-hits-for-trailers", "Hit, Explosion & Impact", "Cinematic Hits for Trailers"],
    ["nature-animal/bird-song-recordings", "Nature & Animal", "Bird Song Recordings"],
    ["sci-fi-artificial/futuristic-ui-sounds", "Sci-Fi & Artificial", "Futuristic UI Sounds"],
    ["technology-tools/audio-converters", "Technology & Tools", "Audio Converters"]
  ];

  var typingTimer = null;
  var slideTimer = null;

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  /* ---------- Teks ketik ---------- */
  function buildTyping() {
    var box = el("div", "fs-typing");
    box.appendChild(el("span", "fs-logo", "🎵"));
    var text = el("span", "fs-text");
    box.appendChild(text);
    box.appendChild(el("span", "fs-caret"));
    var p = 0, i = 0, deleting = false;
    function tick() {
      var word = PHRASES[p];
      i += deleting ? -1 : 1;
      text.textContent = word.slice(0, i);
      var wait = deleting ? 35 : 70;
      if (!deleting && i === word.length) { deleting = true; wait = 1600; }
      else if (deleting && i === 0) { deleting = false; p = (p + 1) % PHRASES.length; wait = 400; }
      typingTimer = setTimeout(tick, wait);
    }
    tick();
    return box;
  }

  /* ---------- Listen (baca halaman dengan suara) ---------- */
  function pageText() {
    var root = document.getElementById("content");
    if (!root) return "";
    var clone = root.cloneNode(true);
    clone.querySelectorAll(".fs-top, .fastsong-ad, pre, code, script, style, button, select")
      .forEach(function (n) { n.remove(); });
    var title = document.getElementById("page-title");
    return ((title ? title.textContent + ". " : "") + clone.innerText).replace(/\s+/g, " ").trim();
  }

  function buildListen() {
    var box = el("div", "fs-listen");
    if (!("speechSynthesis" in window)) {
      box.appendChild(el("span", "fs-status", "🔇 Listen tidak didukung di browser ini."));
      return box;
    }
    var synth = window.speechSynthesis;
    box.appendChild(el("span", "fs-title", "🎧 Listen"));
    var bars = el("span", "fs-bars", "<i></i><i></i><i></i><i></i>");
    var play = el("button", "fs-play", "▶ Play");
    var pause = el("button", "", "⏸ Pause");
    var stop = el("button", "", "⏹ Stop");
    var speed = el("select", "", '<option value="0.75">0.75x</option><option value="1" selected>1x</option><option value="1.25">1.25x</option><option value="1.5">1.5x</option><option value="2">2x</option>');
    var voiceSel = el("select", "");
    var status = el("span", "fs-status", "Siap");
    [bars, play, pause, stop, speed, voiceSel, status].forEach(function (n) { box.appendChild(n); });

    function loadVoices() {
      var voices = synth.getVoices();
      voiceSel.innerHTML = "";
      var lang = (document.documentElement.lang || "en").slice(0, 2);
      voices.forEach(function (v, idx) {
        var o = el("option", "", v.name + " (" + v.lang + ")");
        o.value = idx;
        if (v.lang.slice(0, 2) === lang && !voiceSel.dataset.set) { o.selected = true; voiceSel.dataset.set = "1"; }
        voiceSel.appendChild(o);
      });
      if (!voices.length) voiceSel.appendChild(el("option", "", "Suara default"));
    }
    loadVoices();
    synth.onvoiceschanged = loadVoices;

    function setState(s) {
      status.textContent = s;
      box.classList.toggle("is-playing", s === "Memutar...");
    }

    play.onclick = function () {
      if (synth.paused) { synth.resume(); setState("Memutar..."); return; }
      synth.cancel();
      var u = new SpeechSynthesisUtterance(pageText().slice(0, 30000));
      var v = synth.getVoices()[voiceSel.value];
      if (v) { u.voice = v; u.lang = v.lang; }
      u.rate = parseFloat(speed.value);
      u.onend = function () { setState("Selesai"); };
      synth.speak(u);
      setState("Memutar...");
    };
    pause.onclick = function () { if (synth.speaking) { synth.pause(); setState("Dijeda"); } };
    stop.onclick = function () { synth.cancel(); setState("Berhenti"); };
    return box;
  }

  /* ---------- Slider artikel terbaru ---------- */
  function buildSlider() {
    var box = el("div", "fs-slider");
    box.appendChild(el("span", "fs-label", "🔥 ARTIKEL TERBARU"));
    var track = el("div", "fs-track");
    var dots = el("div", "fs-dots");
    var slides = ARTICLES.map(function (a, idx) {
      var s = el("a", "fs-slide", '<div class="fs-cat">' + a[1] + '</div><div class="fs-head">' + a[2] + "</div>");
      s.href = "/articles/" + a[0];
      s.onclick = function (e) {
        if (window.mintlify && window.mintlify.navigate) { e.preventDefault(); window.mintlify.navigate("/articles/" + a[0]); }
      };
      track.appendChild(s);
      var d = el("span");
      d.onclick = function () { go(idx); };
      dots.appendChild(d);
      return s;
    });
    var cur = 0;
    function go(n) {
      cur = (n + slides.length) % slides.length;
      track.style.transform = "translateX(-" + cur * 100 + "%)";
      slides.forEach(function (s, k) { s.classList.toggle("is-active", k === cur); });
      Array.prototype.forEach.call(dots.children, function (d, k) { d.classList.toggle("on", k === cur); });
    }
    var prev = el("button", "fs-nav prev", "‹");
    var next = el("button", "fs-nav next", "›");
    prev.onclick = function () { go(cur - 1); };
    next.onclick = function () { go(cur + 1); };
    box.appendChild(track);
    box.appendChild(prev);
    box.appendChild(next);
    box.appendChild(dots);
    go(0);
    slideTimer = setInterval(function () { go(cur + 1); }, 4500);
    box.onmouseenter = function () { clearInterval(slideTimer); };
    box.onmouseleave = function () { clearInterval(slideTimer); slideTimer = setInterval(function () { go(cur + 1); }, 4500); };
    return box;
  }

  function cleanup() {
    clearTimeout(typingTimer);
    clearInterval(slideTimer);
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    document.querySelectorAll(".fs-top").forEach(function (n) { n.remove(); });
  }

  function render() {
    cleanup();
    if (document.querySelector(".not-found-container")) return;
    var target = document.getElementById("content-area") || document.getElementById("content");
    if (!target) return;
    var wrap = el("div", "fs-top");
    wrap.appendChild(buildTyping());
    wrap.appendChild(buildListen());
    wrap.appendChild(buildSlider());
    target.insertBefore(wrap, target.firstChild);
  }

  render();
  window.addEventListener("mintlify:navigate", function () { setTimeout(render, 200); });
})();
