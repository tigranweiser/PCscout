/* PCScout – optionale Interaktion. Die Inhalte und Links sind bereits als HTML vorhanden. */
(() => {
  'use strict';
  const offline = document.body.hasAttribute('data-offline');
  const main = document.querySelector('main');
  const menu = document.getElementById('main-nav');
  const toggle = document.querySelector('.menu-toggle');
  const metaBlock = document.getElementById('seiten-info');
  const metadata = metaBlock ? JSON.parse(metaBlock.textContent) : {};
  const pages = new Map([...main.querySelectorAll('.offline-view')].map(page => [page.id, page]));
  const navItems = menu ? [...menu.querySelectorAll('a')] : [];
  const mediaSmall = window.matchMedia('(max-width: 680px)');
  let activeRoute;
  let articleHeadings = [];
  let chapterLinks = [];
  let scrollPending = false;

  let menuOpenedAt = null;
  function setMenu(open) {
    if (!menu || !toggle) return;
    menuOpenedAt = open ? window.scrollY : null;
    menu.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
  }
  if (toggle) {
    toggle.hidden = false;
    toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
  }

  // Tastaturnavigation folgt der visuellen Reihenfolge im schmalen Kopf.
  if (menu && toggle) {
    const actions = toggle.closest('.mast-actions');
    function placeMenu() {
      if (!actions) return;
      const small = mediaSmall.matches;
      if (small === (actions.nextElementSibling === menu)) return;
      setMenu(false);
      if (small) actions.after(menu);
      else actions.before(menu);
    }
    function dismissMenu(event) {
      if (menuOpenedAt !== null && !menu.contains(event.target) && !toggle.contains(event.target)) setMenu(false);
    }
    placeMenu();
    window.addEventListener('resize',placeMenu);
    document.addEventListener('focusin',dismissMenu);
    document.addEventListener('click',dismissMenu);
    window.addEventListener('scroll', () => {
      if (menuOpenedAt !== null && Math.abs(window.scrollY - menuOpenedAt) > 16) setMenu(false);
    }, {passive:true});
  }
  function targetNode() {
    try {
      return document.getElementById(decodeURIComponent(location.hash.slice(1)));
    } catch (_) {
      return null;
    }
  }

  function setMetadata(route) {
    const info = metadata[route];
    if (!info) return;
    document.title = info.title;
    for (const [key,value] of Object.entries(info.meta)) {
      const tag = document.head.querySelector('meta[name="' + key + '"]') || document.head.querySelector('meta[property="' + key + '"]');
      if (tag) tag.content = value;
    }
    const canonical = document.querySelector('link[rel="canonical"]');
    if (canonical) canonical.href = info.canonical;
    const schema = document.getElementById('seiten-schema');
    if (schema) schema.textContent = JSON.stringify(info.schema);
  }

  function showChapter() {
    if (!articleHeadings.length) return;
    const mast = document.querySelector('.mast');
    const scroller = document.scrollingElement || document.documentElement;
    const remaining = scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop;
    const mastHeight = mast ? mast.getBoundingClientRect().height : 0;
    // In hohen Fenstern kann mehr als eine Überschrift im unteren Seitenbereich stehen.
    const start = Math.max(mastHeight + 65, scroller.clientHeight * 0.36);
    let index = 0;
    for (let i = 0; i < articleHeadings.length; i++) {
      if (articleHeadings[i].getBoundingClientRect().top <= start) index = i;
    }
    // Ein kurzes Schlusskapitel erreicht die Oberkante auch am Seitenende oft nicht.
    // Bis kurz vor dem Ende gilt die normale Schwelle, damit der vorletzte Abschnitt aktiv bleibt.
    const last = articleHeadings.length - 1;
    if (scroller.scrollTop > 0 && remaining <= Math.min(80, scroller.clientHeight * 0.08) && articleHeadings[last].getBoundingClientRect().top < scroller.clientHeight) {
      index = last;
    }
    chapterLinks.forEach((link,i) => {
      if (i === index) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  }
  function onScroll() {
    if (!articleHeadings.length || scrollPending) return;
    scrollPending = true;
    requestAnimationFrame(() => { scrollPending = false; showChapter(); });
  }
  function refreshRoute(initial) {
    const target = targetNode();
    const root = offline ? ((target && target.closest('.offline-view')) || pages.get(document.body.dataset.route)) : main;
    if (!root) return;
    const route = offline ? root.id : document.body.dataset.route;
    const changed = route !== activeRoute;
    if (changed) {
      activeRoute = route;
      if (offline) {
        for (const page of pages.values()) page.hidden = page !== root;
        setMetadata(route);
      }
      const navRoute = route.startsWith('/vergleiche/gaming-pcs/') ? '/gaming-pcs/' : route;
      navItems.forEach(item => {
        const base = item.dataset.route;
        const matches = base === navRoute || (base !== '/' && navRoute.startsWith(base));
        item.classList.toggle('section-on', !!matches);
        item.removeAttribute('aria-current');
        if (matches) item.setAttribute('aria-current', base === route ? 'page' : 'location');
      });
      chapterLinks = [...root.querySelectorAll('.toc-fold nav a')];
      articleHeadings = chapterLinks.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1)))).filter(Boolean);
    }
    setMenu(false);
    showChapter();
    if (offline && !initial && changed && (!target || target === root)) {
      const focus = root.querySelector('h1');
      if (focus) {
        focus.tabIndex = -1;
        focus.focus({preventScroll:true});
      }
    }
  }
  const tocBoxes = [...document.querySelectorAll('.toc-fold')];
  function setTocDefault() {
    tocBoxes.forEach(box => { box.open = !mediaSmall.matches; });
    setMenu(false);
  }
  setTocDefault();
  if (mediaSmall.addEventListener) mediaSmall.addEventListener('change', setTocDefault);
  window.addEventListener('scroll', onScroll, {passive: true});
  window.addEventListener('resize', onScroll);
  window.addEventListener('pageshow', onScroll);
  window.addEventListener('load', onScroll);
  if (offline) window.addEventListener('hashchange', () => refreshRoute(false));
  if (menu) menu.addEventListener('click', event => { if (event.target.closest('a')) setMenu(false); });
  const skip = document.querySelector('a.skip');
  if (skip && offline) skip.addEventListener('click', event => {
    event.preventDefault();
    const region = pages.get(activeRoute) || main;
    region.tabIndex = -1;
    region.focus();
  });

  // Auf kleinen Bildschirmen reicht ein Schalter für die vorhandenen Filterlinks.
  const categoryButton = main.querySelector('.catalog-toggle');
  if (categoryButton) {
    const filter = categoryButton.closest('.catalog-filter');
    const expanded = () => categoryButton.getAttribute('aria-expanded') === 'true';
    categoryButton.addEventListener('click', () => {
      categoryButton.setAttribute('aria-expanded', String(!expanded()));
    });
    filter.addEventListener('keydown', event => {
      if (event.key === 'Escape' && expanded()) {
        categoryButton.setAttribute('aria-expanded', 'false');
        categoryButton.focus();
      }
    });
  }

  // Nur im aktuellen Verlaufseintrag merken, damit „Zurück“ die Liste wiederherstellt.
  function rememberList(key, value) {
    try {
      history.replaceState({...history.state, [key]: value}, '');
    } catch (_) { /* Die Auswahl bleibt auch ohne Zugriff auf den Verlauf bedienbar. */ }
  }

  for (const select of main.querySelectorAll('[data-sort]')) {
    const listing = select.closest('.listing');
    const grid = listing && listing.querySelector('[data-cards]');
    if (!grid) continue;
    select.closest('label').hidden = false;
    function sortCards() {
      const direction = select.value === 'price-down' ? -1 : 1;
      const cards = [...grid.children].sort((a,b) => direction * (Number(a.dataset.price) - Number(b.dataset.price)));
      grid.append(...cards);
    }
    select.addEventListener('change', () => {
      sortCards();
      rememberList('pcSort', select.value);
    });
    if (history.state?.pcSort && [...select.options].some(o => o.value === history.state.pcSort)) {
      select.value = history.state.pcSort;
      sortCards();
    }
    window.addEventListener('pageshow', () => requestAnimationFrame(sortCards));
  }

  const guideControl = main.querySelector('.guide-controls');
  if (guideControl) {
    const grid = guideControl.nextElementSibling;
    const buttons = [...guideControl.querySelectorAll('button[data-topic]')];
    const count = guideControl.querySelector('.guide-count');
    function filterBy(button) {
      const topic = button.dataset.topic;
      const all = topic === 'alle';
      grid.classList.toggle('is-filtered', !all);
      for (const card of grid.children) card.hidden = !all && card.dataset.topic !== topic;
      buttons.forEach(other => {
        other.classList.toggle('selected',other === button);
        other.setAttribute('aria-pressed',String(other === button));
      });
      count.textContent = [...grid.children].filter(card => !card.hidden).length + ' Artikel';
    }
    for (const button of buttons) button.addEventListener('click', () => {
      filterBy(button);
      rememberList('pcTopic', button.dataset.topic);
    });
    const saved = buttons.find(button => button.dataset.topic === history.state?.pcTopic);
    if (saved) filterBy(saved);
  }

  // Nach „Zurück“ setzt der Browser Formularwerte auch ohne input/change wieder ein.
  // Erst im nächsten Frame stehen die wiederhergestellten Werte sicher bereit.
  const tools = main.querySelectorAll('#ssd-rechner, .gpu-check, [data-pc-calc], [data-hardware-tool], [data-mouse-finder]');
  if (tools.length) window.addEventListener('pageshow', () => requestAnimationFrame(() => {
    for (const tool of tools) {
      const control = tool.querySelector('input:not([type=radio]), select');
      if (!control || !control.isConnected) continue;
      const name = tool.hasAttribute('data-mouse-finder') ? 'change' : 'input';
      control.dispatchEvent(new Event(name, {bubbles:true}));
    }
  }));

  document.addEventListener('keydown',event => {
    if (event.key === 'Escape' && toggle && toggle.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      toggle.focus();
    }
  });
  document.documentElement.classList.add('js');
  refreshRoute(true);
})();
