/* Admin paneli: xavfli amallar (ōçiriş, bloklaş) oldidan tasdiqlaş. */
document.addEventListener("submit", (event) => {
  const form = event.target.closest("form[data-confirm]");
  if (form && !window.confirm(form.dataset.confirm)) event.preventDefault();
});
