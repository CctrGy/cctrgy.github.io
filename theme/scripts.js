const menuButton = document.querySelector('.menu-button');
const navigation = document.querySelector('.main-nav');

menuButton?.addEventListener('click', () => {
  const isOpen = navigation.classList.toggle('open');
  menuButton.setAttribute('aria-expanded', String(isOpen));
  menuButton.querySelector('.sr-only').textContent = isOpen ? 'Cerrar menú' : 'Abrir menú';
});

navigation?.querySelectorAll('a').forEach((link) => {
  link.addEventListener('click', () => {
    navigation.classList.remove('open');
    menuButton?.setAttribute('aria-expanded', 'false');
  });
});

const year = document.querySelector('#year');
if (year) year.textContent = new Date().getFullYear();

const sponsorsLink = document.querySelector('[data-sponsors-link]');
sponsorsLink?.addEventListener('click', (event) => {
  if (sponsorsLink.getAttribute('aria-disabled') === 'true') event.preventDefault();
});

const favicon = document.createElement('link');
favicon.rel = 'icon';
favicon.type = 'image/png';
favicon.href = 'theme/images/favicon.png';
document.head.appendChild(favicon);

const originalText = new WeakMap();
let languageRequest = 0;
const pathParts = location.pathname.split('/').filter(Boolean);
const directoryRoute = location.pathname.endsWith('/');
const fileName = directoryRoute ? 'index.html' : (pathParts.at(-1) || 'index.html');
const parentName = directoryRoute ? pathParts.at(-1) : pathParts.at(-2);
const legacyTitleKeys = { lanctl: 'lanctl.html', gitdroid: 'gitdroid.html' };
const pageName = fileName === 'index.html' && legacyTitleKeys[parentName]
  ? legacyTitleKeys[parentName]
  : fileName;

function translatableTextNodes() {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      const parent = node.parentElement;
      if (!parent || parent.closest('[data-project-content], [data-language-note]') || ['SCRIPT', 'STYLE', 'CODE', 'PRE'].includes(parent.tagName)) return NodeFilter.FILTER_REJECT;
      return node.textContent.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
    }
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  return nodes;
}

async function setLanguage(language) {
  const request = ++languageRequest;
  try {
    const routes = JSON.parse(document.body.dataset.publicationRoutes || 'null');
    if (routes?.[language] && document.body.dataset.contentLocale !== language) {
      try { localStorage.setItem('portfolio-language', language); } catch {}
      location.assign(new URL(routes[language], document.baseURI).href);
      return;
    }
    const response = await fetch(`languajes/${language}.json`);
    if (!response.ok) throw new Error(`Language file not found: ${language}`);
    const dictionary = await response.json();
    if (request !== languageRequest) return;

    translatableTextNodes().forEach((node) => {
      if (!originalText.has(node)) originalText.set(node, node.textContent);
      const source = originalText.get(node);
      const cleanSource = source.trim();
      const translated = dictionary.strings[cleanSource];
      node.textContent = translated ? source.replace(cleanSource, translated) : source;
    });

    document.querySelectorAll('[data-publication-texts]').forEach((element) => {
      const translations = JSON.parse(element.dataset.publicationTexts);
      const effective = translations[language] ? language : 'es';
      element.textContent = translations[effective];
      element.lang = effective;
    });

    // Older project pages use a partial text dictionary. Make that limit visible
    // instead of suggesting that changing the menu fully translates the page.
    const legacyProject = pathParts.some(part => ['lanctl', 'gitdroid', 'PortWaver'].includes(part));
    const main = document.querySelector('main');
    if (legacyProject && main && !document.body.dataset.publication) {
      const incomplete = translatableTextNodes().some(node => {
        const source = (originalText.get(node) || node.textContent).trim();
        return main.contains(node) && source.length > 24 && source.split(/\s+/).length > 4 && !dictionary.strings[source];
      });
      let note = document.querySelector('[data-language-note]');
      if (!note) {
        note = document.createElement('aside');
        note.dataset.languageNote = '';
        note.className = 'project-language-note';
        main.before(note);
      }
      const messages = {
        es: 'Algunas secciones de este proyecto todavía no están traducidas.',
        en: 'This page is partially translated. Some sections remain in Spanish.',
        ca: 'Aquesta pàgina està traduïda parcialment. Alguns apartats continuen en castellà.',
        fr: 'Cette page est partiellement traduite. Certaines sections restent en espagnol.'
      };
      note.hidden = language === 'es' || !incomplete;
      note.textContent = messages[language];
      note.lang = language;
    }

    document.documentElement.lang = dictionary.meta.code;
    if (!document.body.dataset.publication) document.title = dictionary.titles[pageName] || document.title;
    document.querySelector('.language-select')?.setAttribute('aria-label', dictionary.strings.Idioma || 'Idioma');
    try { localStorage.setItem('portfolio-language', language); } catch {}
  } catch (error) {
    console.warn('No se pudo cargar el idioma. Abre la web mediante un servidor local.', error);
  }
}

if (navigation) {
  document.querySelectorAll('.bench-languages a[lang]').forEach(link => {
    link.addEventListener('click', () => {
      try { localStorage.setItem('portfolio-language', link.lang); } catch {}
    });
  });
  const languageControl = document.createElement('label');
  languageControl.className = 'language-control';
  languageControl.innerHTML = '<span class="sr-only">Idioma</span><select class="language-select" aria-label="Idioma"><option value="es">ES</option><option value="en">EN</option><option value="ca">CA</option><option value="fr">FR</option></select>';
  navigation.insertBefore(languageControl, navigation.querySelector('.nav-cta'));

  const languageSelect = languageControl.querySelector('select');
  let savedLanguage = 'es';
  try { savedLanguage = localStorage.getItem('portfolio-language') || 'es'; } catch {}
  if (document.body.dataset.contentLocale && pathParts.some(part => ['en', 'ca', 'fr'].includes(part))) {
    savedLanguage = document.body.dataset.contentLocale;
  }
  if (!['es', 'en', 'ca', 'fr'].includes(savedLanguage)) savedLanguage = 'es';
  languageSelect.value = savedLanguage;
  languageSelect.addEventListener('change', (event) => setLanguage(event.target.value));
  setLanguage(savedLanguage);
}
