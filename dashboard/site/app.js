{
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>Number(n).toLocaleString('es-CO');
const dec=(v,n=2)=>v==null?'—':Number(v).toFixed(n).replace('.',',');
const K=m=>{m=Math.round(m);return `K${Math.floor(m/1000)}+${String(m%1000).padStart(3,'0')}`};
const norm=s=>String(s??'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const ESP=['Redes húmedas','Redes secas','Urbanismo','Pavimentos'];
const ESPC={'Redes húmedas':'#1F3864','Redes secas':'#2747C9','Urbanismo':'#8fa4d8','Pavimentos':'#0b1020'};
const SEVC={Alta:'#0b1020',Media:'#2747C9',Baja:'#9fb3ea'};
const ESTN={PRY:'Proyectada',EXM:'Existente – mantener',EXI:'Existente – intervenir',EXS:'Existente – sin acción',SE:'Sin estado en modelo',SUP:'Pavimento / espacio público'};
const ORIN={DD:'Diseño vs diseño',PE:'Proyectada vs existente',IE:'Intervenida vs existente',CE:'Condición existente',SB:'Red bajo pavimento / EP',NC:'No concluyente (sin estado)'};
const COS={O:'Occidental',R:'Oriental'};
const DIAS=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado'];
let D,P=[],Z=[],G,PR={acts:[]},A=[],UES={},atlasRows={},sel=null,selAct=null,dom=[18940,23040],colorBy='sev',showAp=false,tPage=0,aPage=0,oN=24,FP=[],FA=[],Q='';
const F={ue:'',cal:'',esp:new Set(),sev:new Set(),est:'',ori:'',cos:''};

Promise.all([fetch('data/wf6.json').then(r=>r.json()),fetch('data/programacion.json').then(r=>r.json()).catch(()=>({acts:[]})),fetch('data/planta.json').then(r=>r.json())]).then(([d,pr,pl])=>{
  D=d;PR=pr;G=d.geo;const c=d.cols;
  P=d.pts.map(a=>{const o={};c.forEach((k,i)=>o[k]=a[i]);o.esps=[...new Set([o.esp1,o.esp2])];o.gas=o.red1==='Gas natural'||o.red2==='Gas natural';o.ex=/^EX/.test(o.est1)||/^EX/.test(o.est2);
    o.s=norm([o.id,o.entre,o.calle,o.pila,o.red1,o.red2,o.emp1,o.emp2,o.el1,o.el2,o.m1,o.m2,o.esp1,o.esp2,o.zona,o.clas,o.test,o.choque,o.at13,COS[o.cos],K(o.st),'ue '+o.ue].join(' '));return o});
  P.forEach(p=>{atlasRows[p.atlas]=Math.max(atlasRows[p.atlas]||0,Math.floor(p.idx/D.atlas.n)+1)});
  Z=d.zonas.map(a=>({id:a[0],ue:a[1],st:a[2],cos:a[3],entre:a[4],pila:a[5],n:a[6],alta:a[7],prof:a[10],emp:a[11],ids:a[12]}));
  G.ues.forEach(u=>UES[u.ue]=u);
  A=(PR.acts||[]).map((a,i)=>{a.i=i;a.s=norm([a.act,a.cuadrilla,a.resp,a.ref,a.esp,a.costado,a.dia,a.obs,'ue '+a.ue,K(a.ini),K(a.fin)].join(' '));a.pts=P.filter(p=>p.ue==a.ue&&p.st>=a.ini-10&&p.st<=a.fin+10&&(!/^(Occ|Ori)/.test(a.costado)||COS[p.cos]===a.costado));return a});
  prepPlan(pl);setup();layUI();LON.forEach(loadNet);route();
}).catch(e=>{document.querySelector('main').innerHTML='<div class="empty">No se pudieron cargar los datos ('+esc(e.message)+').</div>'});

function photo(el,p){if(!el||!p)return;const n=D.atlas.n,rows=atlasRows[p.atlas],c=p.idx%n,r=Math.floor(p.idx/n);
  el.style.backgroundImage=`url("img/${p.atlas}")`;el.style.backgroundSize=`${n*100}% ${rows*100}%`;el.style.backgroundPosition=`${c/(n-1)*100}% ${rows>1?r/(rows-1)*100:0}%`}
function setup(){
  $('#fUE').innerHTML='<option value="">Todas (11 UE)</option>'+G.ues.slice().sort((a,b)=>a.ini-b.ini).map(u=>`<option value="${u.ue}">UE ${u.brt}/${u.ue} · ${esc(u.desc)}</option>`).join('');
  const cals=[...new Set(P.map(p=>p.entre).filter(Boolean))].map(c=>[c,Math.min(...P.filter(p=>p.entre===c).map(p=>p.st))]).sort((a,b)=>a[1]-b[1]);
  $('#fCal').innerHTML='<option value="">Todas</option>'+cals.map(([c])=>`<option>${esc(c)}</option>`).join('');
  $('#fOri').innerHTML='<option value="">Todos</option>'+Object.entries(ORIN).map(([k,v])=>`<option value="${k}">${v}</option>`).join('');
  $('#fEsp').innerHTML=ESP.map(e=>`<button class="chip" data-e="${e}"><i style="background:${ESPC[e]}"></i>${e}</button>`).join('');
  $('#fSev').innerHTML=['Alta','Media','Baja'].map(s=>`<button class="chip" data-s="${s}"><i style="background:${SEVC[s]}"></i>${s}</button>`).join('');
  $('#fEsp').onclick=e=>{const b=e.target.closest('[data-e]');if(!b)return;tog(F.esp,b.dataset.e);b.classList.toggle('on');change()};
  $('#fSev').onclick=e=>{const b=e.target.closest('[data-s]');if(!b)return;tog(F.sev,b.dataset.s);b.classList.toggle('on');change()};
  $('#fUE').onchange=e=>{F.ue=e.target.value;F.cal='';$('#fCal').value='';fitDom();change()};
  $('#fCal').onchange=e=>{F.cal=e.target.value;fitDom();change()};
  $('#fEst').onchange=e=>{F.est=e.target.value;change()};$('#fOri').onchange=e=>{F.ori=e.target.value;change()};$('#fCos').onchange=e=>{F.cos=e.target.value;change()};
  let qt;$('#q').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{Q=norm(e.target.value.trim());const ex=P.find(p=>norm(p.id)===Q);if(ex){sel=ex;dom=[ex.st-70,ex.st+70]}else if(Q)fitQ();change()},180)};
  $('#fReset').onclick=()=>{Object.assign(F,{ue:'',cal:'',est:'',ori:'',cos:''});F.esp.clear();F.sev.clear();Q='';$('#q').value='';
    ['#fUE','#fCal','#fEst','#fOri','#fCos'].forEach(s=>$(s).value='');document.querySelectorAll('.filters .chip.on').forEach(c=>c.classList.remove('on'));dom=[18940,23040];change()};
  $('#fTog').onclick=e=>{const f=$('.filters');f.classList.toggle('open');e.target.setAttribute('aria-expanded',f.classList.contains('open'))};
  $('#cSev').onclick=()=>{colorBy='sev';$('#cSev').classList.add('on');$('#cEsp').classList.remove('on');draw()};
  $('#cEsp').onclick=()=>{colorBy='esp';$('#cEsp').classList.add('on');$('#cSev').classList.remove('on');draw()};
  $('#cAp').onclick=e=>{showAp=!showAp;e.target.classList.toggle('on',showAp);draw()};
  $('#zIn').onclick=()=>zoom(.6);$('#zOut').onclick=()=>zoom(1/.6);$('#zAll').onclick=()=>{dom=[18940,23040];draw()};
  $('#lb').onclick=()=>$('#lb').classList.remove('on');document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#lb').classList.remove('on')});
  const m=D.meta;$('#fuente').innerHTML=`<b>Fuente:</b> ${esc(m.modelo)} · ${fmt(m.choques_total)} choques analizados, ${fmt(m.choques_reales)} reales agrupados en ${fmt(P.length)} puntos · UE, abscisas, pilas y calles del plano base WF6 · programación: ${PR.ejemplo?'ejemplo para el piloto':'enviada por obra'}.`;
  canvas();addEventListener('hashchange',route);
}
function tog(s,v){s.has(v)?s.delete(v):s.add(v)}
function tab(){const h=location.hash.slice(1);return h==='programacion'?'obra':['interferencias','apiques','obra'].includes(h)?h:'interferencias'}
function route(){const t=tab();document.body.classList.toggle('obra',t==='obra');
  [['interferencias','#tInterferencias'],['apiques','#tApiques'],['obra','#tObra']].forEach(([k,s])=>$(s).classList.toggle('hide',k!==t));
  document.querySelectorAll('.tabs a').forEach(a=>a.classList.toggle('on',a.dataset.t===t));render()}
function passP(p){if(F.ue&&p.ue!=F.ue)return false;if(F.cal&&p.entre!==F.cal)return false;
  if(F.esp.size&&!p.esps.some(e=>F.esp.has(e)))return false;if(F.sev.size&&!F.sev.has(p.sev))return false;
  if(F.est==='PRY'&&!(p.est1==='PRY'||p.est2==='PRY'))return false;if(F.est==='EX'&&!p.ex)return false;if(F.est==='SE'&&!(p.est1==='SE'||p.est2==='SE'))return false;
  if(F.ori&&p.ori!==F.ori)return false;if(F.cos&&p.cos!==F.cos)return false;if(Q&&!p.s.includes(Q))return false;return true}
function passA(a){if(F.ue&&a.ue!=F.ue)return false;if(F.esp.size&&!F.esp.has(a.esp))return false;if(F.cos&&!(a.costado===COS[F.cos]||!/^(Occ|Ori)/.test(a.costado)))return false;
  if(F.cal&&!a.pts.some(p=>p.entre===F.cal))return false;if(Q&&!a.s.includes(Q))return false;return true}
function change(){tPage=0;aPage=0;oN=24;render()}
function render(){if(!D)return;FP=P.filter(passP);FA=A.filter(passA);if(sel&&!FP.includes(sel))sel=null;
  const zs=new Set(FP.map(p=>p.zona).filter(Boolean));$('#nI').textContent=fmt(FP.length);$('#nP').textContent=FA.length;$('#nA').textContent=zs.size;
  const t=tab();if(t==='interferencias'){kpis();draw();ficha();charts();tabla()}else if(t==='apiques')apiq();else{PO.dom=obraDom();renderObra();cal()}}
function fitDom(){if(F.ue&&!F.cal){const u=UES[F.ue];dom=[u.ini-25,u.fin+25];return}
  const s=P.filter(p=>(!F.ue||p.ue==F.ue)&&(!F.cal||p.entre===F.cal)).map(p=>p.st);if(s.length)dom=[Math.min(...s)-40,Math.max(...s)+40]}
function fitQ(){const s=P.filter(p=>p.s.includes(Q)).map(p=>p.st);if(s.length&&s.length<1500)dom=[Math.min(...s)-40,Math.max(...s)+40]}

function kpis(){const n=FP.length,a=FP.filter(p=>p.sev==='Alta').length,dd=FP.filter(p=>p.ori==='DD').length,de=FP.filter(p=>p.ori==='PE'||p.ori==='IE').length,g=FP.filter(p=>p.gas).length;
  const zs=new Set(FP.map(p=>p.zona).filter(Boolean)),za=Z.filter(z=>zs.has(z.id)&&z.alta>0).length;
  $('#kpis').innerHTML=[['Puntos de interferencia',n,F.ue?`UE ${UES[F.ue].brt}/${F.ue}`:'frente completo','#2747C9'],['Severidad alta',a,`${n?Math.round(a/n*100):0} % del total`,'#0b1020'],
   ['Diseño vs diseño',dd,'se resuelve en diseño','#1F3864'],['Diseño vs existente',de,'confirmar con apique','#1F3864'],['Con red de gas',g,'excavación manual','#0b1020'],['Zonas de apique',zs.size,`${za} prioridad alta · 0 % ejecutado`,'#2747C9']]
   .map(([l,v,s,c])=>`<div class="dk"><small>${l}</small><b>${fmt(v)}</b><span>${esc(s)}</span></div>`).join('')}


/* ---------- capas del federado ---------- */
const NET=[['acu','Acueducto','#1565C0'],['alc','Alcantarillado','#2E7D32'],['ene','Energía ENEL','#C62828'],['gas','Gas natural','#E0A100'],['etb','ETB','#6A1B9A'],['mov','Movistar','#00838F'],['tig','Tigo','#AD1457'],['sem','Semaforización','#EF6C00'],['los','Modulación de losas','#8d97a8']];
const NST=[['p','Proyectada',''],['e','Existente','t'],['r','A retirar / trasladar','d'],['o','Sin estado en la capa','t']];
const BASE=[['base','Manzanas y predios','#b9c6e6'],['via','Bordes de vía','#9eaed3'],['viad','Viaducto y pilas','#1F3864'],['ue','Unidades de ejecución','#2747C9'],['txt','Nomenclatura vial','#3a4a6e'],['abs','Abscisas','#2747C9'],['int','Puntos de interferencia','#0b1020']];
let LON,SON,BON,NP={},NL={};
(()=>{let st=null;try{st=JSON.parse(localStorage.getItem('wf6capas')||'null')}catch(e){}
  LON=new Set(st?.l||['acu','alc','ene','gas','etb','mov','tig']);SON=new Set(st?.s||['p','e','r','o']);BON=new Set(st?.b||BASE.map(b=>b[0]))})();
function saveLay(){try{localStorage.setItem('wf6capas',JSON.stringify({l:[...LON],s:[...SON],b:[...BON]}))}catch(e){}}
function loadNet(k){if(NP[k]||NL[k])return;NL[k]=1;layUI();fetch(`data/redes/${k}.json`).then(r=>r.json()).then(j=>{const o={};for(const s in j){const p=new Path2D();j[s].forEach(a=>{let x=0,y=0;for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];i?p.lineTo(x/10,y/10):p.moveTo(x/10,y/10)}});o[s]=p}NP[k]=o;NL[k]=0;layUI();draw()}).catch(()=>{NL[k]=0;layUI()})}
function layUI(){const el=$('#lay');if(!el)return;
  const nOn=LON.size;el.innerHTML=`<button class="ly lyx laytog" data-t="1">Capas · ${nOn} redes ${el.classList.contains('open')?'▴':'▾'}</button><span class="lt">Redes</span><div class="lr">${NET.map(([k,l,c])=>`<button class="ly ${LON.has(k)?'on':''} ${NL[k]?'busy':''}" data-l="${k}" style="--c:${c}"><s></s>${l}</button>`).join('')}<button class="ly lyx" data-all="1">Todas</button><button class="ly lyx" data-all="0">Ninguna</button></div>
  <span class="lt">Estado</span><div class="lr">${NST.map(([k,l,t])=>`<button class="ly ${SON.has(k)?'on':''}" data-s="${k}" style="--c:#3b4560"><s class="${t}"></s>${l}</button>`).join('')}</div>
  <span class="lt">Base</span><div class="lr">${BASE.map(([k,l,c])=>`<button class="ly ${BON.has(k)?'on':''}" data-b="${k}" style="--c:${c}"><s></s>${l}</button>`).join('')}</div>`;
  el.onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
    if(d.t){el.classList.toggle('open');layUI();return}if(d.l){tog(LON,d.l)}else if(d.s){tog(SON,d.s)}else if(d.b){tog(BON,d.b)}else if(d.all){LON=new Set(d.all==='1'?NET.map(n=>n[0]):[])}
    LON.forEach(loadNet);saveLay();layUI();draw()}}
function drawNets(c,lw){NET.forEach(([k,,col])=>{if(!LON.has(k)||!NP[k])return;const o=NP[k];
  [['e',.9,.7,null],['o',.8,.55,null],['r',1.1,.85,[6,4]],['p',1.5,1,null]].forEach(([s,w,a,da])=>{if(!SON.has(s)||!o[s])return;c.globalAlpha=a;c.strokeStyle=col;c.lineWidth=lw(PI.V.k>3?w*1.3:w);c.setLineDash(da?da.map(lw):[]);c.stroke(o[s])});c.globalAlpha=1;c.setLineDash([])})}
/* ---------- planta (geometría real del plano base, escala uniforme) — componente reutilizable ---------- */
let PL=null,PATH={},CUR=null;const PLANS={};
const BASE_CLEAN=new Set(['base','via','viad','ue','txt','abs']);
function prepPlan(pl){PL=pl;const mk=a=>{const p=new Path2D();a.forEach(f=>{for(let i=0;i<f.length;i+=2)i?p.lineTo(f[i]/10,f[i+1]/10):p.moveTo(f[i]/10,f[i+1]/10)});return p};
  Object.keys(pl.L).forEach(k=>PATH[k]=mk(pl.L[k]));
  PATH.ue=pl.ues.map(u=>{const p=new Path2D();for(let i=0;i<u.p.length;i+=2)i?p.lineTo(u.p[i]/10,u.p[i+1]/10):p.moveTo(u.p[i]/10,u.p[i+1]/10);p.closePath();return{ue:u.ue,p}});
  const [ax,ay]=pl.A0,[dx,dy]=pl.d,[nx,ny]=pl.n,ox=D.geo.origin[0],oy=D.geo.origin[1];
  P.forEach(p=>{const X=p.x+ox-ax,Y=p.y+oy-ay;p.u=X*dx+Y*dy;p.v=X*nx+Y*ny});
  const zc=new Map();P.forEach(p=>{if(p.zona){if(!zc.has(p.zona))zc.set(p.zona,[]);zc.get(p.zona).push(p)}});
  Z.forEach(z=>{const ps=zc.get(z.id);if(ps){z.u=ps.reduce((s,p)=>s+p.u,0)/ps.length;z.v=ps.reduce((s,p)=>s+p.v,0)/ps.length}})}
function interp(t,x,i,j){let a=0,b=t.length-1;if(x<=t[0][i])return t[0][j];if(x>=t[b][i])return t[b][j];while(b-a>1){const m=(a+b)>>1;t[m][i]<=x?a=m:b=m}const f=(x-t[a][i])/(t[b][i]-t[a][i]);return t[a][j]+f*(t[b][j]-t[a][j])}
const st2u=s=>interp(PL.ax,s,0,1),st2v=s=>interp(PL.ax,s,0,2),u2st=u=>interp(PL.ax,u,1,0);
function stOff(s,o){const e=2,u1=st2u(s-e),v1=st2v(s-e),u2=st2u(s+e),v2=st2v(s+e),L=Math.hypot(u2-u1,v2-v1)||1;return[st2u(s)-(v2-v1)/L*o,st2v(s)+(u2-u1)/L*o]}
const KMAX=40;
function SX(u,v){const V=CUR.V;return CUR.W0/2+V.k*(V.c*(u-V.cx)+V.s*(v-V.cy))}function SY(u,v){const V=CUR.V;return CUR.H0/2-V.k*(-V.s*(u-V.cx)+V.c*(v-V.cy))}
function W2(mx,my){const V=CUR.V,a=(mx-CUR.W0/2)/V.k,b=-(my-CUR.H0/2)/V.k;return[V.cx+a*V.c-b*V.s,V.cy+a*V.s+b*V.c]}
function fitView(M){const V=M.V,a=Math.max(18900,M.dom[0]),b=Math.min(23090,M.dom[1]);const r=b-a<1600?Math.atan2(st2v(b)-st2v(a),st2u(b)-st2u(a)):0;V.r=r;V.c=Math.cos(r);V.s=Math.sin(r);
  const pts=[];for(let s=a;s<=b;s+=10)pts.push([st2u(s),st2v(s)]);(M.fitPts?M.fitPts(a,b):[]).forEach(p=>pts.push(p));
  let A0=1e9,A1=-1e9,B0=1e9,B1=-1e9;pts.forEach(([u,v])=>{const x=u*V.c+v*V.s,y=-u*V.s+v*V.c;A0=Math.min(A0,x);A1=Math.max(A1,x);B0=Math.min(B0,y);B1=Math.max(B1,y)});
  B0-=25;B1+=25;V.k=Math.min((M.W0-60)/Math.max(30,A1-A0),(M.H0-80)/Math.max(50,B1-B0),KMAX);const mx=(A0+A1)/2,my=(B0+B1)/2;V.cx=mx*V.c-my*V.s;V.cy=mx*V.s+my*V.c;M.vDom=M.dom}
function syncDom(M){CUR=M;const l=W2(0,M.H0/2),r=W2(M.W0,M.H0/2);M.dom=[u2st(Math.min(l[0],r[0])),u2st(Math.max(l[0],r[0]))];M.vDom=M.dom;if(M===PI)dom=M.dom}
function mkPlan(id,o){const M=Object.assign({id,V:{cx:0,cy:0,k:.25,r:0,c:1,s:0},dom:[18940,23040],vDom:null,W0:0,H0:0},o);M.cv=$(o.cv);M.tipEl=$(o.tip);PLANS[id]=M;
  const cv=M.cv;new ResizeObserver(()=>drawPlan(M)).observe(cv.parentElement);let drag=null,pin=null;
  cv.addEventListener('wheel',e=>{e.preventDefault();const r=cv.getBoundingClientRect();zoomP(M,e.deltaY>0?1.2:1/1.2,e.clientX-r.left,e.clientY-r.top)},{passive:false});
  cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,cx:M.V.cx,cy:M.V.cy,m:false};cv.setPointerCapture(e.pointerId);cv.style.cursor='grabbing'});
  cv.addEventListener('pointermove',e=>{const r=cv.getBoundingClientRect(),t=M.tipEl,V=M.V;
    if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)>3)drag.m=true;if(drag.m){const a=-dx/V.k,b=dy/V.k;V.cx=drag.cx+a*V.c-b*V.s;V.cy=drag.cy+a*V.s+b*V.c;syncDom(M);drawPlan(M)}return}
    CUR=M;const h=M.hover?M.hover(e.clientX-r.left,e.clientY-r.top):null;cv.style.cursor=h?'pointer':'grab';if(h){t.style.display='block';t.textContent=h;t.style.left=Math.min(e.clientX-r.left+14,r.width-t.offsetWidth-6)+'px';t.style.top=Math.max(e.clientY-r.top-36,4)+'px'}else t.style.display='none'});
  cv.addEventListener('pointerup',e=>{const r=cv.getBoundingClientRect();cv.style.cursor='grab';if(drag&&!drag.m&&M.click){CUR=M;M.click(e.clientX-r.left,e.clientY-r.top)}drag=null});
  cv.addEventListener('pointerleave',()=>M.tipEl.style.display='none');
  cv.addEventListener('touchstart',e=>{if(e.touches.length===2){const[a,b]=e.touches;pin=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);drag=null}},{passive:true});
  cv.addEventListener('touchmove',e=>{if(pin&&e.touches.length===2){e.preventDefault();const[a,b]=e.touches,d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY),r=cv.getBoundingClientRect();zoomP(M,pin/d,(a.clientX+b.clientX)/2-r.left,(a.clientY+b.clientY)/2-r.top);pin=d}},{passive:false});
  cv.addEventListener('touchend',()=>pin=null);return M}
function zoomP(M,f,mx,my){CUR=M;if(mx==null){mx=M.W0/2;my=M.H0/2}const [u,v]=W2(mx,my);M.V.k=Math.max(M.W0/4700,Math.min(KMAX,M.V.k/f));const [u2,v2]=W2(mx,my);M.V.cx+=u-u2;M.V.cy+=v-v2;syncDom(M);drawPlan(M)}
function zoom(f,mx,my){zoomP(PI,f,mx,my)}
function col(p){return colorBy==='sev'?SEVC[p.sev]:ESPC[p.esps.find(e=>!F.esp.size||F.esp.has(e))||p.esp1]}
function nice(m){const e=Math.pow(10,Math.floor(Math.log10(m))),f=m/e;return(f>=5?5:f>=2?2:1)*e}
function draw(){drawPlan(PI)}
function drawPlan(M){if(!M||!D||!PL||M.tab!==tab())return;if(M===PI)M.dom=dom;const cv=M.cv,r=cv.parentElement.getBoundingClientRect(),dpr=devicePixelRatio||1,W=r.width,H=r.height;if(!W||!H)return;
  if(cv.width!==Math.round(W*dpr)||cv.height!==Math.round(H*dpr)){cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr)}
  const resized=W!==M.W0||H!==M.H0;M.W0=W;M.H0=H;if(M.vDom!==M.dom||resized)fitView(M);CUR=M;const V=M.V,k=V.k,BS=M.layers?M.layers():BASE_CLEAN;
  const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);c.fillStyle='#f8faff';c.fillRect(0,0,W,H);
  if(M.domEl)$(M.domEl).textContent=`${K(Math.max(M.dom[0],18960))} – ${K(Math.min(M.dom[1],23016))} · escala 1:${fmt(nice(3779/k))} aprox.`;
  if(M.legEl&&M.legend)$(M.legEl).innerHTML=M.legend();
  c.save();c.setTransform(dpr*k*V.c,dpr*k*V.s,dpr*k*V.s,-dpr*k*V.c,dpr*(W/2-k*(V.c*V.cx+V.s*V.cy)),dpr*(H/2-k*(V.s*V.cx-V.c*V.cy)));c.lineJoin='round';c.lineCap='round';
  const lw=px=>px/k,fue=M.ue?M.ue():F.ue;
  if(BS.has('base')){c.fillStyle='#e8eefb';c.fill(PATH.man);c.strokeStyle='#c4d0ec';c.lineWidth=lw(.8);c.stroke(PATH.man);if(k>.9){c.strokeStyle='#d7dff2';c.lineWidth=lw(.6);c.stroke(PATH.lot)}c.fillStyle='rgba(39,71,201,.05)';c.fill(PATH.lim)}
  if(BS.has('ue'))PATH.ue.forEach(u=>{if(fue&&u.ue==fue){c.fillStyle='rgba(39,71,201,.10)';c.fill(u.p)}});
  if(BS.has('via')){c.strokeStyle='#9eaed3';c.lineWidth=lw(k>2?1.1:.9);c.stroke(PATH.via)}
  if(BS.has('viad')&&k>1.2){c.strokeStyle='#7b89a8';c.lineWidth=lw(.7);c.stroke(PATH.est);c.strokeStyle='#a9b5cf';c.lineWidth=lw(.6);c.setLineDash([lw(6),lw(4)]);c.stroke(PATH.pej);c.setLineDash([])}
  if(M.nets)drawNets(c,lw);
  if(BS.has('ue'))PATH.ue.forEach(u=>{const on=fue&&u.ue==fue;c.strokeStyle=on?'#2747C9':'#8fa4d8';c.lineWidth=lw(on?1.8:1);c.setLineDash(on?[]:[lw(7),lw(5)]);c.stroke(u.p)});c.setLineDash([]);
  if(BS.has('viad')){c.strokeStyle='#1F3864';c.lineWidth=lw(1.4);c.stroke(PATH.tren)}
  c.strokeStyle='#2747C9';c.lineWidth=lw(1);c.setLineDash([lw(14),lw(5),lw(2),lw(5)]);c.stroke(PATH.eje);c.setLineDash([]);
  c.restore();
  const inV=(x,y,m=20)=>x>-m&&x<W+m&&y>-m&&y<H+m;
  const boxes=[];const free=(x0,y0,x1,y1)=>{if(boxes.some(b=>x0<b[2]&&x1>b[0]&&y0<b[3]&&y1>b[1]))return false;boxes.push([x0,y0,x1,y1]);return true};
  const lab=(t,x,y,rot,font,colr)=>{c.font=font;const w=c.measureText(t).width;if(w>W*.5)return;const hw=w/2+3;const cs=Math.abs(Math.cos(rot)),sn=Math.abs(Math.sin(rot)),bx=hw*cs+7*sn,by=hw*sn+7*cs;if(!free(x-bx,y-by,x+bx,y+by))return;c.save();c.translate(x,y);c.rotate(rot);c.fillStyle='rgba(248,250,255,.85)';c.fillRect(-w/2-3,-7,w+6,14);c.fillStyle=colr;c.textAlign='center';c.textBaseline='middle';c.fillText(t,0,.5);c.restore()};
  const stp=k>3?25:k>.9?100:k>.35?500:1000;
  if(BS.has('abs'))for(let s=Math.ceil(Math.max(18960,M.dom[0]-50)/stp)*stp;s<=Math.min(23016,M.dom[1]+50);s+=stp){const u=st2u(s),v=st2v(s),x=SX(u,v),y=SY(u,v);if(!inV(x,y))continue;
    const x2=SX(st2u(s+5),st2v(s+5)),y2=SY(st2u(s+5),st2v(s+5)),L=Math.hypot(x2-x,y2-y)||1,tx=(x2-x)/L,ty=(y2-y)/L,nx=ty,ny=-tx;
    c.strokeStyle='#2747C9';c.lineWidth=1.2;c.beginPath();c.moveTo(x-nx*6,y-ny*6);c.lineTo(x+nx*6,y+ny*6);c.stroke();
    let an=Math.atan2(ty,tx);if(an>Math.PI/2)an-=Math.PI;if(an<-Math.PI/2)an+=Math.PI;lab(K(s),x+nx*16,y+ny*16,an,'600 10px Inter','#2747C9')}
  if(BS.has('viad')&&k>.7){c.font='500 10px Inter';c.textAlign='center';PL.pil.forEach(([n,u,v])=>{const x=SX(u,v),y=SY(u,v);if(!inV(x,y))return;c.fillStyle='#1F3864';const s=Math.max(3,Math.min(8,k*2));c.fillRect(x-s/2,y-s/2,s,s);if(k>1.4){c.fillStyle='#5b6680';c.fillText(n,x,y-s/2-4)}})}
  c.textBaseline='alphabetic';
  if(BS.has('ue'))G.ues.forEach(u=>{let x1=SX(st2u(u.ini),st2v(u.ini)),x2=SX(st2u(u.fin),st2v(u.fin));if(x1>x2)[x1,x2]=[x2,x1];if(x2<0||x1>W)return;const xm=(Math.max(x1,0)+Math.min(x2,W))/2,vw=Math.min(x2,W)-Math.max(x1,0);if(vw<40)return;
    const t=vw>140?`UE ${u.brt}/${u.ue}`:`UE ${u.ue}`;c.font='600 11.5px Inter';const w=c.measureText(t).width+16,on=fue==u.ue;
    c.fillStyle=on?'#2747C9':'rgba(255,255,255,.92)';c.strokeStyle=on?'#2747C9':'#c9d4ee';c.lineWidth=1;c.beginPath();c.roundRect(xm-w/2,8,w,20,10);c.fill();c.stroke();c.fillStyle=on?'#fff':'#1F3864';c.textAlign='center';c.fillText(t,xm,22);boxes.push([xm-w/2,8,xm+w/2,28])});
  // capa propia de cada plano (va antes de los textos para que estos no la tapen, y reserva sus rótulos)
  if(M.overlay)M.overlay(c,W,H,inV,lab,boxes);
  const tr=t=>t.replace(/^AVENIDA /,'Av. ').replace(/^CALLE /,'Calle ').replace(/^CARRERA /,'Carrera ').replace(/^DIAGONAL /,'Diagonal ').replace(/^TRANSVERSAL /,'Transversal ');
  if(BS.has('txt'))PL.tx.forEach(([kd,t,u,v,rd])=>{if(kd==='abs')return;if(kd==='hito'&&k<.8)return;const x=SX(u,v),y=SY(u,v);if(!inV(x,y,-10))return;let an=-(rd*Math.PI/180-V.r);while(an>Math.PI/2)an-=Math.PI;while(an<-Math.PI/2)an+=Math.PI;
    lab(kd==='calle'?tr(t):t,x,y,an,kd==='calle'?'600 10.5px Inter':'italic 500 10px Inter',kd==='calle'?'#3a4a6e':'#7a8699')});
  if(M.top)M.top(c,W,H,inV);
  const [nu,nv]=PL.north,ang=-(Math.atan2(nv,nu)-V.r),Nx=W-46,Ny=H-40;c.save();c.translate(Nx,Ny);c.fillStyle='rgba(255,255,255,.9)';c.strokeStyle='#c9d4ee';c.lineWidth=1;c.beginPath();c.arc(0,0,16,0,7);c.fill();c.stroke();c.rotate(ang+Math.PI/2);c.fillStyle='#1F3864';c.beginPath();c.moveTo(0,-12);c.lineTo(5,5);c.lineTo(0,2);c.lineTo(-5,5);c.closePath();c.fill();c.restore();
  c.fillStyle='#1F3864';c.font='700 10px Inter';c.textAlign='center';c.fillText('N',Nx+Math.cos(ang)*25,Ny+Math.sin(ang)*25+3.5);
  const bm=nice(110/k),bw=bm*k,bx=16,by=H-18;c.fillStyle='rgba(255,255,255,.9)';c.fillRect(bx-6,by-17,bw+52,26);c.fillStyle='#1F3864';c.fillRect(bx,by-3,bw/2,4);c.strokeStyle='#1F3864';c.lineWidth=1;c.strokeRect(bx,by-3,bw,4);c.font='500 10px Inter';c.textAlign='left';c.fillText(`${fmt(bm)} m`,bx+bw+6,by+2);c.fillText('0',bx-1,by-6);
  c.font='600 9.5px Inter';c.fillStyle='#8a96ad';c.textAlign='left';c.fillText('COSTADO OCCIDENTAL',12,46);c.fillText('COSTADO ORIENTAL',12,H-46)}
/* --- plano de interferencias --- */
let PI;
function canvas(){
  PI=mkPlan('int',{cv:'#plan',tip:'#tip',tab:'interferencias',domEl:'#dom',legEl:'#leg',nets:true,layers:()=>BON,
    legend:()=>(colorBy==='sev'?Object.entries(SEVC):Object.entries(ESPC)).map(([a,b])=>`<span><i style="background:${b}"></i>${a}</span>`).join('')+(showAp?'<span><i style="background:none;border:1.5px solid #2747C9"></i>Zona de apique</span>':''),
    fitPts:(a,b)=>FP.filter(p=>p.st>=a&&p.st<=b&&Math.abs(p.off)<120).map(p=>[p.u,p.v]),
    overlay:(c,W,H,inV)=>{const k=PI.V.k;
      if(showAp){const zs=new Set(FP.map(p=>p.zona));Z.forEach(z=>{if(!zs.has(z.id)||z.u==null)return;const x=SX(z.u,z.v),y=SY(z.u,z.v);if(!inV(x,y))return;c.strokeStyle='#2747C9';c.lineWidth=1.2;c.setLineDash([3,2]);c.beginPath();c.arc(x,y,Math.max(7,8*k),0,7);c.stroke();c.setLineDash([])})}},
    top:(c,W,H,inV)=>{const k=PI.V.k;const S=new Set(FP);if(BON.has('int')){c.fillStyle='#cdd5e4';P.forEach(p=>{if(S.has(p))return;const x=SX(p.u,p.v),y=SY(p.u,p.v);if(inV(x,y,4))c.fillRect(x-1.2,y-1.2,2.4,2.4)});
      const rr=k>2.5?5:k>1?4.2:3.2;c.lineWidth=1;c.strokeStyle='#fff';FP.forEach(p=>{const x=SX(p.u,p.v),y=SY(p.u,p.v);if(!inV(x,y,6))return;c.fillStyle=col(p);c.beginPath();c.arc(x,y,rr,0,7);c.fill();if(k>1)c.stroke()})}
      if(sel&&sel.u!=null){const x=SX(sel.u,sel.v),y=SY(sel.u,sel.v);c.strokeStyle='#2747C9';c.lineWidth=2;c.beginPath();c.arc(x,y,10,0,7);c.stroke();c.strokeStyle='rgba(39,71,201,.3)';c.lineWidth=6;c.beginPath();c.arc(x,y,15,0,7);c.stroke()}},
    hover:(mx,my)=>{const p=near(mx,my);return p?`${p.id} · ${K(p.st)} · ${p.red1} vs ${p.red2} · ${p.sev}`:null},
    click:(mx,my)=>{const p=near(mx,my);if(p)pick(p,true)}});
  PI.dom=dom;
  canvasObra();canvasAp()}
function near(mx,my){if(!BON.has('int'))return null;CUR=PI;let b=null,bd=12;FP.forEach(p=>{const d=Math.hypot(SX(p.u,p.v)-mx,SY(p.u,p.v)-my);if(d<bd){bd=d;b=p}});return b}
function pick(p,scroll=true){sel=p;draw();ficha();tabla();if(scroll)$('#ficha').scrollIntoView({behavior:'smooth',block:'nearest'})}
function net(r,em,es,el,d,m,esp){return `<div class="net"><b>${esc(r)}</b>${esc(em)} · <span style="color:var(--mute)">${esc(esp)}</span><br><span class="st ${es}">${esc(ESTN[es])}</span><div style="margin-top:6px;color:var(--ink2);font-size:12.5px">${esc(el||'—')}${d?` · Ø ${dec(d,3)} m`:''}${m?' · '+esc(m):''}</div></div>`}
function ficha(){const f=$('#ficha');if(!sel){f.innerHTML='<div class="empty" style="grid-column:1/-1">Seleccione un punto en la planta o en la tabla para ver la vista 3D y su información.</div>';return}
  const p=sel,u=UES[p.ue];
  f.innerHTML=`<div class="img" id="fImg" title="Ampliar"><span>Vista 3D · Navisworks</span></div><div class="fd">
  <div class="fh"><div><h3>${esc(p.id)}</h3><p>UE ${u.brt}/${u.ue} · ${esc(u.desc)}</p></div><span class="sev ${p.sev}">Severidad ${esc(p.sev)}</span></div>
  <div class="grid2"><div class="kv"><span>Abscisa</span><b>${K(p.st)}</b></div><div class="kv"><span>Costado</span><b>${COS[p.cos]||''}</b></div><div class="kv"><span>Entre calles</span><b>${esc(p.entre)}</b></div><div class="kv"><span>Pila</span><b>${esc(p.pila)}</b></div>
  <div class="kv"><span>Cota</span><b>${dec(p.z)} m s. n. m.</b></div><div class="kv"><span>Profundidad aprox.</span><b>${p.prof!=null?dec(p.prof)+' m':'No estimable'}</b></div><div class="kv"><span>${p.dist<0?'Penetración':'Separación'}</span><b>${dec(Math.abs(p.dist),3)} m</b></div><div class="kv"><span>Zona de apique</span><b>${esc(p.zona||'—')}</b></div></div>
  <div class="vs">${net(p.red1,p.emp1,p.est1,p.el1,p.d1,p.m1,p.esp1)}<em>vs</em>${net(p.red2,p.emp2,p.est2,p.el2,p.d2,p.m2,p.esp2)}</div>
  <div class="grid2"><div class="kv"><span>Clasificación</span><b>${esc(p.clas)}</b></div><div class="kv"><span>Origen</span><b>${esc(ORIN[p.ori])}</b></div>${p.at13?`<div class="kv"><span>Interferencia AT13</span><b>${esc(p.at13)}</b></div>`:''}<div class="kv"><span>Choques agrupados</span><b>${p.nch}</b></div></div>
  <div class="todo"><b>Qué hacer:</b> ${esc(p.alt)}<br><span style="color:var(--mute)">Responsable sugerido: ${esc(p.resp)}</span></div>
  <div class="nv"><span>Navisworks: <b>${esc(p.test)}</b> · ${esc(p.choque)} · vista «${esc(p.id)}»</span><button class="btn ghost" id="fCp">Copiar referencia</button></div></div>`;
  photo($('#fImg'),p);$('#fImg').onclick=()=>lb(p);
  $('#fCp').onclick=async()=>{try{await navigator.clipboard.writeText(p.id);$('#fCp').textContent='Copiado'}catch(e){$('#fCp').textContent='No disponible'}}}
function lb(p){photo($('#lbI'),p);$('#lbT').textContent=`${p.id} · ${K(p.st)} · ${p.red1} vs ${p.red2} · toque para cerrar`;$('#lb').classList.add('on')}

/* ---------- gráficos ---------- */
function bars(t,rows,key,stack){const mx=Math.max(1,...rows.map(r=>r.t));return `<div class="dk ch"><h3>${t}</h3>${rows.map(r=>`<div class="bar" data-k="${key}" data-v="${esc(r.v)}"><span>${esc(r.l)}</span><div class="t">${(stack?r.parts:[[r.t,r.c||'#6d8cff864']]).map(([v,c])=>`<span style="width:${v/mx*100}%;background:${c}"></span>`).join('')}</div><b>${fmt(r.t)}</b></div>`).join('')}</div>`}
function charts(){const by=f=>{const m=new Map();FP.forEach(p=>f(p).forEach(k=>m.set(k,(m.get(k)||0)+1)));return m};
  const shades=['#ffffff','#c9d4f5','#8ea6ff','#5b7cff','#3d5fd6','#2747C9'],SVD={Alta:'#ffffff',Media:'#6d8cff',Baja:'#3d5fd6'},ESD={'Redes húmedas':'#6d8cff','Redes secas':'#9fb3ff','Urbanismo':'#c9d4f5','Pavimentos':'#8e98ae'};
  const ues=G.ues.slice().sort((a,b)=>a.ini-b.ini).map(u=>{const q=FP.filter(p=>p.ue==u.ue);return{l:`UE ${u.brt}/${u.ue}`,v:u.ue,t:q.length,parts:['Alta','Media','Baja'].map(s=>[q.filter(p=>p.sev===s).length,SVD[s]])}}).filter(r=>r.t);
  const e=by(p=>p.esps),em=by(p=>[...new Set([p.emp1,p.emp2])].filter(x=>!x.startsWith('Termo'))),o=by(p=>[p.ori]),s=by(p=>[...new Set([p.est1,p.est2])].filter(x=>x!=='SUP'));
  $('#charts').innerHTML=bars('Puntos por UE y severidad <span class="chl">'+Object.entries(SVD).map(([k,c])=>`<i style="background:${c}"></i>${k}`).join('')+'</span>',ues,'ue',true)+bars('Por especialidad',ESP.map(k=>({l:k,v:k,t:e.get(k)||0,c:ESD[k]})),'esp')
   +bars('Por empresa de servicios públicos',[...em].sort((a,b)=>b[1]-a[1]).map(([k,v],i)=>({l:k,v:k,t:v,c:shades[Math.min(i,4)]})),'emp')
   +bars('Origen del conflicto',Object.keys(ORIN).map((k,i)=>({l:ORIN[k],v:k,t:o.get(k)||0,c:shades[i]})),'ori')
   +bars('Estado de las redes involucradas',['PRY','EXM','EXI','EXS','SE'].map((k,i)=>({l:ESTN[k],v:k,t:s.get(k)||0,c:shades[i]})),'est');
  $('#charts').onclick=ev=>{const b=ev.target.closest('.bar');if(!b)return;const k=b.dataset.k,v=b.dataset.v;
    if(k==='ue'){F.ue=v;$('#fUE').value=v;fitDom()}else if(k==='esp'){F.esp.clear();F.esp.add(v);document.querySelectorAll('#fEsp .chip').forEach(c=>c.classList.toggle('on',c.dataset.e===v))}
    else if(k==='ori'){F.ori=v;$('#fOri').value=v}else if(k==='est'){F.est=v==='PRY'?'PRY':v==='SE'?'SE':'EX';$('#fEst').value=F.est}else if(k==='emp'){Q=norm(v);$('#q').value=v}change()}}
/* ---------- tabla ---------- */
function pager(s,n,per,pg,cb){const np=Math.ceil(n/per),el=$(s);el.innerHTML=`<span>${fmt(n)} registros${np>1?` · página ${pg+1} de ${np}`:''}</span>${np>1?`<button class="btn ghost" ${pg?'':'disabled'} data-p="${pg-1}">Anterior</button><button class="btn ghost" ${pg<np-1?'':'disabled'} data-p="${pg+1}">Siguiente</button>`:''}`;
  el.onclick=e=>{const b=e.target.closest('[data-p]');if(b&&!b.disabled)cb(+b.dataset.p)}}
function tabla(){const per=15,L=FP.slice().sort((a,b)=>a.st-b.st),pg=L.slice(tPage*per,tPage*per+per);
  $('#tSub').textContent=`${fmt(L.length)} puntos con los filtros actuales, ordenados por abscisa. Clic en una fila para ver la ficha.`;
  $('#tB').innerHTML=pg.map(p=>`<tr data-id="${esc(p.id)}" class="${sel===p?'sel':''}"><td><span class="th" data-ph="${esc(p.id)}"></span></td><td><b>${esc(p.id)}</b></td><td>${UES[p.ue].brt}/${p.ue}</td><td>${K(p.st)}</td><td>${COS[p.cos]||''}</td><td>${esc(p.entre)}</td><td>${esc(p.pila)}</td>
   <td>${esc(p.red1)}<br><span class="st ${p.est1}">${esc(ESTN[p.est1])}</span></td><td>${esc(p.red2)}<br><span class="st ${p.est2}">${esc(ESTN[p.est2])}</span></td><td><span class="sev ${p.sev}">${p.sev}</span></td><td>${esc(ORIN[p.ori])}</td><td class="n">${p.prof!=null?dec(p.prof)+' m':'—'}</td><td>${esc(p.zona||'—')}</td></tr>`).join('')||'<tr><td colspan="13" class="empty">Sin puntos con estos filtros.</td></tr>';
  $('#tB').querySelectorAll('[data-ph]').forEach(el=>photo(el,P.find(p=>p.id===el.dataset.ph)));
  pager('#tN',L.length,per,tPage,v=>{tPage=v;tabla()});
  $('#tB').onclick=e=>{const r=e.target.closest('[data-id]');if(!r)return;const p=P.find(p=>p.id===r.dataset.id),w=dom[1]-dom[0];if(p.st<dom[0]||p.st>dom[1])dom=[p.st-w/2,p.st+w/2];sel=p;draw();ficha();tabla();$('#planta').scrollIntoView({behavior:'smooth'})}}
/* ---------- programación (calendario) ---------- */
function monday(){const ds=A.map(a=>a.fecha).sort();const d=new Date((ds[0]||'2026-11-30')+'T12:00');d.setDate(d.getDate()-((d.getDay()+6)%7));return d}
function evInfo(a){const pts=a.pts.filter(p=>!F.sev.size||F.sev.has(p.sev));return{n:pts.length,alta:pts.filter(p=>p.sev==='Alta').length,gas:pts.filter(p=>p.gas).length,zon:new Set(pts.map(p=>p.zona).filter(Boolean)).size,pts}}
function evHTML(a){return `<div class="ev ${selAct===a?'sel':''}" style="--c:${ESPC[a.esp]||'#5B7FAE'}" data-a="${a.i}" tabindex="0"><small>${esc(a.hi||'')}–${esc(a.hf||'')} · ${esc(a.esp)} · UE ${UES[a.ue].brt}/${a.ue}</small><h4>${esc(a.act)}</h4><p>${K(a.ini)} – ${K(a.fin)} · ${esc(a.costado)}</p><p>${esc(a.ref)}</p><p style="color:var(--mute)">${esc(a.cuadrilla)} · ${esc(a.resp)}</p></div>`}
const EVC={'Redes húmedas':['rgba(39,71,201,.62)','#6d8cff'],'Redes secas':['rgba(91,124,255,.30)','#9fb3ff'],'Urbanismo':['rgba(170,186,230,.20)','#c9d4f5'],'Pavimentos':['rgba(150,160,182,.16)','#8e98ae']};
let cuF='';const hm=t=>{const[a,b]=String(t||'07:00').split(':').map(Number);return a+(b||0)/60};
const ICO={send:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 12 20 4l-6 16-3-7-7-1Z"/></svg>',cube:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Zm0 9 8-4.5M12 12v9m0-9L4 7.5"/></svg>',cal:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4m8-4v4M4 10h16"/></svg>',eye:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>',ok:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></svg>'};
function cal(){const m=monday();$('#pT').textContent=`Programación de ${F.ue?'UE '+UES[F.ue].brt+'/'+F.ue:'todo el frente'}`;
  const L=FA.filter(a=>!cuF||a.cuadrilla===cuF);
  $('#pS').textContent=`${PR.titulo||'Semana de obra'} · ${L.length} actividades. Clic en un bloque del calendario o en un tramo del plano para ver el detalle.`;$('#pEj').textContent=PR.ejemplo?'Programación de EJEMPLO · se reemplaza cada lunes':'Programación recibida de obra';
  const end=new Date(m);end.setDate(m.getDate()+5);const mes=d=>d.toLocaleDateString('es-CO',{day:'numeric',month:'short'}).replace('.','');
  $('#pR').textContent=`${mes(m)} – ${mes(end)} ${end.getFullYear()}`;
  const cus=[...new Set(FA.map(a=>a.cuadrilla).filter(Boolean))].sort();if(cuF&&!cus.includes(cuF))cuF='';
  $('#pCu').innerHTML=`<option value="">Todas las cuadrillas</option>`+cus.map(c=>`<option ${c===cuF?'selected':''}>${esc(c)}</option>`).join('');$('#pCu').onchange=e=>{cuF=e.target.value;cal()};
  // KPIs
    $('#pK').innerHTML=[['Actividades programadas',L.length,`${new Set(L.map(a=>a.fecha)).size} días con frente activo`],['Cuadrillas en obra',new Set(L.map(a=>a.cuadrilla)).size,`${new Set(L.map(a=>a.resp)).size} residentes responsables`],['Unidades de ejecución',new Set(L.map(a=>a.ue)).size,'UE con actividad esta semana'],['Metros de frente programados',Math.round(L.reduce((s,a)=>s+Math.abs(a.fin-a.ini),0)),`${L.filter(a=>/^Occ/.test(a.costado)).length} occidental · ${L.filter(a=>/^Ori/.test(a.costado)).length} oriental`]].map(([t,v,s])=>`<div class="dk"><small>${t}</small><b>${fmt(v)}</b><span>${s}</span></div>`).join('');
  // grid
  let h0=6,h1=18;L.forEach(a=>{h0=Math.min(h0,Math.floor(hm(a.hi)));h1=Math.max(h1,Math.ceil(hm(a.hf)))});const RH=50,today=new Date().toDateString();
  const colW=Math.max(60,(($('#tg').clientWidth||900)-52)/6);const days=DIAS.map((dn,i)=>{const d=new Date(m);d.setDate(m.getDate()+i);return{dn,d,iso:d.toISOString().slice(0,10)}});
  let g=`<div></div>`+days.map(x=>`<div class="hd ${x.d.toDateString()===today?'today':''}">${x.dn.slice(0,3)}<br><b>${x.d.getDate()}</b></div>`).join('');
  g+=`<div>${Array.from({length:h1-h0},(_,k)=>`<div class="hr">${String(h0+k).padStart(2,'0')}:00</div>`).join('')}</div>`;
  days.forEach(x=>{const E=L.filter(a=>a.fecha===x.iso).map(a=>({a,s:hm(a.hi),e:Math.max(hm(a.hf),hm(a.hi)+.5)})).sort((p,q)=>p.s-q.s||q.e-p.e);
    const lanes=[];let grp=[],gEnd=-1;const flush=()=>{const n=Math.max(1,...grp.map(o=>o.l+1));grp.forEach(o=>o.n=n);grp=[]};
    E.forEach(o=>{if(o.s>=gEnd&&grp.length){flush();lanes.length=0}let l=lanes.findIndex(t=>t<=o.s);if(l<0){l=lanes.length;lanes.push(0)}lanes[l]=o.e;o.l=l;grp.push(o);gEnd=Math.max(gEnd,o.e)});if(grp.length)flush();
    g+=`<div class="col ${x.d.toDateString()===today?'today':''}" style="height:${(h1-h0)*RH}px">${E.map(o=>{const[bg,bc]=EVC[o.a.esp]||EVC.Pavimentos,w=100/o.n,ht=(o.e-o.s)*RH-4,lw=colW/o.n,cp=lw<120,lc=Math.max(2,Math.min(cp?7:4,Math.floor((ht-(cp?24:60))/14)));
      return `<div class="tev ${cp?'cp':''} ${selAct===o.a?'sel':''}" data-a="${o.a.i}" tabindex="0" style="--bg:${bg};--bc:${bc};--lc:${lc};top:${(o.s-h0)*RH+2}px;height:${ht}px;left:calc(${o.l*w}% + 3px);width:calc(${w}% - 6px)" title="${esc(o.a.act)} · UE ${o.a.ue} · ${esc(o.a.cuadrilla)}"><i>${esc(o.a.hi)}${cp?'':'–'+esc(o.a.hf)}</i><b>${esc(o.a.act)}</b>${!cp&&ht>90?`<i>UE ${o.a.ue} · ${K(o.a.ini)}</i>`:''}${!cp&&ht>110?`<i>${esc(o.a.cuadrilla)}</i>`:''}</div>`}).join('')}</div>`});
  const tg=$('#tg');tg.style.setProperty('--rh',RH+'px');tg.innerHTML=g;
  const nw=new Date(),ti=days.findIndex(x=>x.d.toDateString()===nw.toDateString()),hn=nw.getHours()+nw.getMinutes()/60;
  if(ti>=0&&hn>=h0&&hn<=h1){const hd=tg.querySelector('.hd');tg.insertAdjacentHTML('beforeend',`<div class="now" style="top:${hd.offsetHeight+(hn-h0)*RH}px"></div>`)}
  $('#pLg').innerHTML=ESP.map(e=>`<span style="--bc:${EVC[e][1]}"><i></i>${e}</span>`).join('');
  // donut
  const cnt=ESP.map(e=>[e,L.filter(a=>a.esp===e).length]),T=Math.max(1,L.length);let acc=0;const R=42,C=2*Math.PI*R;
  $('#pDo').innerHTML=`<svg viewBox="0 0 110 110" width="110" height="110"><circle cx="55" cy="55" r="${R}" fill="none" stroke="#ffffff12" stroke-width="14"/>${cnt.map(([e,v])=>{const l=v/T*C,sg=`<circle cx="55" cy="55" r="${R}" fill="none" stroke="${EVC[e][1]}" stroke-width="14" stroke-dasharray="${Math.max(0,l-2)} ${C}" stroke-dashoffset="${-acc}" transform="rotate(-90 55 55)"/>`;acc+=l;return sg}).join('')}<text x="55" y="53" text-anchor="middle" fill="#fff" font-size="20" font-weight="300">${L.length}</text><text x="55" y="69" text-anchor="middle" fill="#8f9bc4" font-size="9">actividades</text></svg>
    <ul>${cnt.map(([e,v])=>`<li style="--bc:${EVC[e][1]}"><i></i>${e}<b>${Math.round(v/T*100)} %</b></li>`).join('')}</ul>`;
  // próximas
  const ord=L.slice().sort((p,q)=>(p.fecha+p.hi).localeCompare(q.fecha+q.hi)),nowIso=new Date().toISOString().slice(0,10),nx=ord.filter(a=>a.fecha>=nowIso);const up=(nx.length?nx:ord);
  $('#pUp').innerHTML=up.slice(0,4).map(a=>`<div data-a="${a.i}" style="--bc:${EVC[a.esp][1]}"><small>${a.dia.slice(0,3)} ${new Date(a.fecha+'T12:00').getDate()}<br>${esc(a.hi)}</small><div><p>${esc(a.act)}</p><span>UE ${a.ue} · ${esc(a.cuadrilla)}</span></div><i></i></div>`).join('')+(up.length>4?`<span style="font-size:11.5px;color:#8ea6ff">+ ${up.length-4} actividades más en la semana</span>`:'')||'<span class="mu">Sin actividades</span>';
  // responsables
  const rs=new Map();L.forEach(a=>{const k=a.resp||'Sin responsable';if(!rs.has(k))rs.set(k,[]);rs.get(k).push(a)});
  $('#pAt').innerHTML=[...rs.entries()].sort((p,q)=>q[1].length-p[1].length).map(([r,as])=>`<div style="grid-template-columns:minmax(0,1fr) auto"><div><p>${esc(r)}</p><span>${[...new Set(as.map(a=>a.cuadrilla))].map(esc).join(' · ')}</span></div><span class="pill k">${as.length} act.</span></div>`).join('')||'<span class="mu">Sin actividades</span>';
  // móvil (agenda)
  $('#cal').innerHTML=days.map(x=>{const E=L.filter(a=>a.fecha===x.iso).sort((p,q)=>p.hi.localeCompare(q.hi));return `<div class="day"><header><b>${x.dn}</b><strong>${x.d.getDate()}</strong></header><div class="dl">${E.map(evHTML).join('')||'<div class="empty" style="padding:18px 8px;font-size:12px">Sin actividades</div>'}</div></div>`}).join('');
  const clk=e=>{const v=e.target.closest('[data-a]');if(!v)return;selAct=A[+v.dataset.a];if(oDay&&selAct.fecha!==oDay)oDay='';PO.dom=[Math.min(selAct.ini,selAct.fin)-70,Math.max(selAct.ini,selAct.fin)+70];cal();detAct(false);$('#oF').scrollIntoView({behavior:'smooth',block:'center'})};
  ['#tg','#cal','#pUp'].forEach(s=>$(s).onclick=clk);obraDays();drawPlan(PO);
  if(selAct&&!L.includes(selAct))selAct=null;detAct(false)}
function detAct(scroll=true){const el=$('#pDet');if(!selAct){el.classList.add('hide');return}el.classList.remove('hide');const a=selAct,n=evInfo(a).n;
  el.innerHTML=`<div class="sh" style="margin:0;padding:0"><div><h2 style="font-size:18px">${esc(a.act)}</h2><p>${esc(a.dia)} ${esc(a.hi||'')}–${esc(a.hf||'')} · UE ${UES[a.ue].brt}/${a.ue} · ${K(a.ini)} – ${K(a.fin)} · ${esc(a.costado)} · ${esc(a.ref)}</p></div><div class="nv"><button class="btn ghost" id="pMap">Ver en el plano de obra</button><button class="btn ghost" id="pGo">Interferencias del tramo${n?` (${n})`:''}</button><button class="btn ghost" id="pX">Cerrar</button></div></div>
  <div class="dgrid"><div><small>Especialidad</small><b>${esc(a.esp)}</b></div><div><small>Cuadrilla</small><b>${esc(a.cuadrilla||'—')}</b></div><div><small>Responsable</small><b>${esc(a.resp||'—')}</b></div><div><small>Estado</small><b>${esc(a.estado||'Programada')}</b></div><div><small>Longitud</small><b>${fmt(Math.abs(a.fin-a.ini))} m</b></div>${a.obs?`<div style="grid-column:1/-1"><small>Observaciones</small><b style="font-weight:400">${esc(a.obs)}</b></div>`:''}</div>`;
  $('#pX').onclick=()=>{selAct=null;cal()};$('#pGo').onclick=()=>goTramo(a);$('#pMap').onclick=()=>{PO.dom=[Math.min(a.ini,a.fin)-70,Math.max(a.ini,a.fin)+70];drawPlan(PO);$('#oF').scrollIntoView({behavior:'smooth',block:'center'})};
  if(scroll)el.scrollIntoView({behavior:'smooth',block:'nearest'})}
function goTramo(a){F.ue=String(a.ue);$('#fUE').value=F.ue;dom=[a.ini-30,a.fin+30];location.hash='#interferencias';setTimeout(()=>{draw();$('#planta').scrollIntoView({behavior:'smooth'})},120)}
/* ---------- apiques ---------- */
/* --- plano de obra (actividades de la semana) --- */
let PO,PA,oDay='',selZ=null;
const OBC={'Redes húmedas':'#1F3864','Redes secas':'#2747C9','Urbanismo':'#8fa4d8','Pavimentos':'#0b1020'};
let OFB=null;function sideOff(st,side){if(!OFB){OFB={};for(let s=18900;s<=23100;s+=50){const o={};['O','R'].forEach(sd=>{const v=P.filter(p=>p.cos===sd&&Math.abs(p.st-s)<=75&&Math.abs(p.off)<60).map(p=>p.off).sort((x,y)=>x-y);o[sd]=v.length>=5?v[v.length>>1]:(sd==='O'?28:-12)});OFB[s]=o}}
  const b=Math.max(18900,Math.min(23100,Math.round(st/50)*50));return OFB[b][side]}
const cOffS=(a,s)=>/^Occ/.test(a.costado)?sideOff(s,'O'):/^Ori/.test(a.costado)?sideOff(s,'R'):(sideOff(s,'O')+sideOff(s,'R'))/2;
const cOff=a=>cOffS(a,(a.ini+a.fin)/2);
function obraActs(){return FA.filter(a=>(!cuF||a.cuadrilla===cuF)&&(!oDay||a.fecha===oDay))}
function actLine(a){const pts=[],s0=Math.min(a.ini,a.fin),s1=Math.max(a.ini,a.fin);for(let s=s0;s<=s1;s+=4)pts.push(stOff(s,cOffS(a,s)));pts.push(stOff(s1,cOffS(a,s1)));return pts}
function segD(px,py,ax,ay,bx,by){const dx=bx-ax,dy=by-ay,l=dx*dx+dy*dy||1,t=Math.max(0,Math.min(1,((px-ax)*dx+(py-ay)*dy)/l));return Math.hypot(px-ax-t*dx,py-ay-t*dy)}
function nearAct(mx,my){let b=null,bd=12;obraActs().forEach(a=>{const L=actLine(a).map(([u,v])=>[SX(u,v),SY(u,v)]);for(let i=1;i<L.length;i++){const d=segD(mx,my,...L[i-1],...L[i]);if(d<bd){bd=d;b=a}}});return b}
function obraDom(){const L=obraActs();if(F.ue&&!L.length){const u=UES[F.ue];return[u.ini-30,u.fin+30]}if(!L.length)return[18940,23040];const s0=Math.min(...L.map(a=>Math.min(a.ini,a.fin))),s1=Math.max(...L.map(a=>Math.max(a.ini,a.fin)));return[s0-80,s1+80]}
function canvasObra(){
  PO=mkPlan('obra',{cv:'#oCv',tip:'#oTip',tab:'obra',domEl:'#oDom',legEl:'#oLeg',
    legend:()=>ESP.map(e=>`<span><i class="ln" style="border-color:${OBC[e]}"></i>${e}</span>`).join(''),
    fitPts:(s0,s1)=>obraActs().filter(a=>Math.max(a.ini,a.fin)>=s0&&Math.min(a.ini,a.fin)<=s1).flatMap(a=>[stOff(Math.max(s0,Math.min(a.ini,a.fin)),cOff(a)),stOff(Math.min(s1,Math.max(a.ini,a.fin)),cOff(a))]),
    overlay:(c,W,H,inV,lab,boxes)=>{const k=PO.V.k,L=obraActs(),w=Math.max(6,Math.min(16,4*k));
      const draw1=(a,hi)=>{const P2=actLine(a).map(([u,v])=>[SX(u,v),SY(u,v)]);if(!P2.some(([x,y])=>inV(x,y)))return;
        c.lineCap='round';c.lineJoin='round';c.beginPath();P2.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
        if(hi){c.strokeStyle='rgba(39,71,201,.28)';c.lineWidth=w+14;c.stroke()}
        c.strokeStyle='#fff';c.lineWidth=w+4;c.stroke();c.globalAlpha=selAct&&!hi?.45:1;c.strokeStyle=OBC[a.esp]||'#1F3864';c.lineWidth=w;c.stroke();c.globalAlpha=1;
        [P2[0],P2[P2.length-1]].forEach(([x,y])=>{c.fillStyle='#fff';c.strokeStyle=OBC[a.esp];c.lineWidth=2;c.beginPath();c.arc(x,y,w/2+2,0,7);c.fill();c.stroke()})};
      L.filter(a=>a!==selAct).forEach(a=>draw1(a,false));if(selAct&&L.includes(selAct))draw1(selAct,true);
      // rótulos
      L.slice().sort((p,q)=>(q===selAct)-(p===selAct)).forEach(a=>{const sm=(a.ini+a.fin)/2,o=cOff(a),[u,v]=stOff(sm,o+(o>=0?1:-1)*(10+w/ k)),x=SX(u,v),y=SY(u,v);if(!inV(x,y,-20))return;
        const t1=`${a.dia.slice(0,3)} ${a.hi||''}`,t2=a.act.length>34?a.act.slice(0,33)+'…':a.act;c.font='600 10.5px Inter';const w1=c.measureText(t1).width;c.font='500 11px Inter';const w2=c.measureText(t2).width,bw=w1+w2+30,bh=22;
        let bx=x-bw/2,by=o<0?y+4:y-bh-4;if(boxes.some(b=>bx<b[2]&&bx+bw>b[0]&&by<b[3]&&by+bh>b[1])){if(a!==selAct)return}boxes.push([bx,by,bx+bw,by+bh]);
        c.fillStyle=a===selAct?'#0b1020':'rgba(255,255,255,.96)';c.strokeStyle=a===selAct?'#0b1020':'#c9d4ee';c.lineWidth=1;c.beginPath();c.roundRect(bx,by,bw,bh,11);c.fill();c.stroke();
        c.fillStyle=OBC[a.esp];c.beginPath();c.arc(bx+11,by+bh/2,4,0,7);c.fill();if(a===selAct){c.strokeStyle='#fff';c.stroke()}
        c.textAlign='left';c.textBaseline='middle';c.font='600 10.5px Inter';c.fillStyle=a===selAct?'#9fb3ff':'#2747C9';c.fillText(t1,bx+20,by+bh/2+.5);c.font='500 11px Inter';c.fillStyle=a===selAct?'#fff':'#0b1020';c.fillText(t2,bx+26+w1,by+bh/2+.5);c.textBaseline='alphabetic'})},
    hover:(mx,my)=>{const a=nearAct(mx,my);return a?`${a.dia} ${a.hi}–${a.hf} · ${a.act} · UE ${a.ue} · ${K(a.ini)}–${K(a.fin)} · ${a.costado} · ${a.cuadrilla}`:null},
    click:(mx,my)=>{const a=nearAct(mx,my);if(a){selAct=a;cal();detAct(false)}}});
  $('#oDays').onclick=e=>{const b=e.target.closest('[data-d]');if(!b)return;oDay=b.dataset.d;PO.dom=obraDom();cal()}}
function obraDays(){const m=monday(),L=FA.filter(a=>!cuF||a.cuadrilla===cuF);
  $('#oDays').innerHTML=`<button data-d="" class="${oDay?'':'on'}">Semana<small>${L.length}</small></button>`+DIAS.map((dn,i)=>{const d=new Date(m);d.setDate(m.getDate()+i);const iso=d.toISOString().slice(0,10),n=L.filter(a=>a.fecha===iso).length;return `<button data-d="${iso}" class="${oDay===iso?'on':''}">${dn.slice(0,3)} ${d.getDate()}<small>${n}</small></button>`}).join('')}
/* --- plano de apiques --- */
function apZones(){const zs=new Set(FP.map(p=>p.zona).filter(Boolean));return Z.filter(z=>zs.has(z.id)&&z.u!=null)}
function nearZ(mx,my){let b=null,bd=1e9;const k=PA.V.k;apZones().forEach(z=>{const d=Math.hypot(SX(z.u,z.v)-mx,SY(z.u,z.v)-my),r=Math.max(9,8*k)+3;if(d<r&&d<bd){bd=d;b=z}});return b}
function canvasAp(){
  PA=mkPlan('ap',{cv:'#aCv',tip:'#aTip',tab:'apiques',domEl:'#aDom',legEl:'#aLeg',
    legend:()=>`<span><i style="background:#0b1020"></i>Prioridad alta</span><span><i style="background:#fff;border:1.5px solid #2747C9"></i>Media / baja</span><span><i style="background:none;border:1.5px dashed #2747C9"></i>Radio de verificación 8 m</span>`,
    fitPts:(a,b)=>apZones().filter(z=>z.st>=a&&z.st<=b).map(z=>[z.u,z.v]),
    overlay:(c,W,H,inV,lab,boxes)=>{const k=PA.V.k,R=Math.max(8,8*k),L=apZones().sort((p,q)=>(p===selZ)-(q===selZ)||p.alta-q.alta);
      if(k>.6)L.forEach(z=>{const x=SX(z.u,z.v),y=SY(z.u,z.v);if(!inV(x,y,R))return;c.strokeStyle='rgba(39,71,201,.55)';c.lineWidth=1;c.setLineDash([3,3]);c.beginPath();c.arc(x,y,8*k,0,7);c.stroke();c.setLineDash([])});
      const rr=k>2?11:k>.8?8:5;L.forEach(z=>{const x=SX(z.u,z.v),y=SY(z.u,z.v);if(!inV(x,y,rr))return;const on=z===selZ;
        if(on){c.fillStyle='rgba(39,71,201,.25)';c.beginPath();c.arc(x,y,rr+9,0,7);c.fill()}
        c.fillStyle=z.alta?'#0b1020':'#fff';c.strokeStyle=on?'#2747C9':z.alta?'#fff':'#2747C9';c.lineWidth=on?3:1.5;c.beginPath();c.arc(x,y,rr,0,7);c.fill();c.stroke();
        if(rr>=8){c.fillStyle=z.alta?'#fff':'#2747C9';c.font=`600 ${rr>10?10:8.5}px Inter`;c.textAlign='center';c.textBaseline='middle';c.fillText(String(+z.id.slice(3)),x,y+.5);c.textBaseline='alphabetic'}
        if(k>2.2||on){const t=`${z.id} · ${z.n} pts`;c.font='600 10.5px Inter';const w=c.measureText(t).width+14,bx=x+rr+5,by=y-10;if(on||!boxes.some(b=>bx<b[2]&&bx+w>b[0]&&by<b[3]&&by+20>b[1])){boxes.push([bx,by,bx+w,by+20]);c.fillStyle=on?'#0b1020':'rgba(255,255,255,.95)';c.strokeStyle='#c9d4ee';c.lineWidth=1;c.beginPath();c.roundRect(bx,by,w,20,10);c.fill();c.stroke();c.fillStyle=on?'#fff':'#1F3864';c.textAlign='left';c.fillText(t,bx+7,by+14)}}})},
    hover:(mx,my)=>{const z=nearZ(mx,my);return z?`${z.id} · ${z.n} puntos · ${z.alta} alta · ${K(z.st)} · ${COS[z.cos]||''} · convocar: ${z.emp.join(', ')}`:null},
    click:(mx,my)=>{const z=nearZ(mx,my);if(z){selZ=z;const L=apSorted(),i=L.indexOf(z);aPage=Math.floor(i/15);apiq(false);const r=document.querySelector(`#apT tr[data-z="${z.id}"]`);if(r)r.scrollIntoView({behavior:'smooth',block:'center'})}}})}
function apSorted(){return apZones().sort((a,b)=>(b.alta>0)-(a.alta>0)||a.st-b.st)}
function apiq(refit=true){const L=apSorted();
  if(refit){if(F.ue){const u=UES[F.ue];PA.dom=[u.ini-30,u.fin+30]}else if(L.length){PA.dom=[Math.min(...L.map(z=>z.st))-60,Math.max(...L.map(z=>z.st))+60]}else PA.dom=[18940,23040]}
  const al=L.filter(z=>z.alta).length,pts=L.reduce((s,z)=>s+z.n,0),emp=new Map();L.forEach(z=>z.emp.forEach(e=>emp.set(e,(emp.get(e)||0)+1)));
  $('#apC').textContent=`${L.length} zonas · ${al} prioridad alta · 0 ejecutadas`;
  $('#aK').innerHTML=[['Zonas de apique',L.length,`${new Set(L.map(z=>z.ue)).size} UE con zonas`],['Prioridad alta',al,`${L.length?Math.round(al/L.length*100):0} % de las zonas`],['Puntos a verificar',pts,'interferencias cubiertas por los apiques'],['Empresas a convocar',emp.size,'acompañamiento en sitio']].map(([t,v,s])=>`<div class="dk"><small>${t}</small><b>${fmt(v)}</b><span>${s}</span></div>`).join('');
  const bu=G.ues.slice().sort((a,b)=>a.ini-b.ini).map(u=>[u,L.filter(z=>z.ue==u.ue)]).filter(x=>x[1].length),mx=Math.max(1,...bu.map(x=>x[1].length));
  $('#aUE').innerHTML=bu.map(([u,zs])=>`<div data-u="${u.ue}"><span>UE ${u.ue}</span><em><i style="width:${zs.length/mx*100}%"></i></em><b>${zs.length}</b></div>`).join('')||'<span class="mu">Sin zonas</span>';
  $('#aUE').onclick=e=>{const d=e.target.closest('[data-u]');if(!d)return;F.ue=d.dataset.u;$('#fUE').value=F.ue;fitDom();change()};
  $('#aEmp').innerHTML=[...emp.entries()].sort((a,b)=>b[1]-a[1]).map(([e,n])=>`<div style="grid-template-columns:minmax(0,1fr) auto"><div><p>${esc(e)}</p><span>presente en ${n} zonas</span></div><span class="pill ${n===Math.max(...emp.values())?'k':'o'}">${n}</span></div>`).join('')||'<span class="mu">—</span>';
  const top=L.slice().sort((a,b)=>b.alta-a.alta||b.n-a.n).slice(0,5);
  $('#aTop').innerHTML=top.map(z=>`<div data-z="${esc(z.id)}" style="grid-template-columns:minmax(0,1fr) auto"><div><p>${esc(z.id)} · UE ${z.ue}</p><span>${K(z.st)} · ${COS[z.cos]||''} · ${esc(z.entre)}</span></div><span class="pill ${z.alta?'k':'o'}">${z.alta} alta</span></div>`).join('')||'<span class="mu">—</span>';
  const per=15;if(aPage*per>=L.length)aPage=0;const pg=L.slice(aPage*per,aPage*per+per);
  $('#apT').innerHTML=pg.map(z=>`<tr data-z="${esc(z.id)}" class="${z===selZ?'selz':''}"><td><b>${esc(z.id)}</b></td><td><span class="sev ${z.alta?'Alta':'Baja'}">${z.alta?'Alta':'Media / baja'}</span></td><td>${UES[z.ue].brt}/${z.ue}</td><td>${K(z.st)}</td><td>${COS[z.cos]||''}</td><td>${esc(z.entre)}</td><td>${esc(z.pila)}</td><td class="n">${z.n}</td><td class="n">${z.alta}</td><td>${esc(z.emp.join(', '))}</td><td class="n">${z.prof!=null?dec(z.prof)+' m':'—'}</td><td>Pendiente</td><td><button class="btn ghost" data-go="${esc(z.id)}" style="min-height:30px;padding:4px 10px;font-size:12px">Ver puntos</button></td></tr>`).join('')||'<tr><td colspan="13" class="empty">Sin zonas de apique con estos filtros.</td></tr>';
  pager('#apN',L.length,per,aPage,v=>{aPage=v;apiq(false)});
  const goZ=id=>{const z=Z.find(z=>z.id===id);selZ=z;PA.dom=[z.st-45,z.st+45];apiq(false);$('#aF').scrollIntoView({behavior:'smooth',block:'center'})};
  $('#aTop').onclick=e=>{const r=e.target.closest('[data-z]');if(r)goZ(r.dataset.z)};
  $('#apT').onclick=e=>{const g=e.target.closest('[data-go]');if(g){const z=Z.find(z=>z.id===g.dataset.go);dom=[z.st-40,z.st+40];sel=FP.find(p=>p.zona===z.id)||null;showAp=true;$('#cAp').classList.add('on');location.hash='#interferencias';setTimeout(()=>$('#planta').scrollIntoView({behavior:'smooth'}),120);return}
    const r=e.target.closest('[data-z]');if(r)goZ(r.dataset.z)};
  drawPlan(PA)}
/* ---------- modo obra ---------- */
function renderObra(){
  $('#oUE').innerHTML=G.ues.slice().sort((a,b)=>a.ini-b.ini).map(u=>`<button class="ueb ${F.ue==u.ue?'on':''}" data-u="${u.ue}"><b>UE ${u.brt}/${u.ue}</b><span>${esc(u.desc)}</span></button>`).join('');
  $('#oUE').onclick=e=>{const b=e.target.closest('[data-u]');if(!b)return;F.ue=F.ue==b.dataset.u?'':b.dataset.u;$('#fUE').value=F.ue;fitDom();PO.dom=obraDom();change();setTimeout(()=>$('#pT').scrollIntoView({behavior:'smooth',block:'start'}),60)};
}
}
