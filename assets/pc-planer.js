/* Die Kaufhilfen arbeiten im Browser. Geldbeträge werden in Cent addiert. */
(() => {
  'use strict';
  const calc = document.querySelector('[data-pc-calc]');
  if (!calc) return;
  const mode = calc.dataset.pcCalc;
  const fields = [...calc.querySelectorAll('input[type=text]')];
  const out = calc.querySelector('.pc-output');
  const meter = out.querySelector('.pc-meter');
  const number = (v, max=2) => v.toLocaleString('de-DE',{maximumFractionDigits:max});
  const money = c => (c/100).toLocaleString('de-DE', {minimumFractionDigits:c%100 ? 2 : 0,maximumFractionDigits:2})+' €';
  function result(headline, note, pct=null, warning=false) {
    if(mode==='gpu') out.querySelector('.pc-delta').textContent='';
    out.querySelector('strong').textContent = headline;
    out.querySelector('.pc-note').textContent = note;
    out.classList.toggle('pc-warn', warning);
    meter.hidden = pct===null;
    meter.style.setProperty('--share', Math.min(100, Math.max(0, pct || 0))+'%');
  }
  function recalculate() {
    const d = {};
    let error = '';
    for (const field of fields) {
      let raw = field.value.trim().replace(/[\s\u00a0]/g,'').replace(/€$/,'');
      if (/^\d{1,3}(\.\d{3})+(,\d{1,2})?$/.test(raw)) raw = raw.replace(/\./g,'');
      const value = Number(raw.replace(',','.'));
      const required = ['limit','tower','price0','price1','avg'].includes(field.name);
      const invalid = !/^\d+([.,]\d{1,2})?$/.test(raw) || value>999999 || (required && value===0);
      field.setAttribute('aria-invalid',String(invalid));
      if(invalid && !error) error = field.closest('label').firstElementChild.textContent+' – bitte eine Zahl '+(required?'über 0':'ab 0')+' bis 999.999 mit höchstens zwei Nachkommastellen eingeben.';
      d[field.name] = mode==='fps' ? value : Math.round(value*100);
    }
    if (error) return result('Eingaben prüfen',error,null,true);
    if (mode==='setup') {
      const extras = d.monitor + d.mouse + d.keys + d.extra;
      const available = d.limit - extras;
      const sum = extras + d.tower;
      const diff = d.limit-sum;
      const text = diff>0 ? money(diff)+' bleiben frei.' : diff===0 ? 'Dein Budget ist genau ausgeschöpft.' : 'Dir fehlen '+money(-diff)+'.';
      result(available>0 ? money(available)+' für den PC' : 'Kein Budget mehr für den PC',
        'Zubehör und Reserve zusammen '+money(extras)+'. Mit deinem PC sind es '+money(sum)+'. '+text, sum/d.limit*100, diff<0);
    } else if (mode==='fps') {
      const goal = +calc.querySelector('input:checked').value;
      if(d.low>d.avg) {
        calc.querySelector('[name=low]').setAttribute('aria-invalid','true');
        return result('Werte prüfen','Das 1%-Low sollte höchstens so hoch wie der Durchschnitt sein.',null,true);
      }
      const hit = d.low>=goal;
      const avgHit = d.avg>=goal;
      const line = hit ? 'Beide Messwerte erreichen das Ziel' : avgHit ? 'Nur der Durchschnitt reicht' : 'Schon der Durchschnitt liegt zu niedrig';
      const text = hit ? 'Einzelne Bilder können trotzdem länger dauern.' :
       (avgHit ? 'Dem 1%-Low fehlen '+number(goal-d.low)+' FPS.' : 'Im Schnitt fehlen '+number(goal-d.avg)+' FPS.');
      result(line,text+' Bei '+goal+' FPS bleiben '+number(1000/goal)+' ms pro Bild. Dein 1%-Low erreicht '+number(d.low/goal*100,1)+' % des Ziels.',d.low/goal*100,!hit);
    } else {
      const rx=d.price0+d.plus0, rtx=d.price1+d.plus1, delta=rtx-rx;
      const price = delta===0 ? 'Beide kosten gleich viel' : 'RTX-PC für '+money(Math.abs(delta))+(delta>0?' mehr':' weniger');
      result(price,'RX-PC '+money(rx)+' · RTX-PC '+money(rtx)+'. '+(delta===0?'Entscheide nach Ausstattung und Leistung.':'Der RTX-PC ist '+number(100*Math.abs(delta)/rx,1)+' % '+(delta>0?'teurer':'günstiger')+' als der RX-PC.'));
      // Die Zahlen stammen direkt aus der sichtbaren Tabelle desselben Artikels.
      const game = calc.querySelector('select');
      const row = document.querySelectorAll('.guide-table tbody tr')[game.selectedIndex];
      if (row) {
        const [nv,amd] = [...row.querySelectorAll('td')].map(td=>Number(td.textContent.trim().replace(',','.')));
        if (nv>0 && amd>0) out.querySelector('.pc-delta').textContent = game.selectedOptions[0].text+' · Im Test lieferte die RTX 5060 '+number(nv)+' statt '+number(amd)+' FPS. Das sind '+number((nv/amd-1)*100,1)+' % mehr.';
      }
    }
  }
  calc.addEventListener('input',recalculate);
  calc.querySelector('.pc-reset').addEventListener('click',()=>{
    if(mode==='gpu') calc.querySelector('select').selectedIndex=0;
    for(const input of calc.querySelectorAll('input')) {
      if(input.type==='radio') input.checked=input.defaultChecked;
      else input.value=input.defaultValue;
    }
    recalculate();
  });
  recalculate();
  calc.hidden=false;
  document.querySelectorAll('[data-calc-jump]').forEach(a=>a.hidden=false);
})();
