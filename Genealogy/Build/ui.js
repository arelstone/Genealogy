(() => {
'use strict';
const byId=id=>document.getElementById(id);
const all=(sel,root=document)=>[...root.querySelectorAll(sel)];
const {people:P,families:F,sources:S,stories,timeline}=JSON.parse(byId('data').textContent);
const phone=matchMedia('(max-width: 560px) and (min-height: 590px)');
let T=makePedigree(P,F,phone.matches);
const refs=Object.keys(S), ids=Object.keys(P);
const ordered=ids.filter(k=>!P[k].private).sort((a,b)=>P[a].label.localeCompare(P[b].label,'da'));
const chapters=new Map(stories.map(s=>[s.id,s]));
const uses=new Map(refs.map(q=>[q,[]]));
for (const k of ids) for(const q of P[k].refs) uses.get(q).push(k);
for (const [a,b,, , ,q] of F) if (q) for(const k of [a,b]) {
  if(k&&!uses.get(q).includes(k)) uses.get(q).push(k);
}
const mobile=matchMedia('(max-width: 880px)');
const branches={n:'Farfar',y:'Farmor',h:'Morfar',m:'Mormor'};
const names={n:'Niels',y:'Yvonne',h:'Harry',m:'Marryon'};
const homeKeys=['niels','yvonne','harry','marion'];
const archiveNames={niels:['P27','Niels og cyklen i Gentofte'],harry:['P88','Se Harry i sin taxa'],marion:['DRp','Se konfirmanderne i 1957'],sonjaC:['SG53','Se portrættet af Sonja'],christian:['P64','Se butikkerne i Gentoftegade'],yvonne:['GW36','Jægersborg Station set fra luften']};
const month=['januar','februar','marts','april','maj','juni','juli','august','september','oktober','november','december'];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const icon=k=>`<svg class="ic" aria-hidden="true"><use href="#i-${k}"></use></svg>`;
const norm=v=>String(v??'').toLocaleLowerCase('da').replaceAll('å','aa').replaceAll('æ','ae').replaceAll('ø','oe').normalize('NFD').replace(/\p{M}/gu,'').replace(/[^a-z0-9]+/g,' ').trim();
const searchTerms=s=>norm(s).split(' ').filter(Boolean);
const has=(hay,terms)=>terms.every(w=>hay.includes(w));
const app=byId('tree'), stage=byId('stage'), world=byId('world'), panel=byId('panel');
const body=byId('panelBody'), sheet=byId('sheet'), viewer=byId('viewer'), lookup=byId('lookup');
const text=(id,val)=>{byId(id).textContent=val;};
const say=v=>text('announce',v);
const stamp=(value,where)=>[date(value),where].filter(Boolean).join(' · ');
function date(v) {
  if(!v) return '';
  if(/^\d{4}-\d\d-\d\d$/.test(v)){
    const [y,m,d]=v.split('-'); return `${+d}. ${month[+m-1]} ${y}`;
  }
  if(v.startsWith('BEF ')){
    const [,d,m,y]=v.split(' ');
    return `Før ${d}. ${month['JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ').indexOf(m)]} ${y}`;
  }
  return v.replace('BET ','Ca. ').replace(' AND ','–').replace('ABT ','Ca. ');
}
const together=(values,split=' · ')=>values.filter(Boolean).join(split);
const personName=k=>P[k].label;
const link=(url,caption,cls='ext')=>`<a class="${cls}" target="_blank" rel="noopener noreferrer" href="${esc(url)}">${esc(caption)}${icon('outer')}</a>`;
const personLink=(k,title)=>`<button class="inline" data-p="${k}">${esc(title||personName(k))}</button>`;
function badge(k){
  if(P[k].adoptive) return 'Adoption';
  if(P[k].tier==='speculative') return 'Usikker';
  if(P[k].tier==='moderate_signal') return 'Med forbehold';
  return '';
}
function monogram(k) {
  const p=P[k],words=p.label.split(' ');
  return `<span class="mono" aria-hidden="true">${p.private?icon('person'):esc(words[0][0]+(words.length>1?words.at(-1)[0]:''))}</span>`;
}
const tone=k=>'tone-'+(P[k].side||k);
const life=k=>P[k].life||'';
function shortLife(k){
  if(k==='yvonne')return 'Født 1920';
  if(k==='harry')return 'Død ca. 1995–97';
  if(k==='marion')return '1943 – ca. 1979';
  const label=life(k);
  return label.length>21?label.split(' · ')[0].replace('Sandsynligvis født','Født ca.').replace(/, \d+ år gammel/,'').replace('Sandsynligvis begravet 6. januar','Begravet ca.'):label;
}
function stripRole(k){
  if(P[k].relative) return 'Sidegren';
  if(P[k].adoptive) return 'Adoptivfar';
  return P[k].role;
}
function personRow(k,relation='',className=''){
  const p=P[k];
  return `<button data-p="${k}" class="personRow ${tone(k)} ${className}">${monogram(k)}
    <span><b>${esc(p.label)}</b><small>${esc(together([relation||p.role,life(k)]))}</small></span>${icon('next')}</button>`;
}
function kind(q){
  if(!S[q][1]) return 'family';
  if(S[q][1].includes('arkiv.dk/vis/')) return q==='DRbooks'?'other':'photos';
  if(S[q][2]) return 'images';
  return 'other';
}
const sourceKinds={images:'Udsnit',photos:'Arkivfotos',family:'Familieminder',other:'Øvrige kilder'};
const media=q=>({images:'search',photos:'photo',family:'note',other:'file'}[kind(q)]);
const cite=q=>`<button data-q="${q}" class="cite" title="${esc(S[q][0])}" aria-label="${esc(q+' · '+S[q][0])}">${esc(q)}</button>`;
const refsLine=qs=>`<span class="refs">${qs.map(cite).join('')}</span>`;
const license=()=>`<small class="credit">Foto © Lennart Larsen, Nationalmuseet · DMR-167916 · ${link('https://creativecommons.org/licenses/by-sa/4.0/','CC BY-SA 4.0')} · Uændret gengivelse</small>`;
function sourceRow(q,large=false) {
  const [title,url,img,caption]=S[q];
  return `<button class="sourceRow${large?' broad':''}" data-q="${q}">
    ${large&&img?thumbnail(q,'miniature'):`<span class="srcIcon">${icon(media(q))}</span>`}
    <span><small>${q} · ${sourceKinds[kind(q)]}</small><b>${esc(title)}</b>${large&&caption?`<span class="srcBrief">${esc(caption)}</span>`:''}</span>${icon('next')}</button>`;
}
const thumbnail=(q,cls='')=>`<span class="art ${cls}" data-img="${q}" aria-hidden="true"></span>`;
function mount(el,markup){
  el.innerHTML=markup;
  for(const slot of all('[data-img]',el)){
    const image=byId('scans').content.getElementById('doc-'+slot.dataset.img).cloneNode(false);
    image.removeAttribute('id'); image.removeAttribute('data-url');
    slot.append(image);
  }
}
function recordPicture(q,label) {
  if(!q||!S[q][2])return '';
  return `<figure><button data-q="${q}" class="enlarge" aria-label="Forstør ${esc(S[q][0])}">${thumbnail(q,'primary')}<span>${icon('max')}</span></button>
  <figcaption>${esc(label||S[q][0])}${q==='OW47'?license():''}</figcaption></figure>`;
}
const validKeys=qs=>[...new Set(qs.filter(q=>q&&S[q]))];
const personIndex=new Map(ids.map(k=>{
  const p=P[k];
  return [k,norm([p.label,p.name,p.role,(p.aliases||[]).map(a=>a.slice(0,2).join(' ')).join(' '),
    k==='frederik'?'Julius Christensen Frederik Julius Christensen':'',p.birthplace,p.baptplace,p.work,p.residence,p.deathplace,p.life,p.memorial,p.intermentplace,
    p.side?names[p.side]+'s gren':'',k==='harry'?'Harry Frode Jensen Hørve Lillebil Asnæsbilen Asnæs Bilen Vallekildevej 18 Højbjergvej 4 Ordrup':''].join(' '))];
}));
const recordIndex=new Map(refs.map(q=>[q,norm([q,S[q][0],S[q][3],...uses.get(q).map(personName)].join(' '))]));
const chapterIndex=new Map(stories.map(s=>[s.id,norm([s.title,s.when,s.place,s.lead,...s.paras,...s.people.map(personName)].join(' '))]));
const yearIndex=timeline.map(e=>norm([e.date,e.text,...e.people.map(personName),...e.refs].join(' ')));
function rankPeople(query,keys){
  const words=searchTerms(query), full=norm(query);
  if(!words.length) return keys;
  const rank=k=>norm(personName(k)).startsWith(full)?0:has(norm(personName(k)),words)?1:2;
  return keys.filter(k=>has(personIndex.get(k),words)).sort((a,b)=>rank(a)-rank(b));
}

// The visible branches, camera and selected profile are independent.
let view='tree', current='harry', tab='history', graph, side='all', extra=false;
let expanded=new Set(['you','father','mother']), camera={x:0,y:0,z:1}, fitted=true;
const showPanel=()=>!panel.hidden;
function resetTree(includeAll=false){
  side='all'; extra=includeAll;
  expanded=new Set(includeAll?T.canOpen:['you','father','mother']);
  draw();
  if(!graph.positions.has(current)) closeProfile();
  fit();
}
function card(n) {
  const k=n.id,p=P[k], open=expanded.has(k), able=T.canOpen.includes(k);
  const title=`${p.label}, ${p.role}${life(k)?', '+life(k):''}`;
  const note=badge(k);
  const split=p.label.lastIndexOf(' ');
  const name=split<0?esc(p.label):`<span>${esc(p.label.slice(0,split))}</span> <span>${esc(p.label.slice(split+1))}</span>`;
  const compact=split<0?esc(p.label):`${esc(p.label.split(' ')[0])} <br>${esc(p.label.slice(split+1))}`;
  const cls=p.label.length>30?'tall':p.label.length>22?'long':'';
  return `<div class="node ${tone(k)} ${cls}" data-node="${k}" style="left:${n.x}px;top:${n.y}px">
  <button class="card" data-p="${k}" title="${esc(title)}" aria-label="${esc(title+(note?', '+note:''))}" aria-pressed="${current===k&&showPanel()}">
  ${monogram(k)}<span class="cardText"><span class="relation">${esc(stripRole(k))}</span><b class="real">${name}</b>
  <b class="short">${compact}</b><span class="lifespan">${esc(shortLife(k))}</span></span>
  ${note?`<span class="uncertain" title="${esc(note)}">${p.adoptive?'A':p.tier==='speculative'?'?':'≈'}</span>`:''}</button>
  ${able?`<button class="grow" data-grow="${k}" aria-expanded="${open}" title="${open?'Skjul':'Vis'} forældre til ${esc(p.label)}" aria-label="${open?'Skjul':'Vis'} forældre til ${esc(p.label)}">${icon(open?'minus':'plus')}</button>`:''}</div>`;
}
function connections(){
  const pos=graph.positions, elem=[];
  const path=(d,cls='')=>elem.push(`<path d="${d}" class="${cls}"/>`);
  for(const [a,b] of graph.bonds){
    const l=pos.get(a),r=pos.get(b);
    path(`M${l.x} ${l.y}H${r.x}`,'partner');
  }
  for(const family of graph.edges){
    const adults=family.adults.map(k=>pos.get(k)), kids=family.children.map(k=>pos.get(k));
    const top=adults[0].y+T.card/2, bottom=kids[0].y-T.card/2;
    const one=kids.length===1;
    const hi=top+(bottom-top)*(one?.435:.285),lo=bottom-(bottom-top)*.385;
    const middle=adults.reduce((a,b)=>a+b.x,0)/adults.length;
    const joint=one?kids[0].x:middle;
    for(const n of adults){
      const x=n.x, r=Math.min(14,Math.abs(joint-x)/2);
      const end=x+Math.sign(joint-x)*r;
      const d=`M${x} ${top-1}V${hi-r}Q${x} ${hi} ${end} ${hi}H${joint}`;
      path(d,P[n.id].adoptive?'adopt':P[n.id].tier==='speculative'?'tentative':'');
    }
    if(!one)path(`M${middle} ${hi}V${lo}`);
    for(const n of kids){
      const x=n.x,h=one?hi:lo,r=Math.min(12,Math.abs(joint-x)/2);
      const end=x+Math.sign(joint-x)*r;
      path(`M${joint} ${h}H${end} Q${x} ${h} ${x} ${h+r}V${bottom+1}`);
    }
    if(adults.length>1) elem.push(`<circle cx="${joint}" cy="${hi}" r="3.6"/>`);
  }
  return elem.join('');
}
function draw(){
  graph=T.arrange(expanded,extra,side);
  byId('nodes').innerHTML=graph.nodes.slice().sort((a,b)=>a.y-b.y||a.x-b.x).map(card).join('');
  byId('edges').innerHTML=connections();
  byId('extra').checked=extra; byId('side').value=side;
  byId('less').disabled=graph.nodes.length<=1;
  byId('more').disabled=!graph.expandable.length;
  byId('allTree').classList.toggle('on',graph.nodes.length===ids.length);
  const levels=1+Math.max(...ids.map(k=>P[k].generation));
  text('stat',`${levels} generationer · Viser ${graph.nodes.length} af ${ids.length}`);
  const overview=byId('overview');
  overview.hidden=graph.nodes.length<18;
  if(!overview.hidden){
    const {minX,minY,maxX,maxY}=graph;
    const w=maxX-minX,h=maxY-minY;
    const tiles=graph.nodes.map(n=>`<rect class="${tone(n.id)}" x="${n.x-96}" y="${n.y-46}" width="192" height="92" rx="26"/>`).join('');
    overview.innerHTML=`<svg role="img" aria-label="Oversigt over de viste grene" viewBox="${minX} ${minY} ${w} ${h}">${tiles}<rect id="bounds" fill="none"/></svg>`;
  }
  setSelection();
}
function setSelection(){
  const route=showPanel()?T.routes.get(current)||[]:[];
  for(const el of all('.node',world)){
    const k=el.dataset.node;
    el.querySelector('.card').setAttribute('aria-pressed',String(showPanel()&&current===k));
    el.classList.toggle('route',route.includes(k));
  }
}
function apply(){
  const {x,y,z}=camera;
  world.style.transform=`translate3d(${x}px,${y}px,0) scale(${z})`;
  world.classList.toggle('small',z<.77);
  world.classList.toggle('tiny',z<.52);
  world.classList.toggle('distant',z<.28);
  byId('mapHint').hidden=z>=.28||!fitted;
  byId('overview').hidden=graph.nodes.length<18||fitted;
  world.style.setProperty('--pin',Math.min(70,Math.max(28,27/z))+'px');
  text('scale',Math.round(z*100)+' %');
  byId('zoomIn').disabled=z>=2.5;
  byId('zoomOut').disabled=z<=.034;
  const bounds=byId('bounds');
  if(bounds){
    bounds.setAttribute('x',-x/z);bounds.setAttribute('y',-y/z);
    bounds.setAttribute('width',stage.clientWidth/z);bounds.setAttribute('height',stage.clientHeight/z);
  }
}
function fit(){
  if(!graph||!stage.clientWidth) return;
  const {minX,maxX,minY,maxY}=graph;
  const w=stage.clientWidth,h=stage.clientHeight;
  const pad=w<520?12:30;
  const z=Math.max(.034,Math.min(1.15,(w-2*pad)/(maxX-minX),(h-38)/(maxY-minY)));
  camera={x:w/2-(minX+maxX)*z/2,y:h/2-(minY+maxY)*z/2,z};
  fitted=true;apply();
}
function centerOn(k,z=camera.z){
  const n=graph.positions.get(k);
  if(!n||!stage.clientWidth)return;
  camera={x:stage.clientWidth/2-n.x*z,y:stage.clientHeight/2-n.y*z,z};
  fitted=false;apply();
}
function ensureVisible(k,forceZoom=false){
  if(!graph.positions.has(k))return;
  const p=graph.positions.get(k),{x,y,z}=camera,w=stage.clientWidth,h=stage.clientHeight;
  if(forceZoom||z<.30){centerOn(k,Math.max(z,mobile.matches?.89:1));return;}
  if(x+p.x*z-110*z<0||x+p.x*z+110*z>w||y+p.y*z-70*z<0||y+p.y*z+60*z>h) centerOn(k);
}
function zoomTo(z,x=stage.clientWidth/2,y=stage.clientHeight/2){
  z=Math.max(.034,Math.min(2.5,z));
  const f=z/camera.z;
  camera={x:x+(camera.x-x)*f,y:y+(camera.y-y)*f,z};
  fitted=false; apply();
}
function rebuild(center,skipFit=false){
  const old=graph.positions.get(center), before={...camera};
  draw();
  if(!graph.positions.has(current)&&showPanel()) closeProfile();
  const next=graph.positions.get(center);
  if(old&&next&&(!fitted||skipFit)){
    camera.x=before.x+(old.x-next.x)*before.z;
    camera.y=before.y+(old.y-next.y)*before.z;
    fitted=false;apply();
  } else fit();
}
function reveal(k){
  if(graph.positions.has(k))return;
  const direct=T.owner.get(k)||k, path=T.routes.get(direct);
  if(side!=='all'&&path[1]&&path[1]!==side)side='all';
  for(const id of path.slice(0,-1)) expanded.add(id);
  if(T.owner.has(k)){extra=true;expanded.add(direct);}
  draw();
  if(!graph.positions.has(k)){
    expanded=new Set(T.canOpen);extra=true;side='all';draw();
  }
}
function toggle(k){
  if(expanded.has(k)){
    for(const id of [...expanded]) if(T.routes.get(id).includes(k))expanded.delete(id);
  } else expanded.add(k);
  const prev=camera.z;
  rebuild(k);
  if(camera.z<.43&&prev>.48) centerOn(k,Math.min(1,prev));
  say(`${expanded.has(k)?'Viser':'Skjuler'} forældre til ${personName(k)}. ${graph.nodes.length} personer vises.`);
}
function changeLevel(more){
  if(more)graph.expandable.forEach(k=>expanded.add(k));
  else{
    const open=graph.nodes.filter(n=>expanded.has(n.id));
    const row=Math.min(...open.map(n=>n.y));
    for(const n of open) if(n.y===row)expanded.delete(n.id);
  }
  rebuild(current);
  say(`${graph.nodes.length} personer vises`);
}
byId('side').onchange=e=>{
  side=e.target.value;expanded.add('you');
  if(side!=='all')expanded.add(side);else{expanded.add('father');expanded.add('mother');}
  fitted=true;rebuild();
};
byId('extra').onchange=e=>{extra=e.target.checked; rebuild(current);};
byId('homeTree').onclick=()=>{resetTree();if(!mobile.matches) choose('harry',{record:false});else closeProfile();fit();setRoute('tree',true);};
byId('allTree').onclick=()=>{resetTree(true);say('Alle grene er åbne. Vælg et kort for at zoome ind.');};
byId('more').onclick=()=>changeLevel(true);
byId('less').onclick=()=>changeLevel(false);
byId('zoomOut').onclick=()=>zoomTo(camera.z/1.26);
byId('zoomIn').onclick=()=>zoomTo(camera.z*1.26);
byId('whole').onclick=byId('scale').onclick=fit;
byId('screen').onclick=()=>{
  const large=document.body.classList.toggle('wide');
  const btn=byId('screen'); btn.innerHTML=icon(large?'min':'max');
  btn.setAttribute('aria-pressed',String(large)); btn.title=large?'Tilbage til normal visning':'Større arbejdsområde';
  btn.setAttribute('aria-label',btn.title);
  if(fitted)fit();
};
byId('overview').onclick=e=>{
  const svg=byId('overview').querySelector('svg');
  const target=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
  const near=graph.nodes.slice().sort((a,b)=>Math.hypot(a.x-target.x,a.y-target.y)-Math.hypot(b.x-target.x,b.y-target.y))[0];
  if(near) centerOn(near.id,Math.max(.7,camera.z));
};
phone.addEventListener('change',()=>{
  T=makePedigree(P,F,phone.matches);draw();fit();
});
mobile.addEventListener('change',()=>{
  app.classList.toggle('peek',mobile.matches&&showPanel());
  if(fitted)fit();else if(showPanel())ensureVisible(current);
});
let lastSize=null,preSheet=null;
new ResizeObserver(()=>{
  const w=stage.clientWidth,h=stage.clientHeight;
  if(!w||!h||!graph)return;
  if(fitted||!lastSize)fit();
  else if(lastSize[0]!==w||lastSize[1]!==h){
    const [ow,oh]=lastSize;
    camera.x+=(w-ow)/2;camera.y+=(h-oh)/2;
    apply();if(showPanel())ensureVisible(current);
  }
  lastSize=[w,h];
}).observe(stage);

// Pan, pinch and scroll all use the same camera. A drag must not open a profile.
const pointers=new Map();
let gesture, blockTap=false;
function local(e){
  const r=stage.getBoundingClientRect();
  return {x:e.clientX-r.left,y:e.clientY-r.top};
}
function begin(){
  const [a,b]=pointers.values();
  if(!a){gesture=null;return;}
  gesture={...camera,ox:b?(a.x+b.x)/2:a.x,oy:b?(a.y+b.y)/2:a.y,length:b?Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)):0};
}
stage.addEventListener('pointerdown',e=>{
  if(e.button!==0||pointers.size>=2)return;
  if(!pointers.size)blockTap=false;
  pointers.set(e.pointerId,local(e));
  if(!e.target.closest('button')) stage.setPointerCapture(e.pointerId);
  else e.target.closest('button').setPointerCapture(e.pointerId);
  begin();
});
stage.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId)||!gesture)return;
  pointers.set(e.pointerId,local(e));
  const [a,b]=pointers.values();
  const g=gesture, cx=b?(a.x+b.x)/2:a.x,cy=b?(a.y+b.y)/2:a.y;
  if(!b&&!blockTap&&Math.hypot(cx-g.ox,cy-g.oy)<5)return;
  stage.classList.add('moving');blockTap=true;fitted=false;
  const z=b?Math.max(.034,Math.min(2.5,g.z*Math.hypot(a.x-b.x,a.y-b.y)/g.length)):g.z;
  camera={x:cx-(g.ox-g.x)*z/g.z,y:cy-(g.oy-g.y)*z/g.z,z};
  apply();
});
function endGesture(e){
  if(!pointers.delete(e.pointerId))return;begin();
  if(!pointers.size)stage.classList.remove('moving');
}
for(const type of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(type,endGesture);
stage.addEventListener('click',e=>{if(blockTap&&e.detail){e.preventDefault();e.stopPropagation();blockTap=false;}},true);
stage.addEventListener('wheel',e=>{
  e.preventDefault();
  const p=local(e),delta=e.deltaY*(e.deltaMode===1?16:1);
  zoomTo(camera.z*Math.exp(-Math.max(-180,Math.min(delta,180))*(e.ctrlKey?.009:.0023)),p.x,p.y);
},{passive:false});
stage.addEventListener('dblclick',e=>{
  if(!e.target.closest('button')){const p=local(e);zoomTo(camera.z*1.65,p.x,p.y);}
});
function focusCard(k){
  const card=world.querySelector('button.card[data-p="'+k+'"]');
  if(card){card.focus({preventScroll:true});ensureVisible(k);}
}
stage.onkeydown=e=>{
  if(e.ctrlKey||e.metaKey||e.altKey)return;
  if(['+','=','-','0'].includes(e.key)){
    e.preventDefault();if(e.key==='0')fit();else zoomTo(camera.z*(e.key==='-'?.8:1.25));return;
  }
  const id=e.target.closest('[data-node]')?.dataset.node||current;
  if((e.key==='Enter'||e.key===' ')&&e.target===stage){
    e.preventDefault();choose(graph.positions.has(id)?id:'you',{focus:true});return;
  }
  if(!e.key.startsWith('Arrow'))return;
  e.preventDefault();
  const k=graph.positions.has(id)?id:'you',n=graph.positions.get(k);
  let next;
  if(e.key==='ArrowUp'){
    if(T.parents(k).length&&!expanded.has(k)&&T.direct.has(k))toggle(k);
    next=T.parents(k).find(i=>graph.positions.has(i));
  } else if(e.key==='ArrowDown'){
    next=T.children(k).find(i=>graph.positions.has(i));
  } else{
    const direction=e.key==='ArrowLeft'?-1:1;
    next=graph.nodes.filter(i=>i.y===n.y&&(i.x-n.x)*direction>0)
      .sort((a,b)=>Math.abs(a.x-n.x)-Math.abs(b.x-n.x))[0]?.id;
  }
  if(next)focusCard(next);
};
stage.addEventListener('focusin',e=>{
  const id=e.target.closest('[data-node]')?.dataset.node;
  if(id&&e.target.matches(':focus-visible')) ensureVisible(id);
});

// Profile text always comes from one record. Alternative names lead to the same person.
function facts(k){
  const p=P[k],items=[];
  const add=(what,value,source)=>{
    if(!value)return;
    const qs=validKeys((source||'').split(' '));
    items.push(`<div><dt>${esc(what)}</dt><dd>${esc(value)} ${qs.map(cite).join('')}</dd></div>`);
  };
  if(p.name!==p.label)add('Fødenavn',p.name,p.bref||p.refs[0]);
  for(const [a,b,type,q] of p.aliases||[]){
    if(a+' '+b!==p.label)add(type==='married'?'Som gift':'I andre kilder',a+' '+b,q);
  }
  if(k==='frederik'){
    add('I fødselsbogen','Julius Christensen','FO73m');
    add('Før adoptionen','Frederik Julius Christensen','FO91i');
  }
  if(p.born)add('Født',stamp(p.born,p.birthplace),p.brefs||p.bref||p.refs[0]);
  if(p.bapt)add(p.homebapt||['birthe','georgine','michael'].includes(k)?'Hjemmedøbt':'Døbt',stamp(p.bapt,p.baptplace),p.bapref||p.refs[0]);
  if(p.confirmation)add('Konfirmeret',stamp(p.confirmation,p.confplace),p.confref);
  if(k==='frederik')add('Adopteret','14. november 1893 · København','FO93a');
  for(const [a,b,,w,place,q] of T.families(k)) if(w)add('Viet',together([personName(a===k?b:a),stamp(w,place)]),q);
  if(k==='harry')add('Muligt fuldt navn','Harry Frode Jensen','HF80');
  if(p.work)add('Erhverv',p.work);
  if(p.residence)add('Bopæl ifølge familien',p.residence,p.resref);
  if(p.death)add(['harry','niels','marion'].includes(k)?'Død ifølge familien':'Død',stamp(p.death,p.deathplace),p.dref||({niels:'F1',harry:'F3',marion:'F3'}[k]));
  if(k==='yvonne')add('Død ifølge familien','I midten af 2000’erne','F1');
  if(p.cremation)add('Kremeret',stamp(p.cremation,p.cremationplace),p.cref);
  if(p.interment)add('Begravet',stamp(p.interment,p.intermentplace),p.iref);
  if(p.memorial)add('Gravsted ifølge familien',p.memorial,'F1');
  if(p.burial)add('Urne nedsat',p.burial,p.dref);
  return items.length?`<h3>Livsforløb</h3><dl class="facts">${items.join('')}</dl>`:'';
}
function note(k){
  return `<div class="observation"><h3>${icon('info')}${P[k].private?'Om personkortet':'Hvad kilderne fortæller'}</h3><p>${esc(P[k].note)}</p></div>`;
}
const related=k=>stories.filter(s=>s.people.includes(k))
  .sort((a,b)=>a.people.indexOf(k)-b.people.indexOf(k));
function storyRow(s) {
  return `<button class="storyRow" data-story="${s.id}"><span class="srcIcon">${icon('book')}</span><span><b>${esc(s.title)}</b><small>${esc(together([s.when,s.place]))}</small></span>${icon('next')}</button>`;
}
function archiveLink(k) {
  if(!archiveNames[k])return '';
  const [q,label]=archiveNames[k];
  return `<div class="photoLink">${icon('photo')}${link(S[q][1],label)}${cite(q)}</div>`;
}
function historyPane(k){
  const p=P[k],linked=related(k);
  const a=linked[0];
  const hero=({harry:'Htitle',niels:'G49',yvonne:'G20',marion:'SB43',oleW:'OW47',frederik:'FO93a'})[k]||
    linked.find(s=>s.art&&p.refs.includes(s.art))?.art||p.refs.find(q=>S[q][2]);
  const summary=k==='harry'?'Skolegade 13 i Hørve var både din morfars hjem og adressen på Hørve Lillebil. Skødet fra 1988 nævner Harry Jensen. På et tidligere skøde fra Vallekildevej står der et navn mere. Din morfar hed sandsynligvis Harry Frode Jensen.':p.story;
  const lead=a?`<button class="readStory" data-story="${a.id}">${icon('book')}${k==='harry'?'Læs hele Harrys historie':esc(a.title)}${icon('right')}</button>`:'';
  const recent=timeline.filter(e=>e.people.includes(k));
  return `<div class="bio">
    ${badge(k)?`<span class="caution">${esc(badge(k))}</span>`:''}
    <p class="lifeStory">${esc(summary)}</p>${lead}${k==='harry'?storyRow(chapters.get('harrys-familie')):''}${archiveLink(k)}
    ${hero?recordPicture(hero,k==='harry'?'Harry Jensens skøde fra 1988 og notatet om skifte i 1995':null):''}
    ${linked.length>1?`<h3>Flere historier</h3>${linked.slice(1).filter(s=>k!=='harry'||s.id!=='harrys-familie').map(storyRow).join('')}`:''}
    ${facts(k)}${note(k)}
    ${recent.length?`<details><summary>På tidslinjen · ${recent.length}</summary>${recent.map(e=>`<div class="when"><b>${esc(e.date)}</b><p>${esc(e.text)}</p>${refsLine(e.refs)}</div>`).join('')}</details>`:''}
    ${p.private?`<h3>De nærmeste i træet</h3>${T.parents(k).map(a=>personRow(a)).join('')}`:''}
    <button class="subline" data-ptab="rel">${icon('tree')}Se familien${icon('right')}</button>
  </div>`;
}
function familyPane(k){
  const group=(headline,rows)=>rows.length?`<h3>${headline}</h3>${rows.join('')}`:'';
  const pa=T.parents(k),sib=T.siblings(k),kids=T.children(k),path=T.routes.get(k)||[];
  const other=T.families(k).map(([a,b,cs,when,where,q])=>{
    const mate=a===k?b:a;
    if(!mate)return '';
    const couple=when||a==='perO';
    const title=couple?'Ægtefælle':k==='father'||k==='mother'?'Forælder til dig':'Medforælder';
    const detail=when?`<div class="fine">Viet ${esc(stamp(when,where))} ${cite(q)}</div>`:'';
    return personRow(mate,title)+detail;
  }).filter(Boolean);
  return `<div class="familyPane">
  <button class="returnTree" data-centre>${icon('fit')}Vis i stamtræet</button>
  ${group('Forældre',pa.map(a=>personRow(a,a==='perO'?'Adoptivfar':a==='christianeO'?'Biologisk mor':P[a].sex==='F'?'Mor':'Far')))}
  ${k==='harry'?`<h3>Forældre og søskende</h3>
    <p class="fine">Vi har fundet navnet Harry Frode Jensen på et skøde og et spor til en fødselsdag i august 1933. Vi mangler stadig en kilde, der knytter ham til forældre eller søskende.</p>
    ${storyRow(chapters.get('harrys-familie'))}
    <p class="fine">Harrys hjem lå på ${esc(P.harry.residence)}. ${cite('F12')} ${cite('Htitle')}</p>`:pa.length===0?'<p class="fine">Forældrene er ikke fastlagt i denne gren.</p>':''}
  ${pa.length===1?`<p class="fine">Kun den ene forælder er med sikkerhed identificeret her.</p>`:''}
  ${k==='frederik'?`<p class="fine">Per adopterede Frederik efter Christianes død. Den biologiske far er ikke fastslået. ${cite('FO93a')}</p>`:''}
  ${group('Søskende',sib.map(a=>personRow(a,P[a].sex==='F'?'Søster':'Bror')))}
  ${group('Ægtefælle eller medforælder',other)}
  ${['harry','marion'].includes(k)?'<p class="fine">Harry og Marryon var dine bedsteforældre. Deres eventuelle vielse er ikke dokumenteret.</p>':''}
  ${group('Børn i træet',kids.map(a=>personRow(a,k==='perO'?'Adoptivsøn':a==='you'?'Barn':P[a].sex==='F'?'Datter':'Søn')))}
  ${path.length>1?`<h3>Din forbindelse</h3><ol class="lineage">${path.map(a=>`<li>${a===k?`<b>${esc(personName(a))}</b>`:personLink(a)}${badge(a)?`<small>${esc(badge(a))}</small>`:''}</li>`).join('')}</ol>`:''}
  </div>`;
}
function sourcesPane(k){
  const more=F.filter(f=>f.includes(k)&&f[5]).map(f=>f[5]);
  const qs=validKeys([...P[k].refs,...more]);
  return `<div class="personalSources"><p class="fine">${qs.length?`${qs.length} ${qs.length===1?'kilde':'kilder'}. Vælg en kilde for at læse mere. `:'Her vises kun din plads i familien.'}</p>
    ${qs.map(q=>sourceRow(q)).join('')}${note(k)}</div>`;
}
function setProfileTab(value,focus=false){
  tab=value;
  for(const btn of all('[data-tab]')){
    const yes=btn.dataset.tab===value;
    btn.setAttribute('aria-selected',String(yes));btn.tabIndex=yes?0:-1;
    if(yes){body.setAttribute('aria-labelledby',btn.id);if(focus)btn.focus({preventScroll:true});}
  }
  mount(body,({history:historyPane,rel:familyPane,src:sourcesPane})[value](current));
  body.scrollTop=0;
}
byId('profileTabs').onkeydown=e=>{
  const tabs=all('[data-tab]'),idx=tabs.indexOf(e.target);
  if(idx===-1||!['ArrowRight','ArrowLeft','Home','End'].includes(e.key))return;
  e.preventDefault();
  const next=({Home:0,End:tabs.length-1,ArrowLeft:(idx+2)%3,ArrowRight:(idx+1)%3})[e.key];
  setProfileTab(tabs[next].dataset.tab,true);
};
function showProfile(k,value='history',focus=false){
  current=k;panel.hidden=false;
  const p=P[k],desc=p.side&&p.generation>2?together([p.role,names[p.side]+'s gren']):p.role;
  byId('identity').innerHTML=`<div class="who ${tone(k)}">${monogram(k)}
    <div><div class="eyebrow">${esc(desc)}</div><h2 tabindex="-1">${esc(p.label)}</h2>
    <div class="years">${esc(together([life(k),p.work], ' · '))}</div></div></div>
    <button id="closePerson" class="x" aria-label="Luk personkort" title="Luk personkort">${icon('close')}</button>`;
  byId('closePerson').onclick=()=>{closeProfile(true);setRoute('tree',true);};
  setProfileTab(value);setSelection();
  if(focus)panel.querySelector('h2').focus({preventScroll:true});
  app.classList.toggle('peek',mobile.matches);
  say(`${p.label}. ${p.role}.${life(k)}`);
}
function closeProfile(focus=false){
  panel.hidden=true;app.classList.remove('peek');
  setSelection();
  if(mobile.matches&&preSheet){
    if(preSheet.fitted)fitted=true;
    else if(preSheet.key===current){camera=preSheet.camera;fitted=false;apply();}
    preSheet=null;
  }
  if(focus&&graph.positions.has(current))focusCard(current);
  if(fitted)fit();
}
function choose(k,{record=true,focus=false,fromTree=false,profile='history'}={}){
  if(!Object.hasOwn(P,k))return;
  const wasOpen=showPanel(), available=graph.positions.has(k);
  if(record) remember();
  if(mobile.matches&&!wasOpen)preSheet={key:k,fitted,camera:{...camera}};
  closeDialogs();activate('tree');
  reveal(k);showProfile(k,profile,focus);
  if(fitted&&!wasOpen)fit();
  if(!available||(!fromTree&&camera.z<.60)||mobile.matches)centerOn(k,phone.matches ? .75 : 1);
  else ensureVisible(k);
  if(record) setRoute('p-'+k);
}

// Collections are rendered only on their first visit or when a filter changes.
const filters={people:'all',stories:'all',timeline:'all',archive:'all'};
const initialized=new Set();
let sourceLimit=24;
function pills(host,key,entries){
  byId(host).innerHTML=entries.map(([value,label])=>`<button class="pill" data-filter="${key}" data-val="${value}" aria-pressed="${String(filters[key])===String(value)}">${esc(label)}</button>`).join('');
}
const empty=(id,message)=>`<div class="blank">${icon('search')}<h3>${esc(message)}</h3><button class="inline" data-clear="${id}">Nulstil søgningen</button></div>`;
const tagOptions=()=>[['all','Alle grene'],...Object.entries(names).map(([v,n])=>[v,branches[v]+' · '+n])];
function listPeople(){
  pills('personTags','people',[...tagOptions(),['kin','Sidegrene']]);
  const filtered=rankPeople(byId('nameFilter').value,ordered).filter(k=>filters.people==='all'||filters.people===P[k].side||filters.people==='kin'&&!T.direct.has(k));
  byId('nameList').innerHTML=filtered.length?filtered.map(k=>personRow(k)).join(''):empty('people','Ingen personer passer til søgningen');
  say(`${filtered.length} personer`);
}
function storyTile(s){
  const k=s.people[0];
  const art=s.art?thumbnail(s.art,s.art==='T90a'?'advert':''):`<span class="placeHolder">${monogram(k)}</span>`;
  return `<article class="feature ${tone(k)}"><button data-story="${s.id}" aria-label="Læs ${esc(s.title)}">
    ${art}<span class="storyText"><span class="eyebrow">${esc(together([s.place,s.when]))}</span>
    <b>${esc(s.title)}</b><span>${esc(s.lead)}</span><span class="go">Læs historien${icon('right')}</span></span></button>
    ${s.art==='OW47'?license():''}</article>`;
}
function listStories(){
  pills('storyTags','stories',tagOptions());
  const words=searchTerms(byId('storyFilter').value);
  const hits=stories.filter(s=>(filters.stories==='all'||s.people.some(k=>P[k].side===filters.stories))&&has(chapterIndex.get(s.id),words));
  mount(byId('storyList'),hits.length?hits.map(storyTile).join(''):empty('stories','Ingen historier passer til søgningen'));
  say(`${hits.length} historier`);
}
function listYears(){
  const centuries=[...new Set(timeline.map(e=>Math.floor(e.year/100)*100))];
  pills('centuries','timeline',[['all','Alle år'],...centuries.map(c=>[c,c+'-tallet'])]);
  const words=searchTerms(byId('timeFilter').value);
  const hits=timeline.filter((e,i)=>(filters.timeline==='all'||Math.floor(e.year/100)*100===+filters.timeline)&&has(yearIndex[i],words));
  let last='';
  byId('timeList').innerHTML=hits.length?hits.map(e=>{
    const era=Math.floor(e.year/100)*100;
    const h=last===era?'':`<h2 class="era">${era}-tallet</h2>`;
    last=era;
    return h+`<div class="event"><div class="eventDate">${esc(e.date)}</div><div><p>${esc(e.text)}</p>
      <div class="relatedNames">${e.people.map(k=>personLink(k)).join('')}${refsLine(e.refs)}</div></div></div>`;
  }).join(''):empty('timeline','Ingen begivenheder passer til søgningen');
  say(`${hits.length} begivenheder`);
}
function questions(){
  const cases=[
    ['Hvem var Harrys forældre?', 'En fødselsdagsomtale i avisregistret peger på onsdag den 11. august 1993 og dermed muligvis en fødsel den 11. august 1933. Vi skal også bruge et fødested eller et dokument, der knytter familien til den voksne Harry.','H93wed HS93 H95born','harry'],
    ['Hvornår døde Harry?', 'En mulig nekrolog stod i Venstrebladet den 1. maj 1995. Den 8. juni 1995 blev der noteret offentlig skiftebehandling i tingbogen for hans hjem. Det gør foråret 1995 til det stærkeste spor. Ingen af datoerne er en bekræftet dødsdato.','HS95 H95n Htitle F8','harry'],
    ['Hvilket navn brugte Marryon som voksen?', 'Navnet Marryon Jensen står tæt på Højbjergvej 4 og ordet »død« i avisregistret den 4. februar 1980. Adressen passer med Harrys i august. Det tyder på, at hun brugte Jensen og allerede var død, da Harry købte huset i Hørve. En eventuel vielse og hendes dødsdato er uafklarede.','M80HD M80n M80y F11 F13 HF80','marion'],
    ['Var festen en 60-årsdag?', 'Et muligt fødselsdagspor i Holbæk Amts Venstreblad den 10. august 1993 og to fotografier fra samme måned er værd at sammenligne. Billedteksterne kalder manden Harry Madsen.','H93fy P93a P93b P88','harry'],
    ['Hvilken dag blev de begravet?', 'Familien husker Niels og Yvonne på Mariebjerg Kirkegård. Begge fødselsdatoer er dokumenteret, men de præcise døds- og begravelsesdatoer mangler.','F1 R17 G20','yvonne'],
    ['Hvorfor valgte familien Daurehøj?', 'Tre brødres navneattester er dateret den 15. juni 1916. Datoen går igen hos Petra. Martin bruger også navnet i 1919. Hans egen attest mangler.','DR67 DR69P DR81H HE00 DR19w','martinD']
  ];
  byId('unsettled').innerHTML=cases.map(([title,p,qs,k])=>
    `<article><h3>${esc(title)}</h3><p>${esc(p)}</p><div class="relatedNames">${personLink(k)} ${refsLine(qs.split(' '))}</div></article>`).join('');
}
function listSources(append=false){
  if(!byId('unsettled').childElementCount)questions();
  if(!append)sourceLimit=24;
  pills('sourceTags','archive',[['all','Alle kilder'],...Object.entries(sourceKinds)]);
  const words=searchTerms(byId('sourceFilter').value);
  const hits=refs.filter(q=>(filters.archive==='all'||filters.archive===kind(q))&&has(recordIndex.get(q),words));
  const result=byId('sourceList');
  if(append){
    const part=document.createElement('div');mount(part,hits.slice(sourceLimit-24,sourceLimit).map(q=>sourceRow(q,true)).join(''));
    const first=part.firstElementChild;
    result.append(...part.childNodes);
    first?.focus({preventScroll:true});
  }else mount(result,hits.length?hits.slice(0,sourceLimit).map(q=>sourceRow(q,true)).join(''):empty('archive','Ingen kilder passer til søgningen'));
  byId('nextSources').hidden=sourceLimit>=hits.length;
  text('nextSources',`Vis flere · ${Math.min(hits.length,sourceLimit)} af ${hits.length}`);
  say(`${hits.length} kilder`);
}
byId('nextSources').onclick=()=>{sourceLimit+=24;listSources(true);};
const render={stories:listStories,people:listPeople,timeline:listYears,archive:listSources};
const inputs={stories:'storyFilter',people:'nameFilter',timeline:'timeFilter',archive:'sourceFilter'};
for(const [v,id] of Object.entries(inputs))byId(id).oninput=()=>render[v]();
function openDialog(el){
  if(!el.open)el.showModal();
  requestAnimationFrame(()=>{if(el.open)el.querySelector('input,button')?.focus({preventScroll:true});});
}
function closeDialogs(){
  for(const id of ['viewer','small','sheet','lookup'])if(byId(id).open)byId(id).close();
}
for(const dlg of all('dialog')){
  dlg.addEventListener('click',e=>{
    if(e.target!==dlg)return;
    const rect=dlg.getBoundingClientRect();
    if(e.clientX<rect.left||e.clientY<rect.top||e.clientX>rect.right||e.clientY>rect.bottom)dlg.close();
  });
}
function openStory(id) {
  const s=chapters.get(id);
  if(!s)return;
  if(lookup.open)lookup.close();
  text('sheetLabel','Familiehistorie');
  const more=stories.filter(v=>v!==s&&v.people.some(k=>s.people.includes(k))).slice(0,3);
  const photographs=s.refs.filter(q=>kind(q)==='photos'||['PAINT','PAINT2'].includes(q));
  const previews=(s.pictures||[]).map(q=>recordPicture(q,S[q][0])).join('');
  const head=s.art?recordPicture(s.art,s.caption):'';
  const content=s.paras.map((p,i)=>{
    const pieces=p.split(' | ');
    const title=pieces.length>1?`<h3>${esc(pieces.shift())}</h3>`:'';
    return `${title}<p>${esc(pieces.join(' '))}</p>${i===0?previews:''}`;
  }).join('');
  const gallery=photographs.length?`<div class="photoGroup"><h3>${s.id==='ribe'?'Portrætterne i Den Gamle By':'Fotografier hos arkivet'}</h3>${photographs.map(q=>`<div class="photoLink">${icon('photo')}${link(S[q][1],s.photoLabels?.[q]||S[q][0])}${cite(q)}</div>`).join('')}</div>`:'';
  const holder=byId('sheetBody');
  mount(holder,`<article class="article ${tone(s.people[0])}">
    <div class="eyebrow">${esc(together([s.place,s.when]))}</div>
    <h2>${esc(s.title)}</h2><p class="lead">${esc(s.lead)}</p>
    ${head}${gallery}${content}
    <h3>Personerne i historien</h3><div class="storyPeople">${s.people.map(k=>personRow(k)).join('')}</div>
    <details class="citations"><summary>Kilder til historien · ${s.refs.length}</summary>${s.refs.map(q=>sourceRow(q)).join('')}${(s.links||[]).map(([label,url])=>'<div class="photoLink">'+icon('file')+link(url,label)+'</div>').join('')}</details>
    ${more.length?`<h3>Læs videre</h3>${more.map(storyRow).join('')}`:''}
  </article>`);
  openDialog(sheet);holder.scrollTop=0;
}
let sourceZoom=1;
function scaleImage(value){
  sourceZoom=Math.max(.35,Math.min(5,value));
  const element=byId('scan');
  element.style.width=sourceZoom*100+'%';
  byId('minus').disabled=sourceZoom<=.35;
  byId('plus').disabled=sourceZoom>=5;
  text('fit',sourceZoom===1?'Tilpas':Math.round(sourceZoom*100)+' %');
}
function showSource(q){
  if(!Object.hasOwn(S,q))return;
  if(lookup.open)lookup.close();
  const [title,url,img,caption]=S[q],type=kind(q),photo=byId('photo'),scan=byId('scan');
  viewer.classList.toggle('noScan',!img);
  text('sourceType',q+' · '+sourceKinds[type]);
  photo.hidden=!img;
  if(img){
    const src=byId('scans').content.getElementById('doc-'+q);
    scan.src=src.src;scan.alt=title;scan.width=src.width;scan.height=src.height;
    scaleImage(1);
  }else{scan.removeAttribute('src');}
  const keys=uses.get(q);
  const label=type==='photos'?'Se fotografiet på arkiv.dk':type==='images'?'Åbn originalen hos arkivet':'Åbn kilden';
  const storiesFor=stories.filter(s=>s.refs.includes(q));
  byId('caption').innerHTML=`<h2>${esc(title)}</h2>${caption?`<p>${esc(caption)}</p>`:''}
    ${q==='OW47'?license():''}${url?link(url,label,'cta'):''}
    ${url?.includes('mediestream/')?'<p class="fine">Adgang til hele avisartiklen kan kræve et besøg på biblioteket. En søgetræffer kan dække flere artikler på siden.</p>':''}
    ${keys.length?`<div class="relatedNames">${keys.map(k=>personLink(k)).join('')}</div>`:''}
    ${storiesFor.length&&!sheet.open?storiesFor.map(s=>storyRow(s)).join(''):''}`;
  openDialog(viewer);byId('viewerScroll').scrollTop=photo.scrollLeft=0;
}
byId('plus').onclick=()=>scaleImage(sourceZoom*1.35);
byId('minus').onclick=()=>scaleImage(sourceZoom/1.35);
byId('fit').onclick=()=>{scaleImage(1);byId('photo').scrollLeft=0;};
byId('scan').onclick=e=>{
  const box=byId('photo'),img=e.target.getBoundingClientRect();
  const fx=(e.clientX-img.left)/img.width,fy=(e.clientY-img.top)/img.height;
  scaleImage(sourceZoom===1?2.3:1);
  box.scrollLeft=fx*box.scrollWidth-box.clientWidth/2;
  byId('viewerScroll').scrollTop=Math.max(0,fy*byId('scan').offsetHeight-byId('viewerScroll').clientHeight/2);
};
viewer.addEventListener('keydown',e=>{
  if(viewer.classList.contains('noScan')||e.ctrlKey||e.metaKey)return;
  if(e.key==='+'||e.key==='=')byId('plus').click();
  if(e.key==='-')byId('minus').click();
  if(e.key==='0')byId('fit').click();
});
function matches(){
  const query=byId('query').value,words=searchTerms(query);
  const people=words.length?rankPeople(query,ids):homeKeys;
  const foundStories=words.length?stories.filter(s=>has(chapterIndex.get(s.id),words)):[];
  const sources=words.length?refs.filter(q=>has(recordIndex.get(q),words)):[];
  const section=(title,rows,n,v)=>rows.length?`<div class="resultHead"><h3>${title}</h3>${rows.length>n?`<button class="inline" data-results="${v}">Vis alle ${rows.length}</button>`:''}</div>`:'';
  const html=section(words.length?'Personer':'Dine bedsteforældre',people,6,'people')+people.slice(0,6).map(k=>personRow(k)).join('')+
    section('Historier',foundStories,4,'stories')+foundStories.slice(0,4).map(storyRow).join('')+
    section('Kilder',sources,5,'archive')+sources.slice(0,5).map(q=>sourceRow(q)).join('');
  byId('matches').innerHTML=html||'<div class="blank">Ingen resultater. Prøv et sted, en anden stavemåde eller et årstal.</div>';
  byId('matches').scrollTop=0;
  say(`${people.length} personer, ${foundStories.length} historier og ${sources.length} kilder`);
}
function search(){
  if(lookup.open)return;
  closeDialogs();byId('query').value='';matches();openDialog(lookup);
}
byId('find').onclick=search;
byId('query').oninput=matches;
lookup.onkeydown=e=>{
  const options=all('#matches button'),i=options.indexOf(e.target);
  if(e.key==='Enter'&&i<0&&e.target===byId('query')){
    e.preventDefault();byId('matches').querySelector('[data-p],[data-story],[data-q]')?.click();
  }else if(e.key==='ArrowDown'||e.key==='ArrowUp'){
    e.preventDefault();const n=i+(e.key==='ArrowDown'?1:-1);
    (n<0?byId('query'):options[n]||options[0])?.focus();
  }
};

// The exports travel inside the page. Decode only a requested download, in small blocks.
const downloads={
  pdf:['Slægtsbogen','33 sider med historier, billeder og stamtræ','Vores_slaegt.pdf','book'],
  poster:['Stamtræ på ét ark','Hele familien som plakat i A0-format','Stamtrae.pdf','tree'],
  ged:['Til slægtsprogrammer','GEDCOM 5.5.1 med kilder og navnevarianter','Stamtrae.ged','file']
};
function smallDialog(title,content){
  text('smallTitle',title);
  byId('small').setAttribute('aria-label',title);
  byId('smallBody').innerHTML=content;openDialog(byId('small'));
  byId('smallBody').scrollTop=0;
}
byId('downloads').onclick=()=>{
  const rows=Object.entries(downloads).filter(([id])=>byId('file-'+id)).map(([id,[label,note,,ico]])=>
    `<button class="storyRow" data-file="${id}"><span class="srcIcon">${icon(ico)}</span><span><b>${label}</b><small>${note}</small></span>${icon('download')}</button>`).join('');
  smallDialog('Hent en kopi',`<p>Filerne ligger i denne side og kan gemmes uden internet.</p>${rows}<p class="fine">En privat udgave til familien. Kildelinks og arkivfotos åbner hos de enkelte arkiver, når du er online.</p>`);
};
async function download(id,button){
  const payload=byId('file-'+id).textContent, chunks=[];
  const old=button.innerHTML;button.disabled=true;button.textContent='Gør filen klar …';
  try {
    for(let i=0;i<payload.length;i+=65536){
      const str=atob(payload.slice(i,i+65536)),part=new Uint8Array(str.length);
      for(let j=0;j<str.length;j++)part[j]=str.charCodeAt(j);
      chunks.push(part);
      if(chunks.length%48===0)await new Promise(r=>setTimeout(r,0));
    }
    const url=URL.createObjectURL(new Blob(chunks,{type:id==='ged'?'application/octet-stream':'application/pdf'}));
    const a=document.createElement('a');a.href=url;a.download=downloads[id][2];
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
    say('Filen er klar');
  } finally {button.innerHTML=old;button.disabled=false;}
}
byId('treeHelp').onclick=()=>smallDialog('Sådan bruger du træet',`
  <h3>Vælg en person</h3><p>Tryk på et navn. Vælg <b>Historie</b> for at læse om personen, <b>Familie</b> for at besøge de nærmeste og <b>Kilder</b> for at se, hvor oplysningerne kommer fra.</p>
  <h3>Udforsk en gren</h3><p>Tryk på plus over et navn for at se forældrene. Minus lukker grenen. <b>Flere led</b> åbner en hel generation. Med <b>Sidegrene</b> får du også søskende og andre slægtninge med.</p>
  <h3>Find vej</h3><p>Træk i træet, og zoom med to fingre, musehjulet eller knapperne. Tryk på procenttallet for at få alle åbne grene på skærmen. Med <b>Til start</b> kommer du tilbage til dine fire bedsteforældre.</p>
  <h3>Hvad betyder tegnene?</h3><p>En streg forbinder forældre og børn. Den siger ikke i sig selv, at forældrene var gift. <b>A</b> og en stiplet linje viser en adoption. <b>≈</b> betyder, at der er et forbehold. <b>?</b> markerer en usikker oplysning. Læs forklaringen på personkortet.</p>
  <h3>Med tastaturet</h3><p>Brug Tab og piletaster i træet, og tryk Enter for at åbne et kort. Plus og minus styrer zoom. 0 tilpasser træet. Tryk på Ctrl K eller ⌘ K for at søge og Esc for at lukke.</p>
  <h3>Om denne udgave</h3><p>Her er ${ordered.length} navngivne personer. De nærmeste nulevende er kun vist ved deres rolle. ${refs.length} kildehenvisninger omfatter familieminder, originale opslag og søgespor. Flere henvisninger kan gælde samme dokument.</p>
  <p>Træet og de indbyggede udsnit virker uden internet. Brug arkivlinks for at se originalerne. Aviser kan have adgangsbegrænsninger. ${link('https://github.com/mattprusak/autoresearch-genealogy','Om den anvendte metode')}</p>`);

// Route history retains the branch, zoom, profile tab and reading position.
const views=['tree','stories','timeline','people','archive'];
const legacyPeople={harry:'harry',marion:'marion',marryon:'marion',niels:'niels',yvonne:'yvonne'};
const legacyStories={funen:'barndom',seven:'syv',olsson:'olsson',households:'to-hjem',anna1771:'anna1771',klareboderne:'klareboderne',
  ringkobing:'soendag',witnesses:'faddere',harry1994:'harry',daurehoej:'navnet',portrait:'portraet'};
function activate(v,setFocus=false){
  if(v!=='tree'&&document.body.classList.contains('wide'))byId('screen').click();
  view=v;
  for(const section of all('.view'))section.hidden=section.id!==v;
  for(const a of all('[data-nav]')){
    if(a.dataset.nav===v)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
  }
  if(v!=='tree'&&!initialized.has(v)){render[v]();initialized.add(v);}
  if(setFocus){const h=byId(v).querySelector('h1');h.tabIndex=-1;h.focus({preventScroll:true});}
  if(v==='tree'&&fitted)fit();
}
function snapshot(){
  return {view,current,sidebar:showPanel(),profile:tab,opened:[...expanded],extra,side,
          camera:{...camera},fitted,scroll:byId(view).scrollTop,body:body.scrollTop};
}
function remember(){
  if(!graph)return;
  history.replaceState(snapshot(),'');
}
function setRoute(hash,replace=false){
  const method=replace||location.hash==='#'+hash?'replaceState':'pushState';
  history[method](snapshot(),'','#'+hash);
}
function visit(v,record=true){
  if(record)remember();closeDialogs();activate(v,true);
  if(record)setRoute(v);
}
function hashVisit(){
  const raw=location.hash.slice(1);
  const k=legacyPeople[raw]||raw.replace(/^(p-|line-)/,'');
  if(Object.hasOwn(P,k))choose(k,{record:false});
  else if(chapters.has(legacyStories[raw]||raw.replace(/^historie-/,''))){
    activate('stories');openStory(legacyStories[raw]||raw.replace(/^historie-/,''));
  }
  else if(raw.startsWith('doc-')||raw.startsWith('kilde-')){activate('archive');showSource(raw.replace(/^(doc-|kilde-)/,''));}
  else activate(views.includes(raw)?raw:'tree');
}
window.addEventListener('popstate',e=>{
  closeDialogs();
  const st=e.state;
  if(!st?.opened){hashVisit();return;}
  expanded=new Set(st.opened);side=st.side;current=st.current;extra=st.extra;
  fitted=st.fitted;camera=st.camera;draw();activate(st.view);
  if(st.sidebar)showProfile(current,st.profile);else closeProfile();
  byId(view).scrollTop=st.scroll;body.scrollTop=st.body;
  if(fitted)fit();else apply();
});
document.addEventListener('click',e=>{
  const btn=e.target.closest('button,a');
  if(!btn||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  const d=btn.dataset;
  if(d.nav||d.home!==undefined){e.preventDefault();visit(d.nav||'tree');return;}
  if('close' in d||'back' in d){btn.closest('dialog').close();return;}
  if(d.p){choose(d.p,{focus:!e.detail||!btn.closest('#world'),fromTree:!!btn.closest('#world')});return;}
  if(d.q){showSource(d.q);return;}
  if(d.story){if(viewer.open)viewer.close();openStory(d.story);return;}
  if(d.grow){toggle(d.grow);if(!e.detail)world.querySelector('button[data-grow="'+d.grow+'"]')?.focus({preventScroll:true});return;}
  if(d.tab||d.ptab){setProfileTab(d.tab||d.ptab,true);return;}
  if('centre' in d){preSheet=null;if(mobile.matches)closeProfile();centerOn(current,1);focusCard(current);return;}
  if(d.file){download(d.file,btn);return;}
  if(d.filter||d.clear||d.results){
    const type=d.filter||d.clear||d.results;
    filters[type]=d.val||'all';
    if(d.results||d.clear)byId(inputs[type]).value=d.results?byId('query').value:'';
    if(d.results){visit(type);byId(type).scrollTop=0;}
    render[type]();
    if(d.filter)byId(type).querySelector('[aria-pressed="true"]')?.focus({preventScroll:true});
  }
});
document.addEventListener('keydown',e=>{
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();search();return;}
  if(e.key==='Escape'&&!document.querySelector('dialog[open]')&&view==='tree'){
    if(document.body.classList.contains('wide'))byId('screen').click();
    else if(showPanel()){closeProfile(true);setRoute('tree',true);}
  }
});
if(!navigator.platform.includes('Mac'))byId('find').querySelector('kbd').textContent='Ctrl K';
draw();
if(!mobile.matches)showProfile('harry');
fit();hashVisit();remember();
})();
