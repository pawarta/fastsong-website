(function () {
  // 1. Mobile nav & dropdown menus
  const navToggle = document.getElementById("navToggle");
  const mainNav = document.getElementById("mainNav");
  if (navToggle && mainNav) {
    navToggle.addEventListener("click", () => {
      const isOpen = mainNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  document.querySelectorAll(".has-dropdown .dropdown-btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      const parent = btn.closest(".has-dropdown");
      const shouldOpen = !parent.classList.contains("open");
      document.querySelectorAll(".has-dropdown").forEach((item) => item.classList.remove("open"));
      if (shouldOpen) {
        parent.classList.add("open");
        btn.setAttribute("aria-expanded", "true");
      } else {
        btn.setAttribute("aria-expanded", "false");
      }
    });
  });

  document.addEventListener("click", (e) => {
    if (!e.target.closest(".has-dropdown")) {
      document.querySelectorAll(".has-dropdown").forEach((item) => item.classList.remove("open"));
    }
  });

  // 2. Language switcher synced with Google Translate cookie/combo
  const langSelect = document.getElementById("langSelect");
  function triggerGoogleTranslate(langCode) {
    const combo = document.querySelector(".goog-te-combo");
    if (combo) {
      combo.value = langCode;
      combo.dispatchEvent(new Event("change"));
      return true;
    }
    return false;
  }

  if (langSelect) {
    langSelect.addEventListener("change", () => {
      const targetLang = langSelect.value;
      document.cookie = `googtrans=/en/${targetLang}; path=/`;
      if (!triggerGoogleTranslate(targetLang)) {
        setTimeout(() => triggerGoogleTranslate(targetLang), 800);
      }
    });
  }

  // 3. Listen Article (Web Speech Synthesis API)
  const btnPlay = document.getElementById("btnListenPlay");
  const btnPause = document.getElementById("btnListenPause");
  const btnStop = document.getElementById("btnListenStop");
  const rateSelect = document.getElementById("listenRate");
  const statusEl = document.getElementById("listenStatus");
  const readSource = document.getElementById("articleReadBody") || document.querySelector("main");

  if (btnPlay && readSource && "speechSynthesis" in window) {
    btnPlay.addEventListener("click", () => {
      window.speechSynthesis.cancel();
      const cleanText = (readSource.innerText || "").replace(/\s+/g, " ").trim();
      if (!cleanText) return;

      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.rate = rateSelect ? parseFloat(rateSelect.value || "1") : 1;
      utterance.onstart = () => {
        if (statusEl) statusEl.textContent = "Sedang membacakan artikel...";
      };
      utterance.onend = () => {
        if (statusEl) statusEl.textContent = "Selesai dibacakan.";
      };
      utterance.onerror = () => {
        if (statusEl) statusEl.textContent = "Pemutar suara tidak tersedia di browser ini.";
      };
      window.speechSynthesis.speak(utterance);
    });

    if (btnPause) {
      btnPause.addEventListener("click", () => {
        if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
          window.speechSynthesis.pause();
          if (statusEl) statusEl.textContent = "Dijeda (Paused).";
        } else if (window.speechSynthesis.paused) {
          window.speechSynthesis.resume();
          if (statusEl) statusEl.textContent = "Melanjutkan pembacaan...";
        }
      });
    }

    if (btnStop) {
      btnStop.addEventListener("click", () => {
        window.speechSynthesis.cancel();
        if (statusEl) statusEl.textContent = "Dihentikan.";
      });
    }
  } else if (btnPlay && statusEl) {
    btnPlay.addEventListener("click", () => {
      statusEl.textContent = "Fitur Listen tidak didukung pada browser ini.";
    });
  }

  // 4. Contact Form handler
  document.querySelectorAll("#fastsongContactForm").forEach((form) => {
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const nameInput = form.querySelector('input[name="name"]');
      const statusBox = form.querySelector(".form-status");
      if (statusBox) {
        const sender = nameInput && nameInput.value ? nameInput.value : "Pengguna";
        statusBox.textContent = `Terima kasih, ${sender}. Pesan Anda telah tercatat di formulir kontak.`;
      }
      form.reset();
    });
  });
})();
