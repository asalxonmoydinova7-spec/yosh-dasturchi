/* Sinov rejimi çizigini yopiş: 7 kungaça kōrsatilmaydi (base.html’dagi boşlanḡiç skript tekşiradi). */
(() => {
  const bar = document.querySelector("[data-beta-bar]");
  const close = bar && bar.querySelector("[data-beta-close]");
  if (!close) return;
  close.addEventListener("click", () => {
    document.documentElement.classList.add("beta-closed");
    try { localStorage.setItem("yd-beta-closed", String(Date.now())); } catch (e) { /* maxfiy rejim */ }
  });
})();
