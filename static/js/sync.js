/* Yoş dasturçi — foydalanuvçi ishlarini akkaunt bilan sinxronlaş (/api/progress).
   Istalgan qurilmadan kirganda: tugatilgan darslar, ōyin yulduzlari, sozlamalar va oxirgi sahifa tiklanadi.

   Qoidalar:
   - Şu qurilmada birinçi marta (yoki kirişdan oldin yiḡilgan ma’lumot bōlsa) — qurilma va akkaunt birlaştiriladi.
   - Keyin: serverdagi nusxa yangiroq bōlsa — u olinadi; aks holda şu qurilmadagi ōzgarişlar yuboriladi.
   - Çiqişda (auth.js) şu qurilmadagi şaxsiy ma’lumotlar tozalanadi. */
(() => {
  "use strict";

  const YD = window.YD || {};
  const KEYS = {
    done: "yd-done-lessons",
    stars: "yd-game-stars",
    theme: "yd-theme",
    look: "yd-look",
    codeLang: "yd-code-lang",
    last: "yd-last-page",
    meta: "yd-sync-meta",
  };
  const PUSH_EVERY = 15000;
  const csrf = () => (typeof YD.csrf === "function" ? YD.csrf() : "");

  // ------------------------------------------------------------ localStorage
  function readJSON(key, fallback) {
    try { const value = JSON.parse(localStorage.getItem(key)); return value ?? fallback; } catch { return fallback; }
  }
  function writeJSON(key, value) {
    try {
      if (value === undefined || value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, JSON.stringify(value));
    } catch { /* xotira yopiq */ }
  }
  function readRaw(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  }

  function snapshot() {
    const settings = {};
    const theme = readRaw(KEYS.theme);
    if (theme === "light" || theme === "dark") settings.theme = theme;
    const look = readJSON(KEYS.look, null);
    if (look && typeof look === "object") settings.look = look;
    const codeLang = readJSON(KEYS.codeLang, null);
    if (typeof codeLang === "string") settings.code_lang = codeLang;
    const done = readJSON(KEYS.done, []);
    const stars = readJSON(KEYS.stars, {});
    return {
      done: Array.isArray(done) ? done : [],
      stars: stars && typeof stars === "object" ? stars : {},
      settings,
      last: readJSON(KEYS.last, null),
    };
  }

  function apply(data) {
    writeJSON(KEYS.done, data.done || []);
    writeJSON(KEYS.stars, data.stars || {});
    const settings = data.settings || {};
    if (settings.theme) {
      try { localStorage.setItem(KEYS.theme, settings.theme); } catch { /* — */ }
      document.documentElement.dataset.theme = settings.theme;
    }
    if (settings.look) {
      writeJSON(KEYS.look, settings.look);
      if (window.ydApplyLook) window.ydApplyLook(settings.look);
    }
    if (settings.code_lang) writeJSON(KEYS.codeLang, settings.code_lang);
    writeJSON(KEYS.last, data.last || null);
    document.dispatchEvent(new CustomEvent("yd:progress-synced"));
  }

  // Ikki nusxani birlaştiriş: darslar — birlaşma, yulduzlar — eng yaxşisi, oxirgi sahifa — yangisi
  function merge(local, server) {
    const done = [...new Set([...(server.done || []), ...(local.done || [])])];
    const stars = { ...(server.stars || {}) };
    Object.entries(local.stars || {}).forEach(([slug, levels]) => {
      if (!Array.isArray(levels)) return;
      const base = Array.isArray(stars[slug]) ? stars[slug].slice() : [];
      levels.forEach((value, i) => { base[i] = Math.max(Number(base[i]) || 0, Number(value) || 0); });
      stars[slug] = base;
    });
    const lastLocal = local.last && local.last.at ? local.last : null;
    const lastServer = server.last && server.last.at ? server.last : null;
    const last = !lastServer || (lastLocal && lastLocal.at > lastServer.at) ? lastLocal : lastServer;
    return { done, stars, settings: { ...(local.settings || {}), ...(server.settings || {}) }, last };
  }

  // ------------------------------------------------------------ server
  let userId = null;
  let lastSent = "";
  let pushing = false;

  async function push(keepalive = false) {
    if (!userId || pushing) return;
    const data = snapshot();
    const body = JSON.stringify({ data });
    if (body === lastSent) return;
    pushing = true;
    try {
      const response = await fetch("/api/progress", {
        method: "POST",
        credentials: "same-origin",
        keepalive,
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf() },
        body,
      });
      if (response.ok) {
        const result = await response.json();
        lastSent = body;
        writeJSON(KEYS.meta, { uid: userId, at: result.updated_at });
      }
    } catch { /* oflayn — keyingi safar yuboriladi */ } finally {
      pushing = false;
    }
  }

  async function start(user) {
    if (!user || user.id === userId) return;
    userId = user.id;
    let server;
    try {
      const response = await fetch("/api/progress", { credentials: "same-origin", headers: { Accept: "application/json" } });
      if (!response.ok) return;
      server = await response.json();
    } catch {
      return;
    }
    const meta = readJSON(KEYS.meta, null);
    const local = snapshot();
    if (meta && meta.uid === userId) {
      // Şu qurilma avval şu akkaunt bilan sinxronlangan
      // (qayta kirişda ham: qurilmadagi yuborilmay qolgan natijalar yōqolmaydi)
      if (server.updated_at > (meta.at || 0)) apply(merge(local, server.data));
    } else if (meta && meta.uid !== userId) {
      // Boşqa akkaunt ma’lumotlari qolib ketgan — ular aralaşmasin, faqat serverdagisi olinadi
      apply(server.data);
    } else {
      // Birinçi marta: kirişdan oldin yiḡilgan natijalar ham akkauntga qōşiladi
      apply(merge(local, server.data));
    }
    writeJSON(KEYS.meta, { uid: userId, at: server.updated_at });
    lastSent = JSON.stringify({ data: server.data });
    rememberPage();
    renderContinue();
    push();
  }

  // ------------------------------------------------------------ kelgan joyidan davom etiş
  const RESUMABLE = /\/(kitob|oyinlar|sinflar|imtihon)\/./;

  function scrollFraction() {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    return max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
  }

  function rememberPage() {
    if (!RESUMABLE.test(location.pathname)) return;
    const title = (document.querySelector("h1")?.textContent || document.title).trim().slice(0, 200);
    writeJSON(KEYS.last, { path: location.pathname, title, scroll: scrollFraction(), at: Math.floor(Date.now() / 1000) });
  }

  let scrollTimer = null;
  window.addEventListener("scroll", () => {
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(rememberPage, 800);
  }, { passive: true });

  // “Davom ettiriş” bosilganda — sahifadagi oxirgi joyga qaytiş
  function restoreScroll() {
    let target = null;
    try { target = JSON.parse(sessionStorage.getItem("yd-restore")); sessionStorage.removeItem("yd-restore"); } catch { /* — */ }
    if (!target || target.path !== location.pathname || !(target.scroll > 0)) return;
    const go = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      window.scrollTo({ top: Math.round(max * target.scroll), behavior: "auto" });
    };
    if (document.readyState === "complete") go();
    else window.addEventListener("load", go, { once: true });
  }

  function renderContinue() {
    const box = document.querySelector("[data-continue]");
    if (!box) return;
    const last = readJSON(KEYS.last, null);
    if (!last || !last.path || last.path === location.pathname || !last.path.startsWith(`/${YD.lang || "uz"}/`)) {
      box.hidden = true;
      return;
    }
    const link = box;  // kartaning ōzi havola
    box.querySelector("[data-continue-title]").textContent = last.title || last.path;
    link.href = last.path;
    link.onclick = () => {
      try { sessionStorage.setItem("yd-restore", JSON.stringify({ path: last.path, scroll: last.scroll || 0 })); } catch { /* — */ }
    };
    box.hidden = false;
  }

  // ------------------------------------------------------------ hodisalar
  document.addEventListener("yd:auth", (event) => start(event.detail));
  let soon = null;
  const pushSoon = () => { clearTimeout(soon); soon = setTimeout(() => push(), 1500); };
  document.addEventListener("yd:stars-changed", pushSoon);
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-complete], [data-theme-toggle], [data-look-panel], .tab")) pushSoon();
  });
  setInterval(() => { if (document.visibilityState === "visible") push(); }, PUSH_EVERY);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") { rememberPage(); push(true); }
  });
  window.addEventListener("pagehide", () => { rememberPage(); push(true); });

  restoreScroll();
  renderContinue();
  window.YDSync = { push, keys: KEYS };
})();
