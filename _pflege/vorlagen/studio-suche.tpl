/* PCScout-Suche. Der Seitenindex wird beim lokalen Aufbau aus der Sitemap erzeugt. */
(() => {
  'use strict';
  const pages = /*PCSCOUT_INDEX*/;
  const dialog = document.querySelector('#st-lookup');
  const button = document.querySelector('#open-search');
  if (!dialog?.showModal || !button) return;
  const root = document.querySelector('.st-head .st-logo').getAttribute('href');
  const input = dialog.querySelector('input');
  const list = dialog.querySelector('.st-results');
  const live = dialog.querySelector('[role="status"]');
  const start = ['/gaming-pcs/','/ratgeber/gaming-software/','/vergleiche/monitore/fortnite/',
    '/vergleiche/gaming-maeuse/kabellose-gaming-maeuse-bis-50-euro/'];
  const normal = s => s.toLowerCase().replace(/ß/g,'ss').replace(/([aou])e/g,'$1').normalize('NFD')
    .replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]/g,'');
  const index = pages.map(([url,title,cat]) => ({url,title,cat,
    words:normal(title+' '+cat+' '+url), short:normal(title)}));
  function render() {
    const words = input.value.trim().split(/\s+/).map(normal).filter(Boolean);
    const hits = words.length ? index.filter(p=>words.every(w=>p.words.includes(w)))
      .sort((a,b)=>Number(b.short.includes(words.join('')))-Number(a.short.includes(words.join(''))))
      : start.map(url => index.find(p=>p.url===url)).filter(Boolean);
    const fragment = document.createDocumentFragment();
    for(const result of hits){
      const link = document.createElement('a');
      link.href = root + result.url.slice(1);
      const label = document.createElement('small');
      label.textContent = result.cat;
      link.append(label, result.title);
      fragment.append(link);
    }
    if(!hits.length) {
      const empty = document.createElement('p');
      empty.textContent = 'Kein Treffer. Versuch es mit einem Spiel oder einer Grafikkarte.';
      fragment.append(empty);
    }
    list.replaceChildren(fragment);
    list.scrollTop = 0;
    live.textContent = words.length ? hits.length + ' Treffer' : 'Vorschläge';
  }
  function show() {
    if (document.querySelector('dialog[open]')) return;
    input.value = '';
    render();
    dialog.showModal();
    input.focus();
  }
  button.hidden = false;
  button.addEventListener('click',show);
  input.addEventListener('input',render);
  input.addEventListener('keydown',e=>{
    if(e.key==='Escape'){ e.preventDefault();dialog.close(); }
    else if(e.key==='Enter'&&!e.isComposing){ e.preventDefault();list.querySelector('a')?.click(); }
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.defaultPrevented&&
       !e.target.closest('input,textarea,select,[contenteditable]')&&!document.querySelector('dialog[open]')){
      e.preventDefault();show();
    }
  });
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return;
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  });
  window.addEventListener('pageshow',e=>{if(e.persisted && dialog.open)dialog.close()});
})();
