// Interactive figures for "From Armory to Shareholder". Each replaces its static image in the page once the fonts are in.
// Generated from the essay's figure sources; the static WebP files are renders of the same code.
import DATA from './armory-data.json';
import './armory.css';
// Shared drawing helpers for the "From Armory to Shareholder" figures.
const NS='http://www.w3.org/2000/svg';
const INK='#111111', INK2='#5a5a5a', MID='#8c8c8c', SOFT='#cfcfcf', PALE='#e9e9e9', RED='#d9261c';
function el(tag,attrs,parent,text){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e;}
function svgOf(id,h){const s=document.getElementById('fig-'+id);s.innerHTML='';s.setAttribute('viewBox',`0 0 900 ${h}`);s.setAttribute('width',900);s.setAttribute('height',h);return s;}
function T(p,x,y,s,o={}){const cls=o.c||'t';return el('text',{x,y,class:cls,fill:o.fill||INK,'text-anchor':o.a||'start',...(o.attrs||{})},p,s);}
const tip=document.createElement('div');tip.className='figtip';document.body.appendChild(tip);
function hover(node,html){node.classList.add('hot');node.setAttribute('tabindex',0);
  const show=e=>{tip.innerHTML=html;tip.style.display='block';const r=node.getBoundingClientRect();const x=(e.clientX||r.left)+14,y=(e.clientY||r.bottom)+14;
    tip.style.left=Math.min(x,innerWidth-tip.offsetWidth-10)+'px';tip.style.top=Math.min(y,innerHeight-tip.offsetHeight-10)+'px';};
  node.addEventListener('mousemove',show);node.addEventListener('focus',show);
  node.addEventListener('mouseleave',()=>tip.style.display='none');node.addEventListener('blur',()=>tip.style.display='none');}
const _c=document.createElement('canvas').getContext('2d');
function tw(s,px,w,narrow){_c.font=`${w||500} ${px}px "${narrow?'Archivo Narrow':'Archivo'}"`;return _c.measureText(s).width;}
function wrap(s,max,px,w,n){const out=[];let cur='';for(const word of s.split(' ')){const t=cur?cur+' '+word:word;if(tw(t,px,w,n)<=max||!cur)cur=t;else{out.push(cur);cur=word;}}out.push(cur);return out;}
// Squarified treemap
function squarify(items,x,y,w,h){const tot=items.reduce((a,b)=>a+b.v,0),k=w*h/tot,out=[];let rest=items.map(i=>({...i,a:i.v*k}));
  const worst=(row,len)=>{const s=row.reduce((a,b)=>a+b.a,0),mx=Math.max(...row.map(r=>r.a)),mn=Math.min(...row.map(r=>r.a));return Math.max(len*len*mx/(s*s),s*s/(len*len*mn));};
  while(rest.length){const len=Math.min(w,h);let row=[rest[0]],i=1;while(i<rest.length&&worst([...row,rest[i]],len)<=worst(row,len)){row.push(rest[i]);i++;}
    const s=row.reduce((a,b)=>a+b.a,0),th=s/len;let o=0;
    if(w>=h){row.forEach(r=>{out.push({...r,x,y:y+o,w:th,h:r.a/th});o+=r.a/th;});x+=th;w-=th;}
    else{row.forEach(r=>{out.push({...r,x:x+o,y,w:r.a/th,h:th});o+=r.a/th;});y+=th;h-=th;}
    rest=rest.slice(row.length);}
  return out;}
const FIGS={};
const LANES=[
 ['Producer','The state owns the plant',[[1794,1940,1],[1940,1946,1],[1946,2026,0]],[[1794,'Springfield Armory','Federal armory established at Springfield, Massachusetts.'],[1940,'Defense Plant Corporation','Owned war plants and leased them to contractors.']]],
 ['Patron','The state pays others for research',[[1862,1940,0],[1940,1980,1],[1980,2026,0]],[[1862,'Morrill Act','Federal land funds colleges that must also teach military tactics.'],[1941,'OSRD','Wartime research run by universities and firms under federal contract.'],[1958,'ARPA','Created after Sputnik to fund outside performers.',2]]],
 ['Licensee','Inventors keep title, the state keeps a license',[[1980,1994,1],[1994,2026,0]],[[1980,'Bayh-Dole Act','Universities and small businesses keep title. The government keeps a license and march-in rights.']]],
 ['Customer','The state buys finished products',[[1798,1940,0],[1940,1994,0],[1994,2025,1],[2025,2026,1]],[[1994,'FASA','Preference for commercial products over custom builds.'],[2015,'DIU','Uses other transactions to buy from startups.']]],
 ['Shareholder','The state owns part of the firm',[[1933,1947,0],[1999,2025,0],[2025,2026,2]],[[1933,'RFC bank stock','The Reconstruction Finance Corporation buys preferred stock in banks.'],[1999,'In-Q-Tel','Nonprofit venture investor for the intelligence community.',1],[2025,'direct stakes','MP Materials and Intel are the first. Direct federal stakes in listed companies.']]]];
function lanes(id,LANES,leg,lin){const L=236,R=880,brk=1930,bx=L+190,top=64,lh=84,X=y=>lin?L+(y-1900)/126*(R-L):y<=brk?L+(y-1790)/(brk-1790)*(bx-L):bx+(y-brk)/(2026-brk)*(R-bx),H=top+lh*LANES.length+44,s=svgOf(id,H);
  let lx=L;leg.forEach(([c,n])=>{el('rect',{x:lx,y:4,width:22,height:12,fill:c},s);T(s,lx+30,15,n,{c:'n'});lx+=30+tw(n,15,400,1)+28;});
  LANES.forEach(([n,sub,seg,ev],i)=>{const y0=top+i*lh-20,y=y0+48;el('line',{x1:0,x2:R,y1:y0,y2:y0,stroke:INK,'stroke-width':i?1:2.5},s);
    T(s,0,y0+38,n,{c:'h'});wrap(sub,200,15,400,1).forEach((l,k)=>T(s,0,y0+57+k*16,l,{c:'n',fill:INK2}));
    seg.forEach(([a,b,k])=>el('rect',{x:X(a),y,width:Math.max(6,X(b)-X(a)+(b===2026?0:.5)),height:16,fill:k===2?RED:k?INK:SOFT},s));
    ev.forEach(([yr,lab,txt,left])=>{const g=el('g',{},s),label=yr+' '+lab,w=tw(label,15,500,1),end=left===1||X(yr)+w+10>R+18,x=X(yr),up=left===2?18:0;el('line',{x1:x+1,x2:x+1,y1:y-20-up,y2:y+16,stroke:INK,'stroke-width':1.5},g);el('rect',{x:x-3,y:y-24-up,width:8,height:8,fill:INK},g);
      const t=T(g,end?x-8:x+11,y-14-up,label,{c:'n zoom',a:end?'end':'start'});hover(g,`<b>${yr} ${lab}</b>${txt}`);});});
  const ay=top+LANES.length*lh-20;el('line',{x1:0,x2:R,y1:ay,y2:ay,stroke:INK,'stroke-width':2.5},s);
  (lin?[1900,1920]:[1800,1850,1900]).forEach(y=>{el('line',{x1:X(y),x2:X(y),y1:ay,y2:ay+7,stroke:INK,'stroke-width':1.5},s);T(s,X(y),ay+26,y,{a:'middle',c:'k'});});
  [1940,1960,1980,2000,2020].forEach(y=>{el('line',{x1:X(y),x2:X(y),y1:ay,y2:ay+7,stroke:INK,'stroke-width':1.5},s);T(s,X(y),ay+26,y,{a:'middle',c:'k'});});
  if(!lin)[-3,4].forEach(d=>el('line',{x1:bx+d-4,x2:bx+d+4,y1:ay+8,y2:ay-8,stroke:INK,'stroke-width':1.5},s));};
FIGS.f2=()=>{const H=770,s=svgOf('f2',H),L=52,R=700,X=y=>L+(y-1953)/71*(R-L),D=DATA.rd2,PW='#dedede',OT='#a6a6a6',LT='#ec8d87';
  const layers=[['def_',RED],['ofed',INK],['oth',OT],['bus',PW]],val=(r,k)=>k==='ofed'?r.fed-r.def_:r[k];
  const panel=(top,bot,max,ticks,unit,title,abs)=>{const Y=v=>bot-v/max*(bot-top),q=(r,k)=>val(r,k)*(abs?r.tot/100:1);
    T(s,0,top-22,title,{c:'h'});
    ticks.forEach(v=>{T(s,L-8,Y(v)+5,unit(v),{a:'end',c:'n'});});
    // breaks: NSF defense series ends 2008; the federal definition changes in 2017
    [[1953,2008],[2009,2016],[2017,2024]].forEach(([a,b],seg)=>{const rows=D.filter(r=>r.y>=a&&r.y<=b),x0=r=>X(r.y)+(r.y===a&&seg?-X(1954)+X(1953.55):0),x1=r=>X(r.y)+(r.y===b&&seg<2?X(1953.45)-X(1953):0);
      layers.forEach(([k,c],i)=>{const base=r=>layers.slice(0,i).reduce((p,[z])=>p+q(r,z),0),up=[],dn=[];
        rows.forEach(r=>{const x=r.y===a?x0(r):x1(r);up.push(x.toFixed(1)+' '+Y(base(r)+q(r,k)).toFixed(1));dn.unshift(x.toFixed(1)+' '+Y(base(r)).toFixed(1));});
        el('path',{d:'M'+up.concat(dn).join('L')+'Z',fill:k==='def_'&&seg?LT:c,stroke:'#fff','stroke-width':1.2,'stroke-linejoin':'round'},s);});});
    ticks.slice(1).forEach(v=>el('line',{x1:L,x2:R,y1:Y(v),y2:Y(v),stroke:'#fff','stroke-width':.8,opacity:.55},s));
    el('line',{x1:L,x2:R,y1:bot,y2:bot,stroke:INK,'stroke-width':2.5},s);
    [1960,1970,1980,1990,2000,2010,2020].forEach(y=>{el('line',{x1:X(y),x2:X(y),y1:bot,y2:bot+7,stroke:INK,'stroke-width':1.5},s);T(s,X(y),bot+25,y,{a:'middle',c:'k'});});
    const e=D[D.length-1],mid=k=>{let b=0;for(const [z] of layers){if(z===k)return Y(b+q(e,z)/2);b+=q(e,z);}},f=k=>abs?'$'+Math.round(q(e,k))+'B':q(e,k).toFixed(1)+'%',lx=R+26;
    // bracket: everything the federal government pays for
    const ft=Y(abs?e.fed*e.tot/100:e.fed);el('path',{d:`M${R+5} ${ft+1}H${R+13}V${bot-1}H${R+5}`,fill:'none',stroke:INK,'stroke-width':1.5},s);
    const y0=bot-(abs?42:40);
    T(s,lx,y0,'All federal '+(abs?'$'+Math.round(e.fed*e.tot/100)+'B':e.fed.toFixed(1)+'%'),{c:'k'});
    T(s,lx,y0+20,'of which defense '+f('def_'),{c:'nb',fill:RED});T(s,lx,y0+39,'of which other '+f('ofed'),{c:'nb'});
    T(s,lx,y0-(abs?62:78),'Universities, nonprofits,',{c:'nb',fill:INK2});T(s,lx,y0-(abs?45:61),'states, own funds '+f('oth'),{c:'nb',fill:INK2});
    T(s,lx,mid('bus'),'Business '+f('bus'),{c:'k'});
    T(s,lx,top-22,'2024',{c:'k',fill:INK2});
    return {Y,q};};
  const a=panel(46,330,100,[0,50,100],v=>v+(v===100?'%':''),'Share of all U.S. R&D, by who pays');
  const b=panel(446,730,800,[0,200,400,600,800],v=>v===800?'$800B':v,'The same R&D in constant 2017 dollars, billions',1);
  [[1959,'middle'],[1980,'middle'],[1987,'middle'],[2008,'end']].forEach(([y,an])=>{const r=D.find(q=>q.y===y);T(s,X(y)+(an==='end'?-1:0),a.Y(r.def_)+20,Math.round(r.def_)+'%',{a:an,c:'k',fill:'#fff'});});
  T(s,X(2012.6),a.Y(4.5),'calculated',{a:'middle',c:'n on-red'});T(s,X(2020.6),a.Y(1.8),'redefined',{a:'middle',c:'n on-red'});
  [1960].forEach(y=>{const r=D.find(q=>q.y===y);T(s,X(1953.8),b.Y(r.tot)-66,'1960: all R&D $'+Math.round(r.tot)+'B,',{c:'nb'});T(s,X(1953.8),b.Y(r.tot)-49,'about half of it defense',{c:'nb',fill:RED});});
  const cur=el('line',{y1:46,y2:730,stroke:INK,'stroke-width':1,visibility:'hidden'},s),hit=el('rect',{x:L,y:46,width:R-L,height:684,fill:'transparent'},s);
  hit.addEventListener('mousemove',ev=>{const bb=s.getBoundingClientRect(),x=(ev.clientX-bb.left)*900/bb.width,y=Math.max(1953,Math.min(2024,Math.round(1953+(x-L)/(R-L)*71))),r=D.find(q=>q.y===y),m=k=>'$'+(val(r,k)*r.tot/100).toFixed(1)+'B';cur.setAttribute('x1',X(y));cur.setAttribute('x2',X(y));cur.setAttribute('visibility','visible');
    tip.innerHTML=`<b>${y}, share and 2017 dollars</b>Business ${r.bus.toFixed(1)}%, ${m('bus')}<br>Universities, nonprofits, states ${r.oth.toFixed(1)}%, ${m('oth')}<br>All federal ${r.fed.toFixed(1)}%, $${(r.fed*r.tot/100).toFixed(1)}B<br>of which defense ${r.def_.toFixed(1)}%, ${m('def_')}`;tip.style.display='block';tip.style.left=Math.min(ev.clientX+14,innerWidth-310)+'px';tip.style.top=ev.clientY+14+'px';});
  hit.addEventListener('mouseleave',()=>{cur.setAttribute('visibility','hidden');tip.style.display='none';});};
FIGS.f3=()=>{const rows=[
 ['Basic research','RDT&E 6.1, TRL 1 to 2',3823,[675,2054,419,153,462+1+60]],
 ['Applied research','RDT&E 6.2, TRL 2 to 4',7755,[3243,1211,2287,508,474+2+30]],
 ['Technology demonstrations','RDT&E 6.3, TRL 4 to 6',12173,[5612,1536,2882,437,1563+6+137]],
 ['Prototypes and full system development','RDT&E 6.4 to 6.6, TRL 5 to 9',62139,[40475,877,18788,1317,611+16+54]],
 ['Upgrades to fielded systems, software pilots','RDT&E 6.7 to 6.8, no TRL range',47372,[40013,293,5926,879,259+1]]];
 const N=['Industry','Universities','Federal labs and staff','FFRDCs','Nonprofits and other'],S=['Industry','Universities','Federal','FFRDCs','Nonprofits'],C=[INK,'#6a6a6a','#a9a9a9','#cfcfcf','#ececec'],TX=['#fff','#fff',INK,INK,INK];
 const rh=106,H=52+rh*5,s=svgOf('f3',H),L=300,R=896,top=52;
 let lx=0;N.forEach((n,i)=>{el('rect',{x:lx,y:4,width:14,height:14,fill:C[i],stroke:i>3?'#999':'none'},s);T(s,lx+20,17,n,{c:'n'});lx+=20+tw(n,15,400,1)+26;});
 rows.forEach((r,i)=>{const y=top+i*rh;el('line',{x1:0,x2:R,y1:y-12,y2:y-12,stroke:i?'#cfcfcf':INK,'stroke-width':i?1:2.5},s);
  const ls=wrap(r[0],280,17,800);ls.forEach((l,k)=>T(s,0,y+15+k*20,l,{c:'h'}));const y1=y+15+ls.length*20;
  T(s,0,y1,r[1],{c:'n',fill:INK2});T(s,0,y1+18,'$'+(r[2]/1000).toFixed(1)+'B, '+Math.round(r[2]/1332.62)+'% of the total',{c:'n',fill:INK2});
  const sum=r[3].reduce((a,b)=>a+b,0),small=[];let xx=L;r[3].forEach((v,k)=>{const w=v/sum*(R-L),g=el('g',{},s),q=100*v/sum,p=(q<1?q.toFixed(1):Math.round(q))+'%';
   el('rect',{x:xx,y:y+2,width:Math.max(1,w-2),height:44,fill:C[k],stroke:k>3?'#999':'none','stroke-width':k>3?.8:0},g);
   const full=S[k]+' '+p;if(tw(full,15.5,700,1)+10<w)T(g,xx+6,y+30,full,{c:'nb',fill:TX[k]});else small.push({x:xx+Math.max(1,w-2)/2,t:full,w:tw(full,15,500,1)});
   hover(g,`<b>${r[0]}, ${r[1]}</b>${N[k]}: $${(v/1000).toFixed(2)}B, ${q.toFixed(1)}%`);xx+=w;});
  // labels for narrow segments sit under the bar, pushed apart, each with a leader line
  let lim=R+4;for(let j=small.length-1;j>=0;j--){const o=small[j];o.r=Math.min(lim,o.x+o.w/2);lim=o.r-o.w-16;}
  small.forEach(o=>{const c=o.r-o.w/2;el('path',{d:`M${o.x} ${y+46}V${y+53}L${c} ${y+61}V${y+65}`,fill:'none',stroke:INK,'stroke-width':1},s);T(s,c,y+79,o.t,{a:'middle',c:'n'});});});};
function tile(s,t,fill,ink,html){const g=el('g',{},s);el('rect',{x:t.x+1,y:t.y+1,width:t.w-2,height:t.h-2,fill},g);const pad=5,mw=t.w-2*pad-2;
  let ok=null;for(let px=17;px>=10;px-=.5){const nar=px<15,ls=wrap(t.n,mw,px,700,nar),fit=ls.every(l=>tw(l,px,700,nar)<=mw)&&ls.length*px*1.12+px*1.25+8<=t.h;if(fit){ok={px,ls,nar};break;}}
  if(!ok){console.error('LABEL DOES NOT FIT',t.n,t.w,t.h);window.__bad=(window.__bad||[]).concat(t.n);ok={px:10,ls:wrap(t.n,mw,10,700,true),nar:true};}
  const fam=ok.nar?'"Archivo Narrow",Arial,sans-serif':'Archivo,Arial,sans-serif';
  ok.ls.forEach((l,i)=>T(g,t.x+pad+1,t.y+pad+ok.px*(.85+i*1.12),l,{fill:ink,attrs:{style:`font:700 ${ok.px}px ${fam}`}}));
  T(g,t.x+pad+1,t.y+pad+ok.px*(.95+ok.ls.length*1.12),t.v.toFixed(1)+'%',{fill:ink,attrs:{style:`font:400 ${ok.px}px ${fam}`}});hover(g,html);return g;}
FIGS.f4=()=>{const a=DATA.t91,b=DATA.t25,sa=a.reduce((p,c)=>p+c.v,0),sb=b.reduce((p,c)=>p+c.v,0),W=900,k=470/sa,h1=470,h2=sb*k;
  const s=svgOf('f4',0),y1=74,y2=y1+h1+66,yn=y2+h2+30;
  const lg=[[INK,'One of today’s five primes, or now inside one'],['#737373','Part now inside one'],[PALE,'Other contractors'],[RED,'Neo-primes']];let lx=0;
  lg.forEach(([c,n])=>{el('rect',{x:lx,y:2,width:16,height:16,fill:c},s);T(s,lx+23,16,n,{c:'n'});lx+=23+tw(n,15,400,1)+28;});
  const part=t=>/part/i.test(t.cls)||/General Motors/.test(t.n),inFive=t=>/whole|sold|part/i.test(t.cls);
  T(s,0,y1-14,'FY1991',{c:'h'});T(s,74,y1-14,`25 largest contractors hold ${sa.toFixed(0)}% of DoD prime contract dollars`,{c:'n'});
  squarify(a,0,y1,W,h1).forEach(t=>{const f=inFive(t);tile(s,t,part(t)?'#737373':f?INK:PALE,f?'#fff':INK,`<b>${t.n}, rank ${t.rank}</b>${t.v}% of FY1991 awards.${t.now?' '+t.deal+(t.yr?' ('+t.yr+')':'')+'. Now: '+t.now+'.':''}`);});
  T(s,0,y2-14,'FY2025',{c:'h'});T(s,74,y2-14,`25 largest contractors hold ${sb.toFixed(0)}%, today’s five primes ${b.filter(t=>t.five).reduce((p,c)=>p+c.v,0).toFixed(0)}%`,{c:'n'});
  squarify(b,0,y2,W,h2).forEach(t=>tile(s,t,t.five?INK:PALE,t.five?'#fff':INK,`<b>${t.n}</b>$${t.usd.toFixed(1)}B, ${t.v}% of FY2025 contract obligations.`));
  T(s,0,yn+20,'Neo-primes in FY2025, same scale',{c:'nb'});let x=250;const pp=W*k; 
  DATA.neo.forEach(n=>{const side=Math.sqrt(n.v*W*470/sa),g=el('g',{},s);el('rect',{x,y:yn+4,width:side,height:side,fill:RED},g);T(g,x+side+8,yn+19,n.n,{c:'nb'});T(g,x+side+8,yn+37,`${n.v.toFixed(2)}%, rank ${n.rank}`,{c:'n'});hover(g,`<b>${n.n}</b>$${n.usd.toFixed(2)}B in FY2025, rank ${n.rank}.`);x+=side+160;});
  const H=yn+62;s.setAttribute('viewBox',`0 0 900 ${H}`);s.setAttribute('height',H);}
FIGS.f1=()=>lanes('f1',LANES,[[INK,'Main instrument'],[SOFT,'Also in use'],[RED,'Direct stakes since 2025']]);
const ELANES=[
 ['Producer','The state owns the plant',[[1909,1933,0],[1933,1973,1],[1973,2026,0]],[[1909,'federal dams','Federal Reclamation dams sell surplus hydropower.'],[1933,'Tennessee Valley Authority','First federal producer at scale.']]],
 ['Patron','The state pays others for research',[[1946,1973,0],[1973,2005,1],[2005,2026,0]],[[1973,'oil shock','Civilian energy research budgets rise, then fall.']]],
 ['Customer','The state buys the product',[[1947,1970,0]],[[1947,'uranium purchases','The Atomic Energy Commission bought uranium from 1947 to 1970, for most of that time as the only legal buyer.']]],
 ['Creditor','The state lends to firms',[[1935,1973,0],[1973,2005,0],[2005,2026,1]],[[1935,'rural electric loans','Rural Electrification Administration.'],[2005,'DOE loans','Loan guarantees under the Energy Policy Act of 2005.']]],
 ['Shareholder','The state owns part of the firm',[[2025,2026,2]],[[2025,'Lithium Americas','Warrants for 5% of the company and 5% of its joint venture.']]]];
FIGS.f7=()=>lanes('f7',ELANES,[[INK,'Main instrument'],[SOFT,'Also in use'],[RED,'Direct stakes since 2025']],1);
const OWN=[
 ['Plants the state owned',[
  ['Springfield Armory, rifles',1794,1968,'p'],['Navy yards, warships',1800,1970,'p','about 1800 to 1970'],['Watervliet Arsenal, cannon',1813,2026,'p'],['Naval oil reserves',1912,2015,'p','about 1912 to 2015'],['Naval Aircraft Factory',1917,1945,'p','1917 to about 1945'],['Muscle Shoals nitrate plants',1917,1933,'p'],['Helium program',1925,2024,'p'],['Aluminum and aircraft engine plants',1940,1945,'p'],['Synthetic rubber plants',1941,1955,'p'],['Army ammunition plants',1941,2026,'p'],['Air Force Plant 4, aircraft',1942,2026,'p'],['Lima tank plant',1942,2026,'p','World War II to now'],['Nuclear weapons complex',1946,2026,'p'],['Air Force Plant 44, missiles',1951,2026,'p']]],
 ['Shares the state held in private firms',[
  ['Preferred stock in 4,202 banks',1933,1945,'r'],['General Aniline & Film, seized in wartime',1942,1965,'r'],['Conrail, railroad',1976,1987,'r'],['Chrysler, warrants',1980,1983,'r'],['Gazelle Microcircuits, chips',1990,1991,'e'],['Airlines, warrants',2002,2005,'r'],['General Motors and Chrysler',2009,2013,'r'],['Yellow, trucking',2020,2023,'r'],
  ['U.S. Steel, golden share',2025,2026,'g'],['MP Materials, rare earths',2025,2026,'e'],['Intel, chips',2025,2026,'e'],['Lithium Americas',2025,2026,'e'],['Trilogy Metals',2025,2026,'e'],['xLight, chip tools',2025,2026,'e'],['Vulcan Elements, magnets',2025,2026,'o','2025, letter of intent'],['L3Harris rocket motors',2026,2026,'e'],['Nine quantum firms',2026,2026,'o','2026, partly closed'],['Neros, drones',2026,2026,'o','2026, company claim']]]];
FIGS.f6=()=>{const s=svgOf('f6',0),L=470,R=894,brk=1930,bx=L+120,X=y=>y<=brk?L+(y-1790)/(brk-1790)*(bx-L):bx+(y-brk)/(2027-brk)*(R-bx),rh=23;let y=0;
  const grid=[1800,1850,1900,1940,1960,1980,2000,2020];
  OWN.forEach(([title,rows],pi)=>{el('line',{x1:0,x2:900,y1:y+2,y2:y+2,stroke:INK,'stroke-width':2.5},s);T(s,0,y+25,title,{c:'h'});y+=34;
    if(pi){let lx=0;[['e','Strategic stake'],['r','Rescue or wartime seizure'],['g','Veto share only'],['o','Not closed or not confirmed']].forEach(([k,n])=>{own(s,k,lx,y+3,14);T(s,lx+21,y+15,n,{c:'n'});lx+=21+tw(n,15,400,1)+24;});y+=30;}
    const y0=y;grid.forEach(g=>el('line',{x1:X(g),x2:X(g),y1:y0,y2:y0+rows.length*rh+4,stroke:'#dcdcdc'},s));
    rows.forEach(([n,a,b,k,lab])=>{const g=el('g',{},s),d=lab||(b===2026?(a===2026?'2026':a+' to now'):a+' to '+b);T(g,0,y+17,n,{c:'nb'});T(g,300,y+17,d,{c:'n',fill:INK2});
      const e=X(b===2026?2027:b),w=Math.max(b===2026?13:8,e-X(a));own(g,k,b===2026?R-w:X(a),y+5,w);hover(g,`<b>${n}</b>${d}`);y+=rh;});y+=4;
    el('line',{x1:L,x2:R,y1:y,y2:y,stroke:INK,'stroke-width':1.5},s);grid.forEach(g=>T(s,X(g),y+19,g,{a:'middle',c:'n'}));
    [-3,4].forEach(d=>el('line',{x1:bx+d-4,x2:bx+d+4,y1:y+7,y2:y-7,stroke:INK,'stroke-width':1.5},s));y+=42;});
  s.setAttribute('viewBox',`0 0 900 ${y-14}`);s.setAttribute('height',y-14);};
function own(p,k,x,y,w){const h=14;if(k==='o')el('rect',{x:x+1,y:y+1,width:w-2,height:h-2,fill:'#fff',stroke:RED,'stroke-width':2},p);
  else{el('rect',{x,y,width:w,height:h,fill:k==='p'?INK:k==='r'?MID:k==='g'?'#fff':RED,stroke:k==='g'?INK:'none','stroke-width':k==='g'?1.5:0},p);if(k==='g')el('path',{d:`M${x} ${y+h}L${x+w} ${y}V${y+h}Z`,fill:INK},p);}}
FIGS.f5=()=>{const H=772,s=svgOf('f5',H),L=48,R=740,top=46,bot=330,X=y=>L+(y-2010)/15*(R-L),Y=v=>bot-v/2*(bot-top);
  [0,.5,1,1.5,2].forEach(v=>{el('line',{x1:L,x2:R,y1:Y(v),y2:Y(v),stroke:v?'#dcdcdc':INK,'stroke-width':v?1:2.5},s);T(s,L-10,Y(v)+5,v===2?'$2B':v,{a:'end',c:'n'});});
  [2010,2015,2020,2025].forEach(y=>{el('line',{x1:X(y),x2:X(y),y1:bot,y2:bot+7,stroke:INK,'stroke-width':1.5},s);T(s,X(y),bot+26,'FY'+y,{a:'middle',c:'k'});});
  const st={SpaceX:{stroke:RED,'stroke-width':3.5},Palantir:{stroke:INK,'stroke-width':2.5},Anduril:{stroke:MID,'stroke-width':2.5,'stroke-dasharray':'7 4'}},off={SpaceX:5,Palantir:5,Anduril:9};
  for(const k in st){const P=DATA.neoSeries[k].filter(p=>p[1]>0.0005);el('path',{d:P.map((p,i)=>(i?'L':'M')+X(p[0])+' '+Y(p[1])).join(' '),fill:'none','stroke-linejoin':'round',...st[k]},s);
    P.forEach(p=>{const g=el('g',{},s);el('rect',{x:X(p[0])-4,y:Y(p[1])-4,width:8,height:8,fill:st[k].stroke},g);el('rect',{x:X(p[0])-10,y:Y(p[1])-10,width:20,height:20,fill:'transparent'},g);hover(g,`<b>${k}, FY${p[0]}</b>$${p[1].toFixed(2)}B`);});
    const e=P[P.length-1];T(s,R+14,Y(e[1])+off[k],`${k} $${e[1].toFixed(2)}B`,{c:'k',fill:k==='SpaceX'?RED:k==='Anduril'?INK2:INK});}
  T(s,0,20,'The neo-primes, FY2010 to FY2025',{c:'h'});
  const t2=414,x0=150,W=600,rows=[['Anduril',DATA.neo.find(n=>n.n==='Anduril').usd*1000,1],...DATA.next.map(r=>[r[0],r[1],0])];
  el('line',{x1:0,x2:900,y1:t2-30,y2:t2-30,stroke:INK,'stroke-width':1},s);T(s,0,t2-4,'The next wave, FY2025, compared with Anduril',{c:'h'});
  rows.forEach(([n,v,ref],i)=>{const y=t2+14+i*31,w=v/463*W,g=el('g',{},s);T(g,0,y+16,n,{c:'nb',fill:ref?INK2:INK});if(w>0)el('rect',{x:x0,y,width:Math.max(1.5,w),height:20,fill:ref?MID:INK},g);
    T(g,x0+Math.max(w,0)+8,y+16,n==='Saronic'?'none found, but about $197M through an other transaction':v===0?'none found':v<1?'$'+v.toFixed(1)+'M':'$'+Math.round(v)+'M',{c:'n',fill:ref?INK2:INK});hover(g,`<b>${n}, FY2025</b>${v?'$'+v.toFixed(1)+'M in DoD contract obligations':'No DoD contract obligations found under this name'}`);});
  el('line',{x1:x0,x2:x0,y1:t2+8,y2:t2+14+rows.length*31,stroke:INK,'stroke-width':1.5},s);};

export async function mount(){
  await Promise.all(['400 15px Archivo','700 15px Archivo','800 17px Archivo','400 15px "Archivo Narrow"','700 15px "Archivo Narrow"'].map(f=>document.fonts.load(f)));
  for(const fig of document.querySelectorAll('figure[data-fig]')){const k='f'+fig.dataset.fig,img=fig.querySelector('img');if(!FIGS[k]||!img)continue;
    const s=document.createElementNS(NS,'svg');s.id='fig-'+k;s.setAttribute('role','group');s.setAttribute('class','k-'+k);s.setAttribute('aria-label',img.alt);
    img.before(s);try{FIGS[k]();img.remove();if(k==='f6')s.querySelectorAll('g.hot').forEach(g=>{const b=g.getBBox();g.prepend(el('rect',{x:b.x,y:b.y,width:b.width,height:b.height,fill:'transparent'}));});}catch(e){s.remove();console.error('figure '+k,e);}}
  document.addEventListener('scroll',()=>{tip.style.display='none';},{passive:true});
  document.documentElement.dataset.figs='ready';
}
