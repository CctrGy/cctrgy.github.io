// Shared navigation for generated publication pages. Project content is authored
// per locale; it is not translated by replacing arbitrary document text nodes.
const menu = document.querySelector('.menu-button');
const nav = document.querySelector('.main-nav');
function closeMenu() {
  nav?.classList.remove('open');
  menu?.setAttribute('aria-expanded', 'false');
  const label = menu?.querySelector('.sr-only');
  if (label) label.textContent = 'Abrir menú';
}
menu?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
  menu.querySelector('.sr-only').textContent = open ? 'Cerrar menú' : 'Abrir menú';
});
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
document.querySelector('.publication-language')?.addEventListener('change', event => {
  // Values are generated local page routes, with explicit fallback destinations.
  location.assign(new URL(event.target.value, document.baseURI).href);
});
