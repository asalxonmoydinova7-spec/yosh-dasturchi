/* Yoş dasturçi — umumiy sahifa skriptlari */
(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const LANG = (window.YD && window.YD.lang) || document.documentElement.lang || "uz";
  const STRINGS = {
    uz: {
      done_toast: "Barakalla! Dars ōzlaştirildi ✓", done: "Ōzlaştirildi!", complete: "Darsni ōzlaştirdim",
      chapter_done: "✓ {done} / {total} dars ōzlaştirildi", chapter_total: "{total} dars",
      quiz_first: "Tōḡri! Zōr 🎉", quiz_later: "Tōḡri! Endi tuşunarli 👍", quiz_wrong: "Afsus, bu notōḡri. Yana urinib kōring!",
      read_time: "⏱ {n} daqiqa ōqiş", no_results: "“{q}” bōyiça heç narsa topilmadi.",
      found: "“{q}” bōyiça {n} ta natija topildi.", none: "“{q}” bōyiça heç narsa topilmadi. Boşqa sōz bilan urinib kōring.",
      hello: "Salom, dunyo!",
    },
    ru: {
      done_toast: "Молодец! Урок изучен ✓", done: "Изучено!", complete: "Я изучил урок",
      chapter_done: "✓ изучено {done} из {total}", chapter_total: "уроков: {total}",
      quiz_first: "Верно! Отлично 🎉", quiz_later: "Верно! Теперь понятно 👍", quiz_wrong: "Увы, неверно. Попробуйте ещё раз!",
      read_time: "⏱ {n} мин чтения", no_results: "По запросу «{q}» ничего не найдено.",
      found: "По запросу «{q}» найдено: {n}.", none: "По запросу «{q}» ничего не найдено. Попробуйте другое слово.",
      hello: "Привет, мир!",
    },
    en: {
      done_toast: "Well done! Lesson completed ✓", done: "Completed!", complete: "I’ve learned this lesson",
      chapter_done: "✓ {done} / {total} lessons completed", chapter_total: "{total} lessons",
      quiz_first: "Correct! Great 🎉", quiz_later: "Correct! Now you’ve got it 👍", quiz_wrong: "Sorry, that’s not right. Try again!",
      read_time: "⏱ {n} min read", no_results: "Nothing found for “{q}”.",
      found: "{n} results found for “{q}”.", none: "Nothing found for “{q}”. Try another word.",
      hello: "Hello, world!",
    },
  };
  const tx = (key, vars = {}) => String((STRINGS[LANG] || STRINGS.uz)[key] ?? STRINGS.uz[key]).replace(/\{(\w+)\}/g, (_, name) => vars[name] ?? "");
  // Tanlangan tilni eslab qoliş (boş sahifaga kirganda şu til oçiladi)
  document.cookie = `yd-lang=${LANG}; path=/; max-age=31536000; samesite=lax`;
  const store = {
    get(key, fallback) {
      try { const value = JSON.parse(localStorage.getItem(key)); return value ?? fallback; } catch { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* xotira tōlgan yoki taqiqlangan */ }
    },
  };

  // ------------------------------------------------------------ kiçik xabar
  function toast(message, duration = 2600) {
    $(".toast")?.remove();
    const node = document.createElement("div");
    node.className = "toast";
    node.setAttribute("role", "status");
    node.textContent = message;
    document.body.append(node);
    setTimeout(() => node.remove(), duration);
  }
  window.ydToast = toast;

  // ------------------------------------------------------------ konfetti
  const COLORS = ["#4f46e5", "#14b8a6", "#f5b82e", "#e5537b", "#3b82f6", "#22c55e"];
  function confetti(x = innerWidth / 2, y = innerHeight / 3, count = 60) {
    if (reducedMotion) return;
    const layer = document.createElement("div");
    layer.className = "confetti-layer";
    layer.setAttribute("aria-hidden", "true");
    for (let i = 0; i < count; i += 1) {
      const piece = document.createElement("span");
      const angle = Math.random() * Math.PI * 2;
      const power = 90 + Math.random() * 230;
      piece.className = "confetti-piece";
      piece.style.cssText = `left:${x}px;top:${y}px;background:${COLORS[i % COLORS.length]};animation-delay:${Math.random() * 120}ms`;
      piece.style.setProperty("--dx", `${Math.cos(angle) * power}px`);
      piece.style.setProperty("--dy", `${Math.sin(angle) * power * 0.6 - 120}px`);
      piece.style.setProperty("--spin", `${Math.random() * 720 - 360}deg`);
      if (i % 3 === 0) piece.style.borderRadius = "50%";
      layer.append(piece);
    }
    document.body.append(layer);
    setTimeout(() => layer.remove(), 1800);
  }
  window.ydConfetti = confetti;

  // ------------------------------------------------------------ mavzu
  $("[data-theme-toggle]")?.addEventListener("click", () => {
    const root = document.documentElement;
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("yd-theme", root.dataset.theme);
  });

  // ------------------------------------------------------------ mobil: drawer panellar (Mundarija va Uşbu sahifada)
  const backdrop = $("[data-drawer-backdrop]");
  const drawers = {
    menu: { panel: $("#sidebar"), button: $(".menu-toggle"), query: "(max-width: 860px)" },
    toc: { panel: $("#page-toc"), button: $("[data-toc-toggle]"), query: "(max-width: 1240px)" },
  };
  let openDrawer = null;
  let lastFocus = null;
  function setDrawer(name, open) {
    const drawer = drawers[name];
    if (!drawer?.panel) return;
    if (open && openDrawer && openDrawer !== name) setDrawer(openDrawer, false);
    drawer.panel.classList.toggle("open", open);
    drawer.button?.setAttribute("aria-expanded", String(open));
    openDrawer = open ? name : openDrawer === name ? null : openDrawer;
    if (backdrop) backdrop.hidden = !openDrawer;
    document.documentElement.classList.toggle("drawer-open", Boolean(openDrawer));
    if (open) {
      lastFocus = document.activeElement;
      drawer.panel.setAttribute("tabindex", "-1");
      drawer.panel.focus({ preventScroll: true });
    } else if (lastFocus && drawer.panel.contains(document.activeElement)) {
      lastFocus.focus({ preventScroll: true });
    }
  }
  const closeDrawers = () => openDrawer && setDrawer(openDrawer, false);
  if (!drawers.menu.panel && drawers.menu.button) drawers.menu.button.hidden = true;
  drawers.menu.button?.addEventListener("click", () => setDrawer("menu", openDrawer !== "menu"));
  // “Uşbu sahifada” tugmasi faqat sahifada bōlimlar bōlsa kōrinadi
  if (drawers.toc.panel && drawers.toc.button && $("[data-toc-link]", drawers.toc.panel)) {
    drawers.toc.button.hidden = false;
    drawers.toc.button.addEventListener("click", () => setDrawer("toc", openDrawer !== "toc"));
    drawers.toc.panel.addEventListener("click", (event) => { if (event.target.closest("a")) setDrawer("toc", false); });
  }
  backdrop?.addEventListener("click", closeDrawers);
  // Ekran kattalaşsa (planşetni burganda), oçiq drawer yopiladi
  Object.entries(drawers).forEach(([name, drawer]) => {
    window.matchMedia(drawer.query).addEventListener?.("change", (event) => { if (!event.matches && openDrawer === name) setDrawer(name, false); });
  });
  $(".toc-link.active")?.scrollIntoView({ block: "center" });

  // ------------------------------------------------------------ mobil: qidiriş va “til + sozlamalar”
  const searchToggle = $("[data-search-toggle]");
  const actionsToggle = $("[data-actions-toggle]");
  const actionsPanel = $("[data-top-actions]");
  function setSearch(open) {
    document.documentElement.classList.toggle("search-open", open);
    searchToggle?.setAttribute("aria-expanded", String(open));
    if (open) { setActions(false); $("[data-search-input]")?.focus(); }
  }
  function setActions(open) {
    actionsPanel?.classList.toggle("open", open);
    actionsToggle?.setAttribute("aria-expanded", String(open));
    if (open) setSearch(false);
  }
  searchToggle?.addEventListener("click", () => setSearch(!document.documentElement.classList.contains("search-open")));
  actionsToggle?.addEventListener("click", () => setActions(!actionsPanel.classList.contains("open")));
  document.addEventListener("click", (event) => {
    if (actionsPanel?.classList.contains("open") && !event.target.closest("[data-top-actions], [data-actions-toggle], .look-panel")) setActions(false);
    if (document.documentElement.classList.contains("search-open") && !event.target.closest("[data-search-box], [data-search-toggle]")) setSearch(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    closeDrawers();
    setActions(false);
    if (document.documentElement.classList.contains("search-open")) setSearch(false);
  });

  // ------------------------------------------------------------ PWA: service worker va “Ilovani ōrnatiş”
  const secure = window.isSecureContext || ["localhost", "127.0.0.1"].includes(location.hostname);
  if ("serviceWorker" in navigator && secure) {
    const registerWorker = () => navigator.serviceWorker.register("/service-worker.js").catch(() => {});
    if (document.readyState === "complete") registerWorker();
    else window.addEventListener("load", registerWorker, { once: true });
  }
  const installButton = $("[data-install]");
  const standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  let installEvent = null;
  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    installEvent = event;
    if (installButton) installButton.hidden = false;
  });
  window.addEventListener("appinstalled", () => { if (installButton) installButton.hidden = true; installEvent = null; });
  if (installButton && isIOS && !standalone) installButton.hidden = false; // iOS’da “Asosiy ekranga” yōriqnomasi
  installButton?.addEventListener("click", async () => {
    if (installEvent) {
      installEvent.prompt();
      await installEvent.userChoice.catch(() => null);
      installEvent = null;
      installButton.hidden = true;
    } else {
      toast(installButton.dataset.iosHint, 9000);
    }
  });

  // ------------------------------------------------------------ progress
  const PROGRESS_KEY = "yd-done-lessons";
  let done = new Set(store.get(PROGRESS_KEY, []));
  function renderProgress() {
    $$("[data-lesson-key]").forEach((node) => node.classList.toggle("is-done", done.has(node.dataset.lessonKey)));
    const bar = $("[data-progress-bar]");
    if (bar) {
      const total = Number(bar.dataset.total) || 1;
      const count = [...done].filter((key) => $(`[data-lesson-key="${CSS.escape(key)}"]`)).length;
      bar.querySelector("span").style.width = `${(count / total) * 100}%`;
      bar.setAttribute("aria-valuenow", String(count));
      const text = $("[data-progress-text]");
      if (text) text.textContent = `${count} / ${total}`;
    }
    $$("[data-chapter-progress]").forEach((node) => {
      const total = Number(node.dataset.chapterTotal);
      const count = [...done].filter((key) => key.startsWith(`${node.dataset.chapterProgress}/`)).length;
      node.textContent = count ? tx("chapter_done", { done: count, total }) : tx("chapter_total", { total });
      node.classList.toggle("done", count >= total);
    });
  }
  const lessonNode = $("[data-lesson]");
  const completeButton = $("[data-complete]");
  function renderCompleteButton() {
    if (!completeButton || !lessonNode) return;
    const isDone = done.has(lessonNode.dataset.lesson);
    completeButton.setAttribute("aria-pressed", String(isDone));
    $("[data-complete-label]", completeButton).textContent = isDone ? tx("done") : tx("complete");
  }
  completeButton?.addEventListener("click", () => {
    const key = lessonNode.dataset.lesson;
    if (done.has(key)) done.delete(key);
    else {
      done.add(key);
      const box = completeButton.getBoundingClientRect();
      confetti(box.left + box.width / 2, box.top, 70);
      toast(tx("done_toast"));
    }
    store.set(PROGRESS_KEY, [...done]);
    renderProgress();
    renderCompleteButton();
  });
  renderProgress();
  renderCompleteButton();

  // ------------------------------------------------------------ kod tablari
  // Bir tab tanlansa, sahifadagi barça tab guruhlarida şu til tanlanadi (d2l.ai kabi).
  const TAB_KEY = "yd-code-lang";
  function selectLanguage(language, save) {
    $$("[data-tabs]").forEach((group) => {
      const tabs = $$(".tab", group);
      const target = tabs.find((tab) => tab.dataset.lang === language || (language === "python" && tab.dataset.lang === "python-run"));
      if (!target) return;
      tabs.forEach((tab) => {
        const active = tab === target;
        tab.setAttribute("aria-selected", String(active));
        tab.tabIndex = active ? 0 : -1;
        document.getElementById(tab.getAttribute("aria-controls")).hidden = !active;
      });
    });
    if (save) store.set(TAB_KEY, language);
  }
  $$("[data-tabs]").forEach((group) => {
    const tabs = $$(".tab", group);
    tabs.forEach((tab, index) => {
      tab.tabIndex = index === 0 ? 0 : -1;
      tab.addEventListener("click", () => selectLanguage(tab.dataset.lang.replace("-run", ""), true));
      tab.addEventListener("keydown", (event) => {
        if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
        const next = tabs[(index + (event.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
        next.click();
        next.focus();
      });
    });
  });
  const savedLanguage = store.get(TAB_KEY, null);
  if (savedLanguage) selectLanguage(savedLanguage, false);

  // ------------------------------------------------------------ testlar
  $$("[data-quiz]").forEach((quiz) => {
    const questions = $$(".quiz-q", quiz);
    const score = $("[data-quiz-score]", quiz);
    let correctCount = 0;
    let answered = 0;
    questions.forEach((question) => {
      const answer = Number(question.dataset.answer);
      const feedback = $(".quiz-feedback", question);
      let firstTry = true;
      $$(".quiz-opt", question).forEach((option) => {
        option.addEventListener("click", () => {
          const index = Number(option.dataset.i);
          if (index === answer) {
            option.classList.add("correct");
            $$(".quiz-opt", question).forEach((other) => { other.disabled = true; });
            feedback.className = "quiz-feedback ok";
            feedback.textContent = firstTry ? tx("quiz_first") : tx("quiz_later");
            const explain = $(".quiz-explain", question);
            if (explain) explain.hidden = false;
            answered += 1;
            if (firstTry) correctCount += 1;
            score.textContent = `${correctCount} / ${questions.length}`;
            if (answered === questions.length && correctCount === questions.length) {
              const box = quiz.getBoundingClientRect();
              confetti(box.left + box.width / 2, box.top + 30, 50);
            }
          } else {
            firstTry = false;
            option.classList.add("wrong");
            option.disabled = true;
            feedback.className = "quiz-feedback no";
            feedback.textContent = tx("quiz_wrong");
          }
        });
      });
    });
  });

  // ------------------------------------------------------------ "Uşbu sahifada" scrollspy
  const tocLinks = $$("[data-toc-link]");
  if (tocLinks.length && "IntersectionObserver" in window) {
    const byId = new Map(tocLinks.map((link) => [decodeURIComponent(link.hash.slice(1)), link]));
    const headings = [...byId.keys()].map((id) => document.getElementById(id)).filter(Boolean);
    const visible = new Set();
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((entry) => (entry.isIntersecting ? visible.add(entry.target) : visible.delete(entry.target)));
      const current = headings.find((heading) => visible.has(heading));
      if (!current) return;
      tocLinks.forEach((link) => link.classList.toggle("active", link === byId.get(current.id)));
    }, { rootMargin: "-70px 0px -65% 0px" });
    headings.forEach((heading) => spy.observe(heading));
  }

  // ------------------------------------------------------------ ōqiş vaqti va çop etiş
  const readTime = $("[data-read-time]");
  if (readTime) {
    const words = ($(".lesson-body")?.textContent || "").trim().split(/\s+/).length;
    readTime.textContent = tx("read_time", { n: Math.max(1, Math.round(words / 120)) });
  }
  $("[data-print]")?.addEventListener("click", () => window.print());

  // ------------------------------------------------------------ qidiruv
  let indexPromise = null;
  const loadIndex = () => {
    indexPromise ??= fetch((window.YD && window.YD.searchIndex) || `/${LANG}/qidiruv.json`).then((response) => response.json()).catch(() => []);
    return indexPromise;
  };
  // Eski va yangi alifbo bir xil topilsin: sh→ş, ch→ç, o‘/o'→ō, g‘/g'→ḡ (sōrov ham, matn ham)
  const normalize = (text) => text.toLowerCase()
    .replace(/[‘’ʻʼ`']/g, "'")
    .replace(/sh/g, "ş").replace(/ch/g, "ç")
    .replace(/o'/g, "ō").replace(/g'/g, "ḡ");
  // Normallaşgan sōzni asl matnda belgilaş uçun: ş ikkala yozuvni ham tanisin
  const VARIANTS = { "ş": "(?:ş|sh)", "ç": "(?:ç|ch)", "ō": "(?:ō|o[‘’ʻʼ`'])", "ḡ": "(?:ḡ|g[‘’ʻʼ`'])", "'": "[‘’ʻʼ`']" };
  const termPattern = (term) => [...term].map((ch) => VARIANTS[ch] || ch.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("");
  const escapeHtml = (text) => text.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
  function search(entries, query) {
    const words = normalize(query).split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    return entries.map((entry) => {
      const title = normalize(entry.title);
      const text = normalize(entry.text);
      let score = 0;
      for (const word of words) {
        if (title.includes(word)) score += 10;
        const count = text.split(word).length - 1;
        if (!count && !title.includes(word)) return null;
        score += Math.min(count, 8);
      }
      return { ...entry, score };
    }).filter(Boolean).sort((a, b) => b.score - a.score);
  }
  function snippet(entry, query) {
    const word = normalize(query).split(/\s+/).filter(Boolean)[0] || "";
    const position = Math.max(0, normalize(entry.text).indexOf(word));
    const start = Math.max(0, position - 50);
    let piece = escapeHtml(entry.text.slice(start, start + 150));
    normalize(query).split(/\s+/).filter(Boolean).forEach((term) => {
      piece = piece.replace(new RegExp(`(${termPattern(term)})`, "gi"), "<mark>$1</mark>");
    });
    return `${start > 0 ? "…" : ""}${piece}…`;
  }
  const label = (entry) => `${entry.number ? `${entry.number}. ` : ""}${escapeHtml(entry.title)}`;

  const searchInput = $("[data-search-input]");
  const dropdown = $("[data-search-dropdown]");
  let selected = -1;
  async function updateDropdown() {
    const query = searchInput.value.trim();
    if (query.length < 2) { dropdown.hidden = true; return; }
    const results = search(await loadIndex(), query).slice(0, 6);
    selected = -1;
    dropdown.innerHTML = results.length
      ? results.map((entry) => `<a class="search-hit" href="${entry.url}"><strong>${label(entry)}</strong><small>${snippet(entry, query)}</small></a>`).join("")
      : `<div class="search-empty">${escapeHtml(tx("no_results", { q: query }))}</div>`;
    dropdown.hidden = false;
  }
  if (searchInput) {
    searchInput.addEventListener("focus", loadIndex, { once: true });
    searchInput.addEventListener("input", updateDropdown);
    searchInput.addEventListener("keydown", (event) => {
      const hits = $$(".search-hit", dropdown);
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        if (!hits.length) return;
        selected = (selected + (event.key === "ArrowDown" ? 1 : hits.length - 1)) % hits.length;
        hits.forEach((hit, i) => hit.classList.toggle("selected", i === selected));
      } else if (event.key === "Enter" && selected >= 0 && hits[selected]) {
        event.preventDefault();
        location.href = hits[selected].href;
      } else if (event.key === "Escape") {
        dropdown.hidden = true;
        searchInput.blur();
      }
    });
    document.addEventListener("click", (event) => { if (!event.target.closest("[data-search-box]")) dropdown.hidden = true; });
    document.addEventListener("keydown", (event) => {
      if (event.key === "/" && !event.target.closest("input, textarea, select")) {
        event.preventDefault();
        if (searchToggle && getComputedStyle(searchToggle).display !== "none") setSearch(true);
        else searchInput.focus();
      }
    });
  }
  const pageInput = $("[data-search-page-input]");
  if (pageInput) {
    const query = new URLSearchParams(location.search).get("q") || "";
    pageInput.value = query;
    if (searchInput) searchInput.value = query;
    const status = $("[data-search-status]");
    const list = $("[data-search-results]");
    if (query) {
      loadIndex().then((entries) => {
        const results = search(entries, query);
        status.textContent = results.length ? tx("found", { q: query, n: results.length }) : tx("none", { q: query });
        list.innerHTML = results.map((entry) => `<li><a href="${entry.url}"><strong>${label(entry)}</strong><small>${escapeHtml(entry.chapter)}</small><small>${snippet(entry, query)}</small></a></li>`).join("");
      });
    }
  }

  // ------------------------------------------------------------ paydo bōliş animatsiyasi
  const revealNodes = $$(".reveal, .feature, .chapter-card, .book-chapter, .lesson-card, .code-tabs, .runner, .quiz, .widget, .callout");
  if (!reducedMotion && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const node = entry.target;
        node.classList.add("is-visible");
        observer.unobserve(node);
        setTimeout(() => node.classList.remove("reveal-ready", "is-visible"), 1300);
      });
    }, { threshold: 0.1, rootMargin: "0px 0px -30px 0px" });
    revealNodes.forEach((node, index) => {
      if (node.getBoundingClientRect().top < innerHeight * 0.9) return; // birinçi ekrandagilar darhol kōrinadi
      node.classList.add("reveal-ready");
      const order = Number(getComputedStyle(node).getPropertyValue("--i")) || index % 4;
      node.style.setProperty("--reveal-delay", `${order * 60}ms`);
      observer.observe(node);
    });
  }

  // ------------------------------------------------------------ boş sahifadagi yozilayotgan kod
  const typing = $("[data-typing]");
  if (typing) {
    const output = $("[data-typing-output]");
    const source = typing.textContent;
    const highlight = (text) => escapeHtml(text)
      .replace(/\b(for|in)\b/g, '<span class="kw">$1</span>')
      .replace(/\b(range|print)\b/g, '<span class="fn">$1</span>')
      .replace(/(&quot;.*?(?:&quot;|$))/g, '<span class="str">$1</span>')
      .replace(/\b(\d+)\b/g, '<span class="num">$1</span>');
    const play = async () => {
      output.textContent = "";
      for (let i = 0; i <= source.length; i += 1) {
        typing.innerHTML = `${highlight(source.slice(0, i))}<span class="caret"></span>`;
        await new Promise((resolve) => setTimeout(resolve, reducedMotion ? 0 : 45));
      }
      for (let i = 0; i < 3; i += 1) {
        await new Promise((resolve) => setTimeout(resolve, reducedMotion ? 0 : 420));
        const line = document.createElement("span");
        line.textContent = `${tx("hello")} ${i}`;
        output.append(line);
      }
      setTimeout(play, 4200);
    };
    play();
  }

  // ------------------------------------------------------------ ōyin yulduzlari
  const STARS_KEY = "yd-game-stars";
  function renderStars() {
    const all = store.get(STARS_KEY, {});
    let total = 0;
    Object.values(all).forEach((list) => { if (Array.isArray(list)) list.forEach((value) => { total += Number(value) || 0; }); });
    $$("[data-game-stars]").forEach((node) => {
      const list = Array.isArray(all[node.dataset.gameStars]) ? all[node.dataset.gameStars] : [];
      const earned = list.reduce((sum, value) => sum + (Number(value) || 0), 0);
      const possible = (Number(node.dataset.gameLevels) || 1) * 3;
      node.textContent = `★ ${earned} / ${possible}`;
      node.classList.toggle("has-stars", earned > 0);
      node.classList.toggle("all-stars", earned >= possible);
    });
    $$("[data-total-stars]").forEach((node) => { node.textContent = String(total); });
    $$("[data-total-stars-mini]").forEach((node) => { node.textContent = total ? `★ ${total}` : ""; });
  }
  renderStars();
  document.addEventListener("yd:stars-changed", renderStars);
  // Akkauntdan tiklangan natijalar (sync.js) — sahifani qayta yuklamasdan yangilanadi
  document.addEventListener("yd:progress-synced", () => {
    done = new Set(store.get(PROGRESS_KEY, []));
    renderProgress();
    renderCompleteButton();
    renderStars();
  });
  window.addEventListener("storage", (event) => {
    if (event.key === STARS_KEY) renderStars();
    if (event.key === PROGRESS_KEY) { done = new Set(store.get(PROGRESS_KEY, [])); renderProgress(); renderCompleteButton(); }
  });

  // ------------------------------------------------------------ kod ranglari (Prism)
  window.addEventListener("load", () => { if (window.Prism) window.Prism.highlightAll(); });
})();
