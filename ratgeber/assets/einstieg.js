/* Eine Lesespur für kurze und lange Kapitel. Alle Sprungziele bleiben echte HTML-Links. */
(() => {
  'use strict';
  const article = document.querySelector('.pc-pilot, .pc-reading');
  const index = article?.querySelector('.article-index');
  if (!index) return;
  const toggle = index.querySelector('.article-index-toggle');
  const label = index.querySelector('.article-index-name');
  const count = index.querySelector('.article-index-count');
  const panel = index.querySelector('nav');
  const links = Array.from(panel.querySelectorAll('a[href^="#"]'));
  const sections = links.map(a => document.getElementById(a.hash.slice(1)));
  const track = panel.querySelector('.article-index-track');
  if (!track || !sections.length || sections.some(h => !h)) return;

  const doc = document.documentElement;
  const mast = document.querySelector('.mast');
  const prose = article.querySelector('.gear-prose');
  const actions = mast.querySelector('.mast-actions');
  const menuToggle = mast.querySelector('.menu-toggle');
  const compact = window.matchMedia('(max-width: 999px)');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const home = index.parentNode;
  const position = panel.querySelector('.article-index-caption span');
  const dot = track.querySelector('.article-index-dot');
  const fill = track.querySelector('.article-index-fill');
  const last = links.length - 1;
  const clamp = (n,low,high) => Math.max(low,Math.min(n,high));
  let openedAt = null, active = -1, start = 0, end = 1;
  let points = [], stops = [], centers = [], panelHeight = 0, overflow = 0;
  let frame = 0, dirty = true, manual = false, drawn = NaN, softenUntil = 0, lastFrame = 0;
  for (const a of links) {
    // Gleicher Platz für die hervorgehobene Schrift, auch bei zweizeiligen Einträgen.
    a.dataset.title = a.textContent;
    const title = document.createElement('span');
    title.textContent = a.textContent;
    a.replaceChildren(title);
  }
  sections.forEach(h => h.tabIndex = -1);
  index.dataset.ready = '';

  function measureRail() {
    centers = [];
    if (compact.matches && openedAt === null) return;
    const top = panel.getBoundingClientRect().top + panel.clientTop - panel.scrollTop;
    centers = links.map(link => {
      const r = link.getBoundingClientRect();
      return r.top + r.height / 2 - top;
    });
    panelHeight = panel.clientHeight;
    overflow = Math.max(0,panel.scrollHeight - panelHeight);
    track.style.top = centers[0] + 'px';
    track.style.height = (centers[last] - centers[0]) + 'px';
  }

  function measure() {
    const y = window.scrollY;
    const height = doc.clientHeight;
    const maxY = Math.max(0,doc.scrollHeight - height);
    const padding = parseFloat(getComputedStyle(doc).scrollPaddingTop) || 0;
    const inset = Math.max(padding,mast.offsetHeight + 20);
    const tops = sections.map(h => h.getBoundingClientRect().top + y);
    const bottom = prose.getBoundingClientRect().bottom + y;
    stops = tops.map(top => top - inset);
    // Auch vor dem Seitenende erhält jedes kurze Kapitel eine eigene Scrollposition.
    const gap = Math.min(280,height * .18,maxY / (last + 1));
    stops[last] = Math.min(stops[last],maxY);
    for (let i=last-1; i>=0; i--) {
      stops[i] = Math.min(stops[i],stops[i+1] - gap);
    }
    start = Math.max(0,stops[0]);
    end = Math.max(start + 1,stops[last],Math.min(maxY,bottom - height));
    measureRail();
    points = stops.map((stop,i) => {
      const room = Math.max(0,tops[i] - padding - stop);
      sections[i].style.setProperty('--chapter-room',room + 'px');
      // Der aktive Titel wechselt, sobald die nächste Überschrift in den Lesebereich kommt.
      return i ? stop - Math.min(height * .14,(stop - stops[i-1]) * .36) : 0;
    });
    dirty = false;
  }

  function markChapter(y) {
    let selected = 0;
    while (selected < last && y + 1 >= points[selected+1]) selected++;
    if (selected === active) return;
    links[active]?.removeAttribute('aria-current');
    active = selected;
    links[active].setAttribute('aria-current','location');
    label.textContent = links[active].textContent;
    count.textContent = position.textContent = (active+1) + ' von ' + links.length;
  }

  // Zwischen zwei Überschriften legt der Punkt denselben Anteil der Strecke
  // zwischen den beiden Linkmitten zurück. Die Texthervorhebung ist unabhängig.
  function coordinate(y) {
    if (y <= stops[0] || !last) return centers[0];
    if (y >= stops[last]) return centers[last];
    let i = 0;
    while (i < last-1 && y >= stops[i+1]) i++;
    const fraction = (y-stops[i]) / Math.max(1,stops[i+1]-stops[i]);
    return centers[i] + fraction * (centers[i+1]-centers[i]);
  }

  function paint(value, align) {
    const distance = value-centers[0];
    const length = centers[last]-centers[0];
    const previous = drawn;
    drawn = value;
    dot.style.transform = 'translate3d(0,' + distance.toFixed(3) + 'px,0)';
    fill.style.transform = 'scaleY(' + (length ? distance/length : 0) + ')';
    if (!overflow || compact.matches || manual || (!align && previous === value)) return;
    followMarker(value,false);
  }

  function followMarker(value,smooth) {
    // In niedrigen Fenstern folgt die Liste schon vor dem Rand dem Punkt.
    const pad = Math.min(64,panelHeight * .31);
    const top = panel.scrollTop;
    const follow = clamp(top,value - panelHeight + pad,value - pad);
    if (Math.abs(follow-top) >= .5) panel.scrollTo({
      top:clamp(follow,0,overflow),behavior:smooth && !reduced.matches ? 'smooth' : 'instant'
    });
  }

  function update(time = performance.now()) {
    frame = 0;
    if (!article.isConnected) return;
    const y = window.scrollY;
    if (openedAt !== null && Math.abs(y-openedAt) > 16) close();
    const align = dirty;
    if (dirty) measure();
    markChapter(y);
    if (compact.matches) {
      mast.style.setProperty('--chapter-progress',clamp((y-start)/(end-start),0,1).toFixed(5));
    }
    if (!centers.length) return;
    let value = coordinate(y);
    // Nur deutliche Schritte des Mausrads und der Tastatur kurz abfedern.
    // Gleichmäßiges Scrollen und reduzierte Bewegung folgen der Position direkt.
    if (!align && !compact.matches && !reduced.matches && time < softenUntil && Number.isFinite(drawn)) {
      const dt = clamp(time-lastFrame,8,24);
      const delta = value - drawn;
      if (Math.abs(delta) > .14) {
        value -= delta * Math.exp(-dt/25);
        queue();
      }
    }
    lastFrame = time;
    if (align || drawn !== value) paint(value,align);
  }
  function queue() { if (!frame) frame = requestAnimationFrame(update); }
  function layout() { dirty = true; queue(); }
  function soften() { softenUntil = performance.now()+150; }
  function close() {
    openedAt = null;
    toggle.setAttribute('aria-expanded','false');
    if (compact.matches) centers = [];
  }
  function placeIndex() {
    manual = false;
    close();
    if (compact.matches && index.parentNode !== actions) {
      actions.prepend(index);
      mast.classList.add('has-chapters');
    } else if (!compact.matches && index.parentNode !== home) {
      home.insertBefore(index,prose);
      mast.classList.remove('has-chapters');
      mast.style.removeProperty('--chapter-progress');
    }
    drawn = NaN;
    dirty = true;
  }
  placeIndex();
  toggle.addEventListener('click', () => {
    if (openedAt !== null) return close();
    if (menuToggle?.getAttribute('aria-expanded') === 'true') menuToggle.click();
    toggle.setAttribute('aria-expanded','true');
    openedAt = window.scrollY;
    measure();
    markChapter(openedAt);
    const value = coordinate(openedAt);
    panel.scrollTop = Math.max(0,value - panelHeight/2);
    paint(value,true);
  });
  links.forEach((a,i) => a.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
    manual = false;
    close();
    measure();
    if (event.isTrusted) soften();
    sections[i].focus({preventScroll:true});
  }));
  document.addEventListener('click', e => { if (!index.contains(e.target)) close(); });
  document.addEventListener('focusin', e => { if (!index.contains(e.target)) close(); });
  index.addEventListener('keydown', e => {
    if (e.key === 'Escape' && openedAt !== null) {
      close();
      toggle.focus({preventScroll:true});
    }
  });
  // Wer die Kapitel selbst durchsieht, muss auch das Ende der Liste erreichen.
  // Am Listenrand kann das Rad anschließend direkt den Artikel weiterscrollen.
  panel.addEventListener('wheel', ev => {
    if (!compact.matches && overflow && !ev.ctrlKey && ev.deltaY) manual = true;
  }, {passive:true});
  panel.addEventListener('pointerleave', () => {
    if (!manual) return;
    manual = false;
    if (overflow && !compact.matches && Number.isFinite(drawn)) followMarker(drawn,true);
  });
  window.addEventListener('wheel', ev => {
    if (!compact.matches && !ev.ctrlKey && (ev.deltaMode || Math.abs(ev.deltaY) >= 48)) soften();
  }, {passive:true});
  window.addEventListener('keydown', ev => {
    if (['ArrowDown','ArrowUp','PageDown','PageUp','Home','End',' '].includes(ev.key)) soften();
  });
  window.addEventListener('resize', () => {
    if (compact.matches !== (index.parentNode === actions)) placeIndex();
    layout();
  });
  window.addEventListener('scroll',queue,{passive:true});
  window.addEventListener('pageshow',layout);
  window.addEventListener('hashchange',() => { close(); queue(); });
  window.addEventListener('load',layout);
  article.addEventListener('toggle',layout,true);
  article.addEventListener('load',layout,true);
  if ('ResizeObserver' in window) {
    const changes = new ResizeObserver(layout);
    [article,prose,panel,mast,document.body,...links].forEach(el => changes.observe(el));
    if (typeof signal !== 'undefined') signal.addEventListener('abort', () => changes.disconnect(),{once:true});
  }
  document.fonts?.ready.then(layout);
  update();
})();
