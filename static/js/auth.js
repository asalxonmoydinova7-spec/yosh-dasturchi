/* Yoş dasturçi — ixtiyoriy kiriş: Telegram va Google.
   - Sahifa HTML’i hamma uçun bir xil; kiriş holati /auth/me orqali çiziladi.
   - Telegram: kompyuterda — Telegram.Login.auth (popup oyna); telefonda va Telegram ičidagi brauzerda — oauth.telegram.org
     sahifasiga ōtiş, Telegram şu sahifaga #tgAuthResult=... bilan qaytaradi. Ikkala holda ham ma’lumot
     /auth/telegram ga yuboriladi va serverda HMAC-SHA256 imzo tekşiriladi.
   - Telegram Mini App ičida oçilsa: URL’dagi tgWebAppData (initData) avtomatik yuboriladi.
   - Google: /auth/google → Google → /auth/google/callback → şu sahifaga qaytadi.
   Foydalanuvçi ismi va rasmi faqat textContent / img.src orqali qōyiladi (XSS’ga qarşi). */
(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const YD = window.YD || {};
  const T = YD.t || {};
  const tx = (key, vars = {}) => String(T[key] ?? key).replace(/\{(\w+)\}/g, (_, name) => vars[name] ?? "");
  const toast = (message) => (window.ydToast ? window.ydToast(message) : null);
  const csrf = () => (typeof YD.csrf === "function" ? YD.csrf() : "");
  const TELEGRAM_WIDGET = "https://telegram.org/js/telegram-widget.js?22";
  const TELEGRAM_OAUTH = "https://oauth.telegram.org/auth";

  const slot = $("[data-auth-slot]");
  const modal = $("[data-auth-modal]");
  if (!slot || !modal) return;
  const openButton = $("[data-auth-open]", slot);
  const userBox = $("[data-auth-user]", slot);
  const status = $("[data-auth-status]", modal);
  const telegramButton = $("[data-auth-telegram]", modal);
  const googleLink = $("[data-auth-google]", modal);
  let info = { user: null, providers: {} };

  async function post(url, body) {
    const response = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", Accept: "application/json", "X-CSRF-Token": csrf() },
      body: JSON.stringify(body || {}),
    });
    let data = {};
    try { data = await response.json(); } catch { /* bōş javob */ }
    if (!response.ok || data.ok === false) throw new Error(data.error || `http_${response.status}`);
    return data;
  }

  function here() {
    return location.pathname + location.search;
  }

  // ------------------------------------------------------------ çiziş
  function render() {
    const user = info.user;
    const providers = info.providers || {};
    const anyProvider = Boolean(providers.telegram || providers.google);
    openButton.hidden = Boolean(user) || !anyProvider;
    userBox.hidden = !user;
    const adminLink = $("[data-auth-admin]", slot);
    if (adminLink) adminLink.hidden = !info.admin;
    if (user) {
      const avatar = $("[data-auth-avatar]", userBox);
      const initial = $("[data-auth-initial]", userBox);
      $("[data-auth-name]", userBox).textContent = user.name;
      userBox.title = user.name;
      if (user.avatar && /^https:\/\//.test(user.avatar)) {
        avatar.src = user.avatar;
        avatar.hidden = false;
        initial.hidden = true;
        avatar.addEventListener("error", () => { avatar.hidden = true; initial.hidden = false; }, { once: true });
      } else {
        avatar.hidden = true;
        initial.hidden = false;
      }
      initial.textContent = (user.name || "?").trim().charAt(0).toUpperCase();
      fillNames(user.name);
    }
    telegramButton.hidden = !providers.telegram;
    googleLink.hidden = !providers.google;
    googleLink.href = `/auth/google?next=${encodeURIComponent(here())}`;
    $("[data-auth-none]", modal).hidden = anyProvider;
    document.dispatchEvent(new CustomEvent("yd:auth", { detail: user }));
  }

  // Imtihon, fikr va boḡlaniş formalaridagi bōş “Ism” maydoni akkaunt ismi bilan tōldiriladi
  function fillNames(name) {
    document.querySelectorAll("input[data-auth-fill]").forEach((input) => {
      if (!input.value.trim()) input.value = name;
    });
  }

  async function load() {
    try {
      const response = await fetch("/auth/me", { credentials: "same-origin", headers: { Accept: "application/json" } });
      if (response.ok) info = await response.json();
    } catch { /* oflayn: kiriş tugmasi kōrinmaydi, sayt işlayveradi */ }
    render();
    return info;
  }

  const gate = document.body.hasAttribute("data-auth-gate");

  function signedIn(data) {
    if (gate) {
      // Kiriş sahifasi: endi şu manzildagi haqiqiy sahifa oçiladi
      location.replace(here());
      return;
    }
    info.user = data.user;
    render();
    modal.open && modal.close();
    toast(tx("login_ok", { name: data.user.name }));
  }

  function fail() {
    status.className = "form-status error";
    status.textContent = tx("login_error");
  }

  // ------------------------------------------------------------ Telegram
  let widgetPromise = null;
  function loadTelegram() {
    if (window.Telegram && window.Telegram.Login) return Promise.resolve();
    widgetPromise ??= new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = TELEGRAM_WIDGET;
      script.async = true;
      script.onload = () => resolve();
      script.onerror = () => { widgetPromise = null; reject(new Error("telegram_script")); };
      document.head.appendChild(script);
    });
    return widgetPromise;
  }

  // Telefon, planşet va Telegram ičidagi brauzer: popup oyna natijani qaytara olmaydi — şu sahifa orqali kirişiladi
  function useRedirect() {
    return Boolean(window.TelegramWebviewProxy) || /Telegram/i.test(navigator.userAgent)
      || window.matchMedia("(pointer: coarse)").matches;
  }

  function telegramRedirect() {
    const back = location.href.split("#")[0];
    const params = new URLSearchParams({
      bot_id: String(info.telegram_bot_id),
      origin: location.origin,
      lang: YD.lang || "uz",
      return_to: back,
    });
    location.href = `${TELEGRAM_OAUTH}?${params}`;
  }

  // oauth.telegram.org qaytargan natija: #tgAuthResult=<base64(JSON)>
  function readTelegramResult() {
    const match = location.hash.match(/[#&]tgAuthResult=([^&]*)/);
    if (!match) return null;
    history.replaceState(null, "", here());
    try {
      let encoded = decodeURIComponent(match[1]).replace(/-/g, "+").replace(/_/g, "/");
      encoded += "=".repeat((4 - (encoded.length % 4)) % 4);
      const bytes = Uint8Array.from(atob(encoded), (ch) => ch.charCodeAt(0));
      const data = JSON.parse(new TextDecoder().decode(bytes));
      return data && typeof data === "object" && data.hash ? data : false;
    } catch {
      return false;
    }
  }

  async function telegramReturn() {
    const data = readTelegramResult();
    if (data === null) return;
    if (data === false) {
      open();
      fail();
      return;
    }
    try {
      signedIn(await post("/auth/telegram", { telegram: data }));
    } catch {
      open();
      fail();
    }
  }

  telegramButton.addEventListener("click", async () => {
    status.textContent = "";
    if (useRedirect()) {
      telegramRedirect();
      return;
    }
    try {
      await loadTelegram();
    } catch {
      fail();
      return;
    }
    // Rasmiy oyna: oauth.telegram.org; natija (imzolangan ma’lumot) serverda tekşiriladi
    window.Telegram.Login.auth({ bot_id: info.telegram_bot_id, request_access: false, lang: YD.lang }, async (user) => {
      if (!user) return;  // foydalanuvçi oynani yopdi
      try {
        signedIn(await post("/auth/telegram", { telegram: user }));
      } catch {
        fail();
      }
    });
  });

  async function telegramWebApp() {
    // Sayt Telegram bot ičida (Mini App) oçilganda Telegram URL’ga #tgWebAppData=... qōşadi
    if (!location.hash.includes("tgWebAppData=") || info.user) return;
    const initData = new URLSearchParams(location.hash.slice(1)).get("tgWebAppData");
    if (!initData) return;
    try {
      signedIn(await post("/auth/telegram", { init_data: initData }));
    } catch {
      /* imzo tōḡri emas yoki eskirgan — mehmon sifatida davom etadi */
    }
  }

  // ------------------------------------------------------------ oyna va çiqiş
  function open() {
    status.textContent = "";
    if (gate) return;  // kiriş sahifasida tugmalar doim kōrinib turadi
    if (info.providers && info.providers.telegram && !useRedirect()) loadTelegram().catch(() => {});  // popup darhol oçilsin
    if (typeof modal.showModal === "function") modal.showModal();
    else modal.setAttribute("open", "");
  }
  function close() {
    if (typeof modal.close === "function") modal.close();
    else modal.removeAttribute("open");
  }
  openButton.addEventListener("click", open);
  modal.querySelectorAll("[data-auth-close]").forEach((button) => button.addEventListener("click", close));
  modal.addEventListener("click", (event) => { if (event.target === modal) close(); });

  $("[data-auth-logout]", userBox).addEventListener("click", async () => {
    try { if (window.YDSync) await window.YDSync.push(); } catch { /* — */ }
    try {
      await post("/auth/logout");
    } catch { /* baribir mehmon holatiga qaytamiz */ }
    // Şu qurilmadagi şaxsiy natijalar tozalanadi (ular akkauntda saqlangan, keyingi kirişda tiklanadi)
    ["yd-done-lessons", "yd-game-stars", "yd-last-page", "yd-sync-meta"].forEach((key) => {
      try { localStorage.removeItem(key); } catch { /* — */ }
    });
    // Oflayn saqlangan sahifalar ham ōçiriladi — çiqqandan keyin ular kōrinmasin
    try {
      if (window.caches) {
        const keys = await caches.keys();
        await Promise.all(keys.filter((key) => key.endsWith("-pages")).map((key) => caches.delete(key)));
      }
    } catch { /* — */ }
    location.reload();
  });

  window.YDAuth = { open, reload: load, user: () => info.user };

  load().then(() => {
    // Google’dan xato bilan qaytilganda (#login-error)
    if (location.hash === "#login-error") {
      history.replaceState(null, "", here());
      open();
      fail();
    }
    telegramReturn();
    telegramWebApp();
  });
})();
