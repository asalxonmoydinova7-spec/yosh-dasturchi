/* Yoş dasturçi — kōriniş sozlamalari, statistika, şarhlar va boḡlaniş */
(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const YD = window.YD || {};
  const LANG = YD.lang || "uz";
  const T = YD.t || {};
  const tx = (key, vars = {}) => String(T[key] ?? key).replace(/\{(\w+)\}/g, (_, name) => vars[name] ?? "");
  const toast = (message) => (window.ydToast ? window.ydToast(message) : null);
  const numberFormat = new Intl.NumberFormat(LANG === "en" ? "en" : LANG === "ru" ? "ru" : "uz");
  const fmt = (n) => numberFormat.format(Number(n) || 0);

  async function api(url, body) {
    const options = body === undefined
      ? { headers: { Accept: "application/json" } }
      : { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", "X-CSRF-Token": YD.csrf ? YD.csrf() : "" }, body: JSON.stringify(body) };
    const response = await fetch(url, options);
    let data = {};
    try { data = await response.json(); } catch { /* bōş javob */ }
    if (!response.ok || data.ok === false) {
      const failure = new Error(data.error || `http_${response.status}`);
      failure.code = data.error || (response.status === 429 ? "too_fast" : "http");
      throw failure;
    }
    return data;
  }

  const ERROR_TEXT = { too_fast: "err_too_fast", bad_rating: "err_rating", short_text: "err_text", bad_name: "err_fields", bad_contact: "err_fields" };
  const errorText = (failure) => tx(ERROR_TEXT[failure.code] || "err_generic");

  // ============================================================ 1. Şrift va ranglar
  const LOOK_KEY = "yd-look";
  const ZOOM_STEPS = [0.85, 0.9, 1, 1.1, 1.2, 1.3, 1.45, 1.6];
  const readLook = () => {
    try { return JSON.parse(localStorage.getItem(LOOK_KEY)) || {}; } catch { return {}; }
  };
  let look = readLook();
  const cssVar = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  function toHex(color) {
    if (/^#[0-9a-f]{6}$/i.test(color)) return color.toLowerCase();
    if (/^#[0-9a-f]{3}$/i.test(color)) return `#${[...color.slice(1)].map((c) => c + c).join("")}`.toLowerCase();
    const match = color.match(/\d+(\.\d+)?/g);
    if (!match || match.length < 3) return "#000000";
    return `#${match.slice(0, 3).map((v) => Math.round(Number(v)).toString(16).padStart(2, "0")).join("")}`;
  }

  function saveLook() {
    const clean = {};
    if (look.zoom && look.zoom !== 1) clean.zoom = look.zoom;
    if (look.bg) clean.bg = look.bg;
    if (look.accent) clean.accent = look.accent;
    look = clean;
    try {
      if (Object.keys(clean).length) localStorage.setItem(LOOK_KEY, JSON.stringify(clean));
      else localStorage.removeItem(LOOK_KEY);
    } catch { /* xotira taqiqlangan */ }
    window.ydApplyLook?.(clean);
    renderLook();
  }

  function renderLook() {
    const value = $("[data-font-value]");
    if (value) value.textContent = `${Math.round((look.zoom || 1) * 100)}%`;
    const zoom = look.zoom || 1;
    $$("[data-font-step]").forEach((button) => {
      const step = Number(button.dataset.fontStep);
      button.disabled = (step < 0 && zoom <= ZOOM_STEPS[0]) || (step > 0 && zoom >= ZOOM_STEPS.at(-1)) || (step === 0 && zoom === 1);
    });
    // input type=color faqat #rrggbb qabul qiladi — joriy (mavzuga mos) rangni kōrsatamiz
    const bgInput = $('[data-look-color="bg"]');
    const accentInput = $('[data-look-color="accent"]');
    if (bgInput) bgInput.value = look.bg || toHex(cssVar("--bg"));
    if (accentInput) accentInput.value = look.accent || toHex(cssVar("--accent"));
    $$("[data-accent-preset]").forEach((swatch) => {
      const active = (look.accent || "").toLowerCase() === swatch.dataset.accentPreset.toLowerCase();
      swatch.classList.toggle("active", active);
      swatch.setAttribute("aria-pressed", String(active));
    });
    const colorsReset = $("[data-colors-reset]");
    if (colorsReset) colorsReset.disabled = !look.bg && !look.accent;
  }

  const lookToggle = $("[data-look-toggle]");
  const lookPanel = $("[data-look-panel]");
  function setLookPanel(open) {
    if (!lookPanel) return;
    lookPanel.hidden = !open;
    lookToggle?.setAttribute("aria-expanded", String(open));
    if (open) renderLook();
  }
  lookToggle?.addEventListener("click", (event) => {
    event.stopPropagation();
    setLookPanel(lookPanel.hidden);
  });
  document.addEventListener("click", (event) => {
    if (lookPanel && !lookPanel.hidden && !event.target.closest(".look-wrap")) setLookPanel(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && lookPanel && !lookPanel.hidden) {
      setLookPanel(false);
      lookToggle?.focus();
    }
  });

  $$("[data-font-step]").forEach((button) => button.addEventListener("click", () => {
    const step = Number(button.dataset.fontStep);
    if (step === 0) {
      look.zoom = 1;
    } else {
      const current = look.zoom || 1;
      const index = ZOOM_STEPS.reduce((best, value, i) => (Math.abs(value - current) < Math.abs(ZOOM_STEPS[best] - current) ? i : best), 0);
      look.zoom = ZOOM_STEPS[Math.max(0, Math.min(ZOOM_STEPS.length - 1, index + step))];
    }
    saveLook();
  }));

  $$("[data-look-color]").forEach((input) => input.addEventListener("input", () => {
    look[input.dataset.lookColor] = input.value;
    saveLook();
  }));
  $$("[data-accent-preset]").forEach((swatch) => swatch.addEventListener("click", () => {
    look.accent = swatch.dataset.accentPreset;
    saveLook();
  }));
  $("[data-colors-reset]")?.addEventListener("click", () => {
    delete look.bg;
    delete look.accent;
    saveLook();
  });
  // Mavzu (kunduzgi/tungi) almaşganda palitradagi asl ranglar ham yangilansin
  $("[data-theme-toggle]")?.addEventListener("click", () => setTimeout(renderLook, 0));
  // Boşqa oynada ōzgartirilsa — şu yerda ham qōllansin
  window.addEventListener("storage", (event) => {
    if (event.key !== LOOK_KEY) return;
    look = readLook();
    window.ydApplyLook?.(look);
    renderLook();
  });
  renderLook();

  // ============================================================ 2. Kōrişlar va onlayn
  const SID_KEY = "yd-sid";
  function sessionId() {
    let sid = null;
    try { sid = localStorage.getItem(SID_KEY); } catch { /* ruxsat yōq */ }
    if (!sid || !/^[A-Za-z0-9_-]{8,64}$/.test(sid)) {
      sid = (crypto.randomUUID ? crypto.randomUUID() : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`).replace(/[^A-Za-z0-9_-]/g, "");
      try { localStorage.setItem(SID_KEY, sid); } catch { /* ruxsat yōq */ }
    }
    return sid;
  }

  function renderStats(data) {
    if (data.online !== undefined) $$("[data-stat-online]").forEach((node) => { node.textContent = fmt(Math.max(1, data.online)); });
    if (data.total_views !== undefined) $$("[data-stat-views]").forEach((node) => { node.textContent = fmt(data.total_views); });
    if (data.views !== undefined) $$("[data-lesson-views]").forEach((node) => { node.textContent = fmt(data.views); });
  }

  const sid = sessionId();
  let heartbeat = null;
  async function ping() {
    try { renderStats(await api("/api/presence", { sid })); } catch { /* tarmoq yōq — keyingi safar */ }
  }
  function startHeartbeat() {
    clearInterval(heartbeat);
    ping();
    heartbeat = setInterval(ping, 30000);
  }
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) clearInterval(heartbeat);
    else startHeartbeat();
  });
  startHeartbeat();

  // Dars kōrişi: bitta brauzer sessiyasida har bir dars bir marta hisoblanadi
  const lessonKey = $("[data-lesson]")?.dataset.lesson;
  if (lessonKey) {
    const seenKey = `yd-viewed:${lessonKey}`;
    let seen = false;
    try { seen = sessionStorage.getItem(seenKey) === "1"; } catch { /* ruxsat yōq */ }
    const request = seen
      ? api(`/api/stats?lesson=${encodeURIComponent(lessonKey)}`)
      : api("/api/views", { key: lessonKey }).then((data) => {
        try { sessionStorage.setItem(seenKey, "1"); } catch { /* ruxsat yōq */ }
        return data;
      });
    request.then(renderStats).catch(() => { /* statistika ixtiyoriy */ });
  }

  // ============================================================ 3. Şarhlar
  const KIND_ICON = { praise: "kind_praise", suggestion: "kind_suggestion", issue: "kind_issue" };
  const dateFormat = new Intl.DateTimeFormat(LANG === "en" ? "en-GB" : LANG, { day: "numeric", month: "short", year: "numeric" });
  const stars = (n) => "★".repeat(n) + "☆".repeat(5 - n);
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  function reviewItem(review, showTarget) {
    const item = el("li", `review review-${review.kind}`);
    const head = el("div", "review-head");
    const avatar = el("span", "review-avatar", (review.name || tx("guest")).trim().charAt(0).toUpperCase() || "?");
    avatar.setAttribute("aria-hidden", "true");
    const who = el("div", "review-who");
    who.append(el("strong", "", review.name || tx("guest")));
    const meta = el("small", "review-meta");
    const date = new Date(review.created_at);
    meta.textContent = Number.isNaN(date.getTime()) ? "" : dateFormat.format(date);
    who.append(meta);
    const rating = el("span", "review-stars", stars(review.rating));
    rating.setAttribute("aria-label", tx("star_n", { n: review.rating }));
    rating.setAttribute("role", "img");
    head.append(avatar, who, rating);
    item.append(head);

    const tags = el("div", "review-tags");
    tags.append(el("span", `review-kind kind-${review.kind}`, tx(KIND_ICON[review.kind] || "kind_praise")));
    if (showTarget) {
      if (review.target_url) {
        const link = el("a", "review-target", `📖 ${review.target_title}`);
        link.href = review.target_url;
        tags.append(link);
      } else {
        tags.append(el("span", "review-target", `🌐 ${tx("about_site")}`));
      }
    }
    item.append(tags);
    item.append(el("p", "review-text", review.text));
    return item;
  }

  function setupFeedback(section) {
    const list = $("[data-review-list]", section);
    const more = $("[data-review-more]", section);
    const form = $("[data-review-form]", section);
    const status = $("[data-form-status]", form);
    const PAGE = 10;
    let target = section.dataset.listTarget;
    let offset = 0;
    let total = 0;

    function renderSummary(data) {
      const avg = data.average;
      $("[data-rating-avg]", section).textContent = avg ? avg.toFixed(1) : "—";
      $("[data-rating-stars]", section).textContent = stars(Math.round(avg || 0));
      $("[data-rating-count]", section).textContent = tx("reviews_count", { n: fmt(data.count) });
      const max = Math.max(1, ...Object.values(data.distribution || {}));
      Object.entries(data.distribution || {}).forEach(([n, count]) => {
        const bar = $(`[data-rating-bar="${n}"]`, section);
        const num = $(`[data-rating-num="${n}"]`, section);
        if (bar) bar.style.width = `${(count / max) * 100}%`;
        if (num) num.textContent = fmt(count);
      });
    }

    async function load(reset) {
      if (reset) offset = 0;
      try {
        const data = await api(`/api/reviews?target=${encodeURIComponent(target)}&lang=${LANG}&limit=${PAGE}&offset=${offset}`);
        if (reset) list.replaceChildren();
        renderSummary(data);
        total = data.count;
        data.reviews.forEach((review) => list.append(reviewItem(review, target === "all")));
        offset += data.reviews.length;
        if (!list.children.length) list.append(el("li", "review-empty", tx("reviews_empty")));
        more.hidden = offset >= total;
      } catch {
        if (reset) list.replaceChildren(el("li", "review-empty", tx("err_generic")));
      }
    }

    more.addEventListener("click", () => load(false));
    $$("[data-review-filter]", section).forEach((button) => button.addEventListener("click", () => {
      target = button.dataset.reviewFilter;
      $$("[data-review-filter]", section).forEach((other) => {
        other.classList.toggle("active", other === button);
        other.setAttribute("aria-pressed", String(other === button));
      });
      load(true);
    }));

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      status.className = "form-status";
      if (!data.rating) { status.textContent = tx("err_rating"); status.classList.add("error"); return; }
      if ((data.text || "").trim().length < 3) { status.textContent = tx("err_text"); status.classList.add("error"); form.text.focus(); return; }
      const button = $("button[type=submit]", form);
      button.disabled = true;
      button.textContent = tx("sending");
      try {
        await api("/api/reviews", { ...data, lang: LANG });
        form.reset();
        status.textContent = tx("review_thanks");
        status.classList.add("success");
        toast(tx("review_thanks"));
        window.ydConfetti?.(innerWidth / 2, innerHeight / 2, 40);
        load(true);
      } catch (failure) {
        status.textContent = errorText(failure);
        status.classList.add("error");
      } finally {
        button.disabled = false;
        button.textContent = tx("send");
      }
    });

    // Rōyxat ekranga yaqinlaşganda yuklanadi (dars sahifasini sekinlaştirmaslik uçun)
    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver((entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          observer.disconnect();
          load(true);
        }
      }, { rootMargin: "400px" });
      observer.observe(section);
    } else {
      load(true);
    }
  }
  $$("[data-feedback]").forEach(setupFeedback);

  // ============================================================ 4. Boḡlaniş oynasi
  const modal = $("[data-contact-modal]");
  if (modal) {
    const form = $("[data-contact-form]", modal);
    const status = $("[data-form-status]", form);
    const myList = $("[data-my-messages]", modal);
    const timeFormat = new Intl.DateTimeFormat(LANG === "en" ? "en-GB" : LANG, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

    // Foydalanuvçining ōzi yuborgan xabarlari (şu brauzer — sid bōyiça)
    function myMessageItem(message, fresh) {
      const item = el("li", `my-message${fresh ? " fresh" : ""}`);
      const head = el("div", "my-message-head");
      head.append(el("strong", "", tx(`topic_${message.topic}`)));
      const date = new Date(message.created_at);
      head.append(el("span", "", Number.isNaN(date.getTime()) ? "" : timeFormat.format(date)));
      head.append(el("span", "my-message-status", tx("message_delivered")));
      item.append(head, el("p", "", message.text));
      return item;
    }
    function showEmpty() {
      myList.replaceChildren(el("li", "my-message-empty", tx("my_messages_empty")));
    }
    async function loadMine() {
      try {
        const data = await api(`/api/contact/mine?sid=${encodeURIComponent(sid)}`);
        if (data.messages.length) myList.replaceChildren(...data.messages.map((m) => myMessageItem(m, false)));
        else showEmpty();
      } catch { if (!myList.children.length) showEmpty(); }
    }

    const open = (topic) => {
      loadMine();
      if (topic) form.topic.value = topic;
      if (typeof modal.showModal === "function") modal.showModal();
      else modal.setAttribute("open", "");
      setTimeout(() => form.name.focus(), 30);
    };
    const close = () => (typeof modal.close === "function" ? modal.close() : modal.removeAttribute("open"));
    $$("[data-contact-open]").forEach((button) => button.addEventListener("click", () => open()));
    $("[data-contact-close]", modal).addEventListener("click", close);
    modal.addEventListener("click", (event) => { if (event.target === modal) close(); });
    $$("[data-topic-pick]", modal).forEach((card) => card.addEventListener("click", () => {
      form.topic.value = card.dataset.topicPick;
      form.text.focus();
    }));
    if (location.hash === "#aloqa") open();

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      status.className = "form-status";
      if ((data.name || "").trim().length < 2 || (data.contact || "").trim().length < 3 || (data.text || "").trim().length < 5) {
        status.textContent = tx("err_fields");
        status.classList.add("error");
        return;
      }
      const button = $("button[type=submit]", form);
      button.disabled = true;
      button.textContent = tx("sending");
      try {
        const result = await api("/api/contact", { ...data, lang: LANG, sid });
        // Ism va aloqa ma’lumoti keyingi xabar uçun saqlanib qoladi
        form.text.value = "";
        status.textContent = tx("contact_thanks");
        status.classList.add("success");
        toast(tx("contact_thanks"));
        if (result.message) {
          $(".my-message-empty", myList)?.remove();
          myList.prepend(myMessageItem(result.message, true));
          myList.scrollTop = 0;
        }
      } catch (failure) {
        status.textContent = errorText(failure);
        status.classList.add("error");
      } finally {
        button.disabled = false;
        button.textContent = tx("send");
      }
    });
  }
})();
