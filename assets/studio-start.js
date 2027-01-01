(()=>{
 const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],items=JSON.parse(q("#pc-data").textContent);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)'),motion=(e,frames,ms,delay=0)=>{if(!reduced.matches&&e.animate)e.animate(frames,{duration:ms,delay,fill:'backwards',easing:'cubic-bezier(.16,.76,.19,1)'})};
 q('.hero').addEventListener('pointermove',ev=>{
   if(ev.pointerType!=='mouse'||reduced.matches)return;
   const box=q('.visual').getBoundingClientRect(),l=q('.light');
   l.style.setProperty('--x',(ev.clientX-box.left)/box.width*100+'%');l.style.setProperty('--y',(ev.clientY-box.top)/box.height*100+'%')
 },{passive:true});
 const tiers=all('.tier'),cards=all('.card'),line=q('.under'),tierRow=q('.tiers');
 const budget=q('#budget');
 function budgetList(open){
  tierRow.classList.toggle('open',open);budget.setAttribute('aria-expanded',String(open))
 }
 budget.onclick=()=>budgetList(!tierRow.classList.contains('open'));
 document.addEventListener('click',e=>{if(!e.target.closest('#budget,.tiers'))budgetList(false)});
 document.addEventListener('focusin',e=>{if(!e.target.closest('#budget,.tiers'))budgetList(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&tierRow.classList.contains('open')){budgetList(false);budget.focus()}});
 function track(){
  const target=q('.tier[aria-current]');
  line.style.width=target.offsetWidth+'px';line.style.transform='translateX('+target.offsetLeft+'px)'
 }
 q('#compare').hidden=activeCards().length<2;document.fonts.ready.then(track);window.addEventListener('resize',()=>{track();if(innerWidth>760){budgetList(false)}});track();
 function activeCards(){return all('.cards > .card:not([hidden])')}
 tiers.forEach((b,k)=>b.addEventListener('click',ev=>{
   if(ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;
   ev.preventDefault();if(tierRow.classList.contains('open')){budgetList(false);budget.focus({preventScroll:true})}
   budget.querySelector('span').textContent=b.textContent;
   if(b.hasAttribute('aria-current'))return;
   tiers.forEach(a=>a.removeAttribute('aria-current'));b.setAttribute('aria-current','true');track();
   tierRow.scrollTo({left:b.offsetLeft-(tierRow.clientWidth-b.offsetWidth)/2,behavior:reduced.matches?'auto':'smooth'});
   cards.forEach(c=>c.hidden=k?c.dataset.range!==b.dataset.range:c.dataset.week!=='1');
   const visible=cards.filter(c=>!c.hidden);
   if(k)visible.sort((a,b)=>items[a.dataset.id].euro-items[b.dataset.id].euro);
   const grid=q('.cards');
   grid.prepend(...visible);
   grid.classList.toggle('two',visible.length===2);
   q('#compare').hidden=visible.length<2;
   q('#count').textContent=visible.length+' PCs · '+b.textContent;
   visible.forEach((c,i)=>motion(c,[{opacity:.42,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],370,i*42))
 }));
 const sheet=q('#sheet');
 const esc=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function openModal(d){d.showModal()}
 q('#compare').onclick=()=>{
  const models=activeCards().map(c=>({...items[+c.dataset.id],url:c.querySelector('.more').getAttribute('href'),thumb:c.querySelector('.still').innerHTML})),fields=['Grafikkarte','Prozessor','RAM','SSD','System'];
  const row=(name,fn,tag='td')=>'<tr><th scope="row">'+name+'</th>'+models.map(m=>'<'+tag+(tag==='th'?' scope="col"':'')+'>'+fn(m)+'</'+tag+'>').join('')+'</tr>';
  q('.breakdown').innerHTML='<table style="--num:'+models.length+'"><thead>'+row('Modell',m=>'<div class="still mini" aria-hidden="true">'+m.thumb+'</div>'+esc(m.name).replace('CyberPowerPC','Cyber<wbr>PowerPC').replace('SYSTEMTREFF','SYSTEM<wbr>TREFF'),'th')+'</thead><tbody>'+fields.map((f,i)=>row(f,m=>i===0?esc(m.specs[i]).replace(' · ','<span class="vram">').replace(/(\d+ GB)$/, '$1</span>'):esc(m.specs[i]))).join('')+row('Preis',m=>'<strong><span>ab ca. </span>'+m.price+'</strong>')+'</tbody><tfoot>'+row('Zum PC',m=>'<a href="'+m.url+'" aria-label="Details zu '+esc(m.name)+'">Details <svg class="ic" aria-hidden="true"><use href="#i-arrow"/></svg></a>')+'</tfoot></table>';openModal(sheet)
 };
 [sheet].forEach(d=>d.addEventListener('click',e=>{if(e.target!==d)return;const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()}));
 if(q('#mode'))q('#mode').onclick=e=>{
   const stacked=q('.mice').classList.toggle('stack');
   q('.legend').setAttribute('aria-hidden',String(!stacked));q('#mode').setAttribute('aria-pressed',String(stacked));q('#mode span').textContent=stacked?'Nebeneinander':'Übereinander';
   q('.mouse-text').textContent=stacked?'G305 und Haste 2 Mini sind beide 116,6 mm lang.':'Die Basilisk ist 13,5 mm länger als die beiden anderen.'
 };
 if('IntersectionObserver' in window&&!reduced.matches){
 const io=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){
   io.unobserve(entry.target);
   if(entry.boundingClientRect.top<innerHeight*.45)continue;
   if(entry.target.classList.contains('mice')){
     all('.mouse').forEach((m,i)=>motion(m,[{translate:'0 19px',opacity:.36},{translate:'0 0',opacity:1}],640,i*75))
   }else motion(entry.target,[{translate:'0 12px',opacity:.58},{translate:'0 0',opacity:1}],510)
 }},{threshold:.17});
 all('.mice,.screen,.lead,.article').forEach(a=>io.observe(a))
 }
})();
