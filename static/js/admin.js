/* Admin paneli: tasdiqlaş oynasi, qisqa xabarlar, qorongi rejim, grafik tooltip’i, “hozir saytda” yangilaniși. */
(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  // ---- xavfli amallar oldidan sayt uslubidagi tasdiqlaş oynasi
  const dialog = $("[data-confirm-dialog]");
  let pending = null;
  document.addEventListener("submit", (event) => {
    const form = event.target.closest("form[data-confirm]");
    if (!form || form.dataset.confirmed) return;
    event.preventDefault();
    if (!dialog || typeof dialog.showModal !== "function") {
      if (window.confirm(form.dataset.confirm)) { form.dataset.confirmed = "1"; form.submit(); }
      return;
    }
    pending = form;
    $("[data-confirm-text]", dialog).textContent = form.dataset.confirm;
    dialog.returnValue = "";
    dialog.showModal();
  });
  if (dialog) {
    dialog.addEventListener("close", () => {
      if (dialog.returnValue === "ok" && pending) { pending.dataset.confirmed = "1"; pending.submit(); }
      pending = null;
    });
  }

  // ---- kiriş sahifasi: parolni kōrsatiş / yaşiriş (telefonda nima yozilganini tekşiriş uçun)
  const passToggle = $("[data-pass-toggle]");
  passToggle?.addEventListener("click", () => {
    const input = $("[data-password]");
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    passToggle.setAttribute("aria-pressed", String(show));
    passToggle.textContent = show ? "🙈" : "👁";
    input.focus();
  });

  // ---- qisqa xabarlar 6 soniyadan keyin yōqoladi
  $$(".toast").forEach((toast, index) => {
    const hide = () => { toast.classList.add("hide"); setTimeout(() => toast.remove(), 320); };
    $("[data-toast-close]", toast)?.addEventListener("click", hide);
    setTimeout(hide, 6000 + index * 600);
  });

  // ---- yoruḡ / qorongi rejim (localStorage’da eslab qolinadi)
  const toggle = $("[data-theme-toggle]");
  const isDark = () => {
    const forced = document.documentElement.dataset.theme;
    return forced ? forced === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
  };
  const paintToggle = () => {
    if (!toggle) return;
    $("[data-theme-icon]", toggle).textContent = isDark() ? "☀️" : "🌙";
    $("[data-theme-label]", toggle).textContent = isDark() ? "Yoruḡ rejim" : "Qorongi rejim";
  };
  toggle?.addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("yd-admin-theme", next); } catch (e) { /* maxfiy rejim */ }
    paintToggle();
  });
  paintToggle();

  // ---- faollik grafigi: kun ustiga kelganda vertikal çiziq va tooltip
  $$("[data-chart]").forEach((chart) => {
    const svg = $("svg", chart);
    const tip = $("[data-tooltip]", chart);
    const cross = $("[data-crosshair]", chart);
    const lines = $$("polyline", svg).map((line) => line.getAttribute("points").split(" ").map((p) => p.split(",").map(Number)));
    const NS = "http://www.w3.org/2000/svg";
    const dots = lines.map((_, i) => {
      const dot = document.createElementNS(NS, "circle");
      dot.setAttribute("r", "4.5");
      dot.setAttribute("class", `hover-dot dot-${i + 1}`);
      dot.style.display = "none";
      svg.appendChild(dot);
      return dot;
    });
    const hide = () => { tip.hidden = true; cross.classList.remove("on"); dots.forEach((d) => { d.style.display = "none"; }); };
    const rects = $$(".hit", svg);
    rects.forEach((rect, index) => {
      rect.setAttribute("tabindex", "-1");
      const show = () => {
        const x = Number(rect.dataset.x);
        cross.setAttribute("x1", x);
        cross.setAttribute("x2", x);
        cross.classList.add("on");
        dots.forEach((dot, i) => {
          const [px, py] = lines[i][index];
          dot.setAttribute("cx", px);
          dot.setAttribute("cy", py);
          dot.style.display = "";
        });
        tip.replaceChildren();
        const title = document.createElement("b");
        title.textContent = rect.dataset.date;
        tip.append(title);
        [["Kirişlar", rect.dataset.logins, 1], ["Yangi foydalanuvçilar", rect.dataset.new, 2]].forEach(([label, value, n]) => {
          const row = document.createElement("div");
          const sw = document.createElement("span");
          sw.className = `swatch swatch-${n}`;
          const name = document.createElement("span");
          name.textContent = label;
          const num = document.createElement("span");
          num.textContent = value;
          row.append(sw, name, num);
          tip.append(row);
        });
        const box = svg.getBoundingClientRect();
        const scale = box.width / svg.viewBox.baseVal.width;
        const left = Math.min(Math.max(x * scale, 80), box.width - 80);
        const top = Math.min(...lines.map((l) => l[index][1])) * scale;
        tip.style.left = `${left}px`;
        tip.style.top = `${Math.max(top, 50)}px`;
        tip.hidden = false;
      };
      rect.addEventListener("mouseenter", show);
      rect.addEventListener("touchstart", show, { passive: true });
    });
    svg.addEventListener("mouseleave", hide);
    // klaviatura: grafikka fokus berib, ← → bilan kunlar bōyiça yuriş
    svg.setAttribute("tabindex", "0");
    let current = rects.length - 1;
    svg.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      event.preventDefault();
      current = Math.min(Math.max(current + (event.key === "ArrowRight" ? 1 : -1), 0), rects.length - 1);
      rects[current].dispatchEvent(new Event("mouseenter"));
    });
    svg.addEventListener("blur", hide);
  });

  // ---- havolani nusxalaş (Manbalar sahifasi)
  const showToast = (text) => {
    const box = $("[data-toasts]");
    if (!box) return;
    const toast = document.createElement("p");
    toast.className = "toast";
    toast.textContent = text;
    box.append(toast);
    setTimeout(() => { toast.classList.add("hide"); setTimeout(() => toast.remove(), 320); }, 2500);
  };
  document.addEventListener("click", async (event) => {
    const button = event.target.closest("[data-copy]");
    if (!button) return;
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
      showToast("✓ Havola nusxalandi");
    } catch (e) {
      const input = button.parentElement.querySelector("input");
      if (input) { input.select(); showToast("Havolani belgilab, Ctrl+C bosing"); }
    }
  });
  $$(".link-input").forEach((input) => input.addEventListener("focus", () => input.select()));

  // ---- “hozir saytda” har 30 soniyada yangilanadi (sahifa kōrinib turganda)
  const online = $("[data-online]");
  if (online) {
    const refresh = async () => {
      if (document.hidden) return;
      try {
        const response = await fetch(online.dataset.onlineUrl, { credentials: "same-origin", headers: { Accept: "text/html" } });
        if (response.ok && !response.redirected) online.innerHTML = await response.text();
      } catch (e) { /* tarmoq yōq — keyingi safar */ }
    };
    setInterval(refresh, 30000);
  }
})();
