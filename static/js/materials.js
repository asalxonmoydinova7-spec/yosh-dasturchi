/* Qōşimça materiallar: video sayt içida oçiladi, seriya darslari almaştiriladi, sinf/til bōyiça saralaş.
   Video bosilmaguncha YouTube’ga sōrov ketmaydi (faqat muqova rasmi); pleyer — youtube-nocookie.com. */
(() => {
  "use strict";

  const ALLOWED = "https://www.youtube-nocookie.com/embed/";

  function play(player, embed, title) {
    if (!player || !embed || !embed.startsWith(ALLOWED)) return;
    const offline = player.querySelector("[data-mat-offline]");
    if (!navigator.onLine) {
      if (offline) offline.hidden = false;
      return;
    }
    const frame = document.createElement("iframe");
    frame.src = embed;
    frame.title = title || "YouTube";
    frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen";
    frame.allowFullscreen = true;
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    player.querySelector("iframe")?.remove();
    player.querySelector("[data-mat-play]")?.remove();
    if (offline) offline.hidden = true;
    player.append(frame);
  }

  document.addEventListener("click", (event) => {
    const facade = event.target.closest("[data-mat-play]");
    if (facade) {
      const player = facade.closest("[data-mat-player]");
      play(player, player.dataset.embed, player.dataset.title);
      return;
    }
    const episode = event.target.closest("[data-mat-episode]");
    if (episode) {
      const card = episode.closest("[data-mat-card]");
      const player = card && card.querySelector("[data-mat-player]");
      if (!player) return;
      card.querySelectorAll("[data-mat-episode]").forEach((item) => item.removeAttribute("aria-current"));
      episode.setAttribute("aria-current", "true");
      player.dataset.embed = episode.dataset.embed;
      player.dataset.title = episode.dataset.title;
      play(player, episode.dataset.embed, episode.dataset.title);
      player.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  });

  // ---------------------------------------------------------------- saralaş (faqat materiallar sahifasida)
  const filters = document.querySelector("[data-mat-filters]");
  if (!filters) return;
  filters.hidden = false;
  const state = { grade: "", lang: "" };

  function apply() {
    document.querySelectorAll("[data-mat-group]").forEach((group) => {
      let shown = 0;
      group.querySelectorAll("[data-mat-card]").forEach((card) => {
        const grades = (card.dataset.matGrades || "").split(" ").filter(Boolean);
        // Sinfi kōrsatilmagan material (masalan, ilmiy iş) barça sinflar uçun
        const gradeOk = !state.grade || !grades.length || grades.includes(state.grade);
        const langOk = !state.lang || card.dataset.matLang === state.lang;
        card.hidden = !(gradeOk && langOk);
        if (!card.hidden) shown += 1;
      });
      const empty = group.querySelector("[data-mat-empty]");
      if (empty) empty.hidden = shown > 0;
    });
  }

  filters.addEventListener("click", (event) => {
    const chip = event.target.closest("[data-mat-filter]");
    if (!chip) return;
    const kind = chip.dataset.matFilter;
    state[kind] = chip.dataset.value;
    filters.querySelectorAll(`[data-mat-filter="${kind}"]`).forEach((item) => {
      item.setAttribute("aria-pressed", String(item === chip));
    });
    apply();
  });
})();
