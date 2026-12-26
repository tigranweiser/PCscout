/* PCScout: Die vorhandene HTML-Tabelle ist Datenquelle und Rückfallansicht. */
function pcScoutBalken(root) {
  'use strict';
  const euro = new Intl.NumberFormat('de-DE',{maximumFractionDigits:2});
  const read = node => node.textContent.trim();
  function element(tag, cls, label) {
    const node = document.createElement(tag);
    if (cls) node.className = 'pcbar-' + cls;
    if (label != null) node.textContent = label;
    return node;
  }
  function num(text) {
    const m=text.match(/\d[\d.\s]*(?:,\d+)?/);
    return m ? Number(m[0].replace(/[.\s]/g,'').replace(',','.')) : NaN;
  }
  function capacity(text) {
    if (!/\b[GT]B\b/i.test(text)) return NaN;
    return num(text) * (/\bTB\b/i.test(text) ? 1000 : 1);
  }
  for (const section of root.querySelectorAll('.budget-compare')) {
    const box=section.querySelector('.budget-table-scroll');
    const table=box?.querySelector('table.budget-table');
    if (!table?.tBodies[0] || !table.tBodies[0].rows.length) continue;
    const entries=[];
    for(const row of table.tBodies[0].rows) {
      const c=row.cells;
      if(c.length!==8 || !c[0].querySelector('a[href]') || !c[7].querySelector('a[href]')) break;
      const link=c[0].querySelector('a').cloneNode(true),offer=c[7].querySelector('a').cloneNode(true);
      const note=c[0].querySelector('small');
      const [gpu,vram='']=read(c[1]).split(/\s*·\s*/);
      const ram=read(c[3]),ssd=read(c[4]),price=read(c[6]);
      const rowData={
        link,offer,note:note?read(note):'',
        label:[price,vram,ram.replace(/\s+DDR.*$/i,''),ssd.replace(/\s+SSD$/i,'')],
        value:[num(price),capacity(vram),capacity(ram),capacity(ssd)],
        sub:['',gpu,ram.match(/DDR[^ ]*/i)?.[0]||'', 'SSD'],
        specs:[read(c[1]),read(c[2]),ram,ssd,read(c[5]),price]
      };
      entries.push(rowData);
    }
    if(entries.length!==table.tBodies[0].rows.length) continue;
    const metrics=['Preis','Grafikspeicher','RAM','SSD'];
    const valid=i=>entries.every(e=>Number.isFinite(e.value[i])&&e.value[i]>0);
    if(!valid(0))continue;
    const low=Math.min(...entries.map(e=>e.value[0]));
    const sense=[
      'Der Aufpreis bezieht sich auf den günstigsten PC.',
      'Die Balken zeigen die Größe des Grafikspeichers. Die Leistung hängt auch vom Grafikchip ab.',
      'Die Balken zeigen den eingebauten Arbeitsspeicher.',
      'Die Balken zeigen die SSD-Kapazität. 1 TB entspricht 1.000 GB.'
    ];
    const frame=element('div','frame'), controls=element('div','tabs'),list=element('div','list');
    frame.setAttribute('role','group');
    frame.setAttribute('aria-label','Gaming-PCs vergleichen');
    controls.setAttribute('role','group');
    controls.setAttribute('aria-label','Vergleichsmerkmal');
    const status=element('span','sr');
    status.setAttribute('role','status');
    list.setAttribute('role','list');
    for (const e of entries) {
      const row=element('div','row'),model=element('div','model'),measure=element('div','measure');
      row.setAttribute('role','listitem');
      e.link.className='pcbar-name';
      const parts=read(e.link).split(' · ');
      if(parts.length===2) {
        const suffix=element('span','variant',parts[1]);
        e.link.replaceChildren(document.createTextNode(parts[0]+' '),suffix);
      }
      e.offer.className='pcbar-offer';
      e.offer.setAttribute('aria-label',(e.offer.getAttribute('aria-label')||read(e.offer)+' – '+read(e.link))+' (Werbelink)');
      const star=element('sup','','*');star.setAttribute('aria-hidden','true');e.offer.append(star);
      model.append(e.link);
      if(e.note) model.append(element('span','pick',e.note));
      const line=element('div','value'),track=element('div','track');
      e.number=element('strong','num');e.context=element('span','sub');e.bar=element('div','fill');
      line.append(e.number,e.context);
      track.setAttribute('aria-hidden','true');track.append(e.bar);
      measure.append(line,track);
      if(e.note)row.classList.add('pcbar-recommended');
      e.data=element('dl','facts');
      ['Grafikkarte','Prozessor','RAM','SSD','System','Richtwert'].forEach((label,i)=>{
        const item=element('div');item.append(element('dt','',label),element('dd','',e.specs[i]));e.data.append(item);
      });
      e.data.hidden=true;
      row.append(model,measure,e.offer,e.data);
      list.append(row);
    }
    const foot=element('div','foot'),hint=element('span','note'),more=element('button','more','Alle Daten zeigen');
    more.type='button';more.setAttribute('aria-expanded','false');
    more.addEventListener('click',()=>{
      const open=more.getAttribute('aria-expanded')!=='true';
      more.setAttribute('aria-expanded',String(open));
      more.textContent=open?'Weniger anzeigen':'Alle Daten zeigen';
      for(const e of entries)e.data.hidden=!open;
    });
    function update(i,announce=true){
      const high=Math.max(...entries.map(e=>e.value[i]));
      const shared=entries.every(e=>e.value[i]===high);
      const summary=[];
      for(const btn of controls.children)btn.setAttribute('aria-pressed',String(Number(btn.dataset.metric)===i));
      for(const e of entries){
        const value=e.value[i],gap=Math.round((value-low)*100)/100;
        e.number.textContent=e.label[i];
        if(!i && e.label[0].startsWith('ab ca.')){
          e.number.replaceChildren(element('small','','ab ca. '),document.createTextNode(e.label[0].slice(6).trim()));
        }
        const info=i?e.sub[i]:shared?'':gap?'+'+euro.format(gap)+' €':'Günstigster PC';
        e.context.textContent=info;
        e.bar.style.width=(100*value/high)+'%';
        for(const [index,field] of Array.from(e.data.children).entries()) field.hidden=index===[5,0,2,3][i];
        summary.push(read(e.link)+' '+e.label[i]);
      }
      hint.textContent=shared?['Alle PCs haben denselben Richtpreis.','Alle Grafikkarten haben gleich viel Grafikspeicher.','Alle PCs haben gleich viel Arbeitsspeicher.','Alle PCs bieten gleich viel SSD-Speicher.'][i]:sense[i];
      if(announce)status.textContent=metrics[i]+'. '+summary.join(', ');
    }
    metrics.forEach((name,i)=>{
      if(!valid(i))return;
      const b=element('button','tab',name);
      b.type='button';b.dataset.metric=i;
      b.addEventListener('click',()=>update(i));
      controls.append(b);
    });
    controls.addEventListener('keydown',ev=>{
      if(!['ArrowLeft','ArrowRight','Home','End'].includes(ev.key))return;
      ev.preventDefault();
      const btns=Array.from(controls.children),pos=btns.indexOf(ev.target);
      const next=ev.key==='Home'?0:ev.key==='End'?btns.length-1:(pos+(ev.key==='ArrowRight'?1:-1)+btns.length)%btns.length;
      btns[next].focus();btns[next].click();
    });
    foot.append(hint,more);
    frame.append(controls,list,foot,status);
    update(0,false);
    box.replaceWith(frame);
    section.querySelector('.budget-swipe')?.remove();
    const legal=section.querySelector('p.affiliate');
    if(legal)legal.prepend('* Werbelinks zu Amazon. ');
    else frame.after(element('p','note','* Werbelinks zu Amazon.'));
  }
}
pcScoutBalken(document);
