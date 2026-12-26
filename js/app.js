/* Puts it together: carrying rooms in and out, walking, standing in front of a painting, the scrolls and their pebbles, the hidden things, and the sound. */
{
const $=i=>document.getElementById(i),root=document.documentElement,{clamp,mix}=Walk,cv=$('cave'),N=PLACES.length,L=World.L;
const calm=matchMedia('(prefers-reduced-motion:reduce)'),coarse=matchMedia('(pointer:coarse)').matches,small=coarse||Math.min(screen.width||9e3,screen.height||9e3)<600;
const V=PLACES.map(p=>Object.fromEntries(p.ctl.map(c=>[c.k,c.v]))),IX=Object.fromEntries(PLACES.map((p,i)=>[p.key,i]));
let gl=null,S=null,F=null,Row=null,W=0,H=0,ratio=1,up=false;
let foc=-1,fn=0,fill=false,pan=0,panGoal=0,cam=null,from=null,moveT=1,moveLen=1.4;
let lit=Array(N).fill(0),dim=Array(N).fill(1),T=4,moving=!calm.matches,snd=null,actx=null,last=0,ready=false,lightOn=0,idle=0,stopped=false,walked=0,here0=0;
let mouth=null,coming=null,gk='';// the mouth of the cave, the walk in, which picture of it fits this screen
let look=[0,0],lookGoal=[0,0],spotOn=0,spotAt=null,push=0,cutting=false,talking=false;
const keys=new Set(),say=t=>{$('say').textContent=t},wait=ms=>new Promise(r=>setTimeout(r,ms));

/* ---------- fetching ---------- */
const base=new URL('.',document.baseURI).href,at=n=>base+n+(MARK[n]?'?'+MARK[n]:''),got={},need=['look/grain.jpg','look/scratches.webp'];let first=0;
const progress=()=>{if(ready)return;let a=0,b=0;for(const k of need){b+=SIZES[k];a+=Math.min(got[k]||0,SIZES[k])}const v=b?a/b:0;arrived=v;root.style.setProperty('--near',v.toFixed(3));$('gate').setAttribute('aria-busy','true')};let arrived=0;
// every file gets three tries before it counts as lost
async function bytes(name){for(let n=0;;n++)try{const r=await fetch(at(name));if(!r.ok)throw Error(name+' '+r.status);if(!r.body||ready)return new Uint8Array(await r.arrayBuffer());const rd=r.body.getReader(),out=[];let k=0;for(;;){const{done,value}=await rd.read();if(done)break;out.push(value);k+=value.length;got[name]=k;progress()}const b=new Uint8Array(k);let o=0;for(const c of out){b.set(c,o);o+=c.length}return b}catch(e){if(n===2)throw e;await wait(700*3**n)}}
// pictures are unpacked off the main thread where the browser can
const picture=async name=>{const b=new Blob([await bytes(name)],{type:name.endsWith('webp')?'image/webp':'image/jpeg'});if(window.createImageBitmap)try{return await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'})}catch{}
  const url=URL.createObjectURL(b),im=new Image();im.src=url;await im.decode();URL.revokeObjectURL(url);return im};

/* ---------- the easel: a worker that opens paintings and rooms ---------- */
const P=PLACES.map(()=>({state:'asleep',glow:null,la:null,busy:0,since:9,spare:null,tries:0}));
let hand=null;
function easel(){const local=async()=>{const pending=[];hand=m=>pending.push(m);const add=s=>new Promise((y,n)=>{const e=document.createElement('script');e.src=s;e.onload=y;e.onerror=n;document.head.append(e)});await add('js/paintings.js?c8052466');await add('js/slots.js?43776dd6');await add('js/easel.js?ca9c1da5');const h=Easel(m=>queueMicrotask(()=>heard(m)),Paintings,Slots,base,MARK);hand=h;pending.forEach(h)};
  try{const w=new Worker('js/easel.js?ca9c1da5');let alive=false;w.onmessage=e=>{alive=true;heard(e.data)};w.onerror=e=>{e.preventDefault?.();if(!alive){w.terminate();local().then(()=>{P.forEach((p,i)=>{if(p.state==='waking')hand({do:'wake',i,key:PLACES[i].key})});for(const b in asked)hand({do:'room',b:+b})}).catch(()=>{})}};w.postMessage({base,mark:MARK});hand=m=>w.postMessage(m,m.out?[m.out.buffer]:[])}catch{local()}}
function heard(m){
  if(m.is==='room'){asked[m.b]?.[0](m);delete asked[m.b];return}if(m.is==='noroom'){asked[m.b]?.[1](Error(m.why));delete asked[m.b];return}
  const p=P[m.i];
  if(m.is==='awake'){if(p.state!=='waking')return hand({do:'sleep',i:m.i});p.W=m.W;p.H=m.H;p.busy=0;p.since=9;if(S)later(()=>{if(p.state==='waking'){S.setMap(m.i,m.W,m.H,m.la);p.state='awake'}});else{p.la=m.la;p.state='awake'}}
  else if(m.is==='lost'){if(++p.tries<2){setTimeout(()=>hand({do:'wake',i:m.i,key:PLACES[m.i].key}),900);return}p.state='lost';if(foc===m.i)lost(m.i)}
  else if(p.state==='awake'){p.busy=0;p.glow=m.glow;if(S&&!stopped)S.setColors(m.i,m.out);else p.out=m.out;p.spare=S?m.out:null}}
const wake=i=>{const p=P[i];if(p.state==='asleep'){p.state='waking';hand({do:'wake',i,key:PLACES[i].key})}};
const rest=i=>{const p=P[i];if(p.state==='awake'){p.state='asleep';p.tries=0;p.spare=p.la=p.out=null;p.busy=0;S?.sleep(i);hand({do:'sleep',i})}};
const paint=i=>{const p=P[i];if(p.state!=='awake'||p.busy)return;p.busy=1;p.since=0;const out=p.spare;p.spare=null;hand({do:'light',i,t:T,c:V[i],out})};

/* ---------- rooms: away, coming, here. Only the ones around you are kept ---------- */
const R=PLACES.map(()=>({state:'away',used:0,tried:-1e9})),asked={},todo=[];
const later=f=>{if(lightOn&&!stopped)todo.push(f);else f()}; // big uploads go one to a frame, so no step stumbles
function carry(b){const r=R[b];if(r.state!=='away')return r.when;r.state='coming';r.tried=performance.now();const f=n=>picture('room/'+n+b+'.jpg');
  const shape=new Promise((y,n)=>{asked[b]=[y,n];hand({do:'room',b})}).then(m=>{got['room/room'+b+'.bin']=SIZES['room/room'+b+'.bin'];progress();return m});
  return r.when=Promise.all([shape,f('relief'),f('stone'),f('reach'),picture('paint/'+PLACES[b].key+'.jpg')]).then(([m,relief,stone,reach,still])=>new Promise(y=>{later(()=>S.addRoom(b,m));later(()=>S.setRoomTex(b,'relief',relief));later(()=>{S.setRoomTex(b,'stone',stone);S.setRoomTex(b,'reach',reach)});later(()=>{S.setStill(b,still);S.openRoom(b);r.state='here';r.used=performance.now();y(true)})})).catch(e=>{r.state='away';console.warn('room',b,e);return false})}
function letGo(b){S.dropRoom(b);rest(b);R[b].state='away';R[b].when=null}
const KEEP=small?4:6;
function tend(){if(!S||!F||!ready||cutting)return;const now=performance.now(),z=foc>=0?PLACES[foc].pos[2]+fn*L:coming||!lightOn?here0*L+1.4:F.me.z,m=Row.slot(z),u=z/L-m,ahead=u>.45||foc<0&&Math.cos(F.me.h)>0?1:-1,want=[m,m+ahead,m-ahead,m+2*ahead].slice(0,small?3:4).map(n=>Row.of(n)),ring=[...new Set(want)];
  Row.trim(m);for(const b of ring)R[b].used=now;
  let busy=R.filter(r=>r.state==='coming').length;for(const b of ring)if(busy<2&&R[b].state==='away'&&now-R[b].tried>4000){carry(b);busy++}
  const have=R.map((r,b)=>[r.used,b]).filter(([,b])=>R[b].state==='here');if(have.length>KEEP){const old=have.filter(([,b])=>!ring.includes(b)).sort((a,b)=>a[0]-b[0])[0];if(old)letGo(old[1])}
  // paintings: the one in this room first, then the neighbours; the rest go back to sleep
  const close=[...new Set([foc>=0?foc:want[0],...(foc>=0&&!lightOn?[]:want.slice(0,3))])];if(!P.some(p=>p.state==='waking')){const n=close.find(b=>P[b].state==='asleep'&&R[b].state==='here');if(n!==undefined&&(lightOn||n===first))wake(n)}
  P.forEach((p,b)=>{if(p.state==='awake'&&!ring.includes(b))rest(b)})}

/* ---------- light the paintings throw ---------- */
function glow(on){for(const i of on){const g=P[i].glow,k=lit[i]*dim[i],pl=PLACES[i];pl.lit=Math.min(1,k);const m=[0,0,0];let A=0;const at=(z,q)=>g?g[z*3+q]:pl.light[z][q];for(let z=0;z<6;z++)for(let q=0;q<3;q++)A+=at(z,q)/18;
  const ex=1.42/(1+A*14)*32*k,rich=1+.6*Math.min(1,.045/A); // eyes adjust: a bright sky doesn't burn the stone
  for(let z=0;z<6;z++){const l=(at(z,0)+at(z,1)+at(z,2))/3;for(let q=0;q<3;q++){const v=Math.max(0,l+(at(z,q)-l)*rich)*ex;S.glow[i*18+z*3+q]=v;m[q]+=v/6}}S.mean.set(m,i*3)}}
let tintAt=0;function tint(i,now){if(now-tintAt<120)return;tintAt=now;const m=S.mean.subarray(i*3,i*3+3),a=Math.max(...m,.02),k=clamp(.45+a*.22,.45,1);root.style.setProperty('--glow',`rgb(${[...m].map(v=>Math.round(255*Math.pow(v/a,.6)*k)).join(' ')})`)}

/* ---------- going to a painting ---------- */
const room=()=>{const s=$('scroll');if(up){const h=s.hidden?H*.5:Math.min(H*.58,s.offsetHeight||H*.5);return[10,52,W-10,Math.max(H*.32,H-h-46)]}const x=s.hidden?W-Math.min(430,W*.4):s.offsetLeft;return[Math.max(18,W*.03),H*.06,x-Math.max(16,W*.02),H*.94]};
const frame_=()=>{const c=Walk.stand(F.hung(fn),W,H,fill?[0,0,W,H]:room(),fill,pan);frame_.slack=c.slack;return c};
const depart=len=>{from=cam&&{...cam};moveT=from?0:1;moveLen=len};
async function dark(f){if(cutting)return;cutting=true;const v=$('veil');v.classList.add('cut');await wait(calm.matches?120:330);const slow=setTimeout(()=>caption('…'),700);try{await f()}finally{clearTimeout(slow);await wait(60);v.classList.remove('cut');cutting=false;markAt=0}}
// walk there; if it is far, let the dark take the long part of it
function go(i,n){if(i<0||cutting||foc===i&&(n===undefined||n===fn))return;if(!S)return flat(i);begun();push=0;shutNote(false);const m=Row.slot(F.me.z);n=n??Row.find(i,m,1);if(foc>=0)leave(false,true);F.me.left=null;
  const face=()=>{const p=F.hung(n).pos;F.me.h=F.headTo(p[0],p[2])},there=n!==null&&R[i].state==='here',s=there&&F.before(n),d=there?Math.hypot(s[0]-F.me.x,s[1]-F.me.z):99;
  if(there&&d<11&&moving&&!calm.matches){F.follow(s[0],s[1],n);return}
  return dark(async()=>{F.stop();if(!there){if(!await carry(i)){caption('That room could not be carried in. Try again in a moment.',4000);return}while(R[i].state!=='here'){todo.shift()?.();await wait(5)}if(n===null){n=Row.jump(i);here0=n;turns.clear()}}
    const s=F.before(n);cam=null;moveT=1;if(!moving||calm.matches){F.put(s[0],s[1]);face();tend();settle(n,true);return}
    const z=clamp(s[1]-4.4,n*L+.6,n*L+L-.6);F.put(F.path(z),z,0);F.me.h=F.headTo(s[0],s[1]);wake(i);F.follow(s[0],s[1],n)})}
let rollT=0;
function settle(n,quick){const i=Row.of(n);foc=i;fn=n;fill=false;pan=panGoal=0;push=0;clearTimeout(rollT);S.egg=null;document.body.classList.add('at');$('leave').hidden=true;fillScroll(i);const s=$('scroll');s.style.setProperty('--h','0px');s.hidden=false;if(quick){cam=null;moveT=1}else depart(1.5);
  rollT=setTimeout(()=>{unroll($('scroll'),true);$('name').focus({preventScroll:true});say(PLACES[i].name)},quick?60:450);hash(PLACES[i].id);wake(i);mark()}
// step back from it: a couple of steps, eyes turning on along the cave
function leave(focus=true,going=false){if(foc<0)return;const i=foc,me=F.me;clearTimeout(rollT);unroll($('scroll'),false);rollT=setTimeout(()=>{$('scroll').hidden=true},calm.matches?20:800);foc=-1;fill=false;$('leave').hidden=true;document.body.classList.remove('at','still');hash('');me.left=fn;mark();
  if(!going){const p=F.hung(fn).pos,l=Math.hypot(me.x-p[0],me.z-p[2]),bx=me.x+(me.x-p[0])/l*1.3,bz=me.z+(me.z-p[2])/l*1.3,to=F.clear(bx,bz)?[bx,bz]:[F.path(me.z-.6),me.z-.6];me.h=F.headTo(p[0],p[2]);if(moving&&!calm.matches){depart(1.5);F.put(to[0],to[1],me.h+Walk.turnTo(me.h,Math.atan2(F.path(to[1]+4)-to[0],4))*.55)}else F.put(to[0],to[1],me.h);if(focus)$('marks').children[i]?.focus({preventScroll:true})}}
function sit(v){if(foc<0||fill===v)return;fill=v;pan=panGoal=0;idle=0;clearTimeout(rollT);if(v){unroll($('scroll'),false);rollT=setTimeout(()=>{if(fill)$('scroll').hidden=true},900);$('leave').hidden=false;$('leave').focus({preventScroll:true});if(!document.fullscreenElement)root.requestFullscreen?.()?.catch?.(()=>{});say('The painting fills the screen. Press Escape to go back.')}
  else{$('leave').hidden=true;document.body.classList.remove('still');$('scroll').hidden=false;rollT=setTimeout(()=>{unroll($('scroll'),true);$('fill').focus({preventScroll:true})},600);if(document.fullscreenElement)document.exitFullscreen?.()?.catch?.(()=>{})}depart(1.6)}
let mine='';const hash=h=>{mine=h?'#'+h:'';try{history.replaceState(null,'',mine||location.pathname+location.search)}catch{}};
const byHash=()=>PLACES.findIndex(p=>'#'+p.id===location.hash);
addEventListener('hashchange',()=>{const i=byHash();if(lightOn&&i>=0&&location.hash!==mine&&i!==foc)go(i)});
const begun=()=>{if(walked++===0)setTimeout(()=>$('hint').classList.add('gone'),2500)};

/* ---------- the scrolls ---------- */
const nameOf=(c,v)=>{const x=v/(c.max||1);return c.w[x<.02?0:x>.98?5:1+Math.min(3,Math.floor(x*4))]};
function lost(i){$('controls').hidden=true;$('lost').hidden=false;if(!$('scroll').hidden)unroll($('scroll'),true)}
function fillScroll(i){const w=PLACES[i];$('name').textContent=w.name;$('by').textContent=w.by;$('about').textContent=w.about;$('lost').hidden=true;$('controls').hidden=false;if(P[i].state==='lost')lost(i);
  $('controls').replaceChildren(...w.ctl.map(c=>{const max=c.max||1,e=document.createElement('div');e.className='ctl';e.tabIndex=0;e.id='c-'+c.k;e.setAttribute('role','slider');e.setAttribute('aria-label',c.label);e.setAttribute('aria-valuemin',0);e.setAttribute('aria-valuemax',100);
    e.innerHTML=`${Marks.svg(c.mark)}<div class="l"><b></b><span></span></div><div class="line"><i></i><u></u></div>`;e.querySelector('b').textContent=c.label;const line=e.querySelector('.line'),word=e.querySelector('span');
    const show=()=>{const v=V[i][c.k]/max,n=nameOf(c,V[i][c.k]);e.style.setProperty('--v',v);if(word.textContent!==n)word.textContent=n;e.setAttribute('aria-valuenow',Math.round(v*100));e.setAttribute('aria-valuetext',n)};
    const set=x=>{V[i][c.k]=clamp(x)*max;show();P[i].since=9};
    const at=ev=>{const r=line.getBoundingClientRect();return(ev.clientX-r.left-15)/Math.max(1,r.width-30)};let id=null,x0=0,y0=0,held=false;
    e.onpointerdown=ev=>{if(ev.button)return;id=ev.pointerId;x0=ev.clientX;y0=ev.clientY;held=ev.pointerType==='mouse';if(held){e.setPointerCapture(id);e.classList.add('held');set(at(ev))}};
    e.onpointermove=ev=>{if(ev.pointerId!==id)return;if(!held&&Math.abs(ev.clientX-x0)>5&&Math.abs(ev.clientX-x0)>Math.abs(ev.clientY-y0)){held=true;e.setPointerCapture(id);e.classList.add('held')}if(held)set(at(ev))};
    e.onpointerup=ev=>{if(ev.pointerId===id&&!held&&Math.hypot(ev.clientX-x0,ev.clientY-y0)<8)set(at(ev));id=null;e.classList.remove('held');snd?.tap?.()};e.onpointercancel=()=>{id=null;e.classList.remove('held')};
    e.onkeydown=ev=>{const s={ArrowRight:.05,ArrowUp:.05,ArrowLeft:-.05,ArrowDown:-.05,PageUp:.2,PageDown:-.2}[ev.key];if(s)set(V[i][c.k]/max+s);else if(ev.key==='Home')set(0);else if(ev.key==='End')set(1);else return;ev.preventDefault();ev.stopPropagation()};
    show();return e}))}
const unroll=(s,v)=>{if(v){s.hidden=false;const h=s.querySelector('.words').offsetHeight;s.getBoundingClientRect();s.style.setProperty('--h',h+'px')}else s.style.setProperty('--h','0px')};
// the tale at the way in
let taleT=0,backTo=null,inkOn=0;
function tale(v){const t=$('tale');clearTimeout(taleT);if(v){if(talking)return;talking=true;backTo=document.activeElement;shutNote(false);F?.stop();push=0;keys.clear();t.style.setProperty('--h','0px');t.hidden=false;taleT=setTimeout(()=>{unroll(t,true);$('tname').focus({preventScroll:true})},60)}
  else if(talking){talking=false;inkOn=0;t.style.removeProperty('--ink');unroll(t,false);taleT=setTimeout(()=>{t.hidden=true},calm.matches?20:900);(backTo?.isConnected&&!backTo.hidden?backTo:$('abt')).focus?.({preventScroll:true})}}
// its title is written in the same paint as the walls
function inkLoop(){if(!inkOn)return;const now=performance.now(),a=Math.max(0,Math.min(1,(inkOn-now)/1000));if(!a||!talking){inkOn=0;$('tale').style.removeProperty('--ink');return}$('tale').style.setProperty('--ink',`color-mix(in srgb,hsl(${Math.round(now*.05)%360} 62% 27%) ${Math.round(a*100)}%,#24160b)`);requestAnimationFrame(inkLoop)}
$('abt').onclick=()=>tale(true);$('shut').onclick=()=>tale(false);
$('ink').onclick=()=>{const was=inkOn;inkOn=performance.now()+9000;if(!was)inkLoop()};
let snuffed=false;$('burn').onclick=()=>{snuffed=!snuffed;$('singed').hidden=!snuffed;const t=$('tale');t.style.setProperty('--h',t.querySelector('.words').offsetHeight+'px');say(snuffed?'The torches are out.':'The torches are lit.')};
$('tale').addEventListener('keydown',e=>{if(e.key!=='Tab')return;const f=[...$('tale').querySelectorAll('button,a[href]')].filter(x=>!x.hidden),a=f[0],b=f[f.length-1];if(e.shiftKey&&(document.activeElement===a||document.activeElement===$('tname'))){b.focus();e.preventDefault()}else if(!e.shiftKey&&document.activeElement===b){a.focus();e.preventDefault()}});

/* ---------- hidden things ---------- */
const E=Object.fromEntries(EGGS.map(e=>[e.k,e])),CELLS={handle:[0,0,1,.25],groundwork:[0,.25,.25,.25],paper:[.25,.25,.25,.25],prompt:[.5,.25,.25,.25],tally:[.75,.25,.25,.25],compass:[0,.5,.25,.25],porch:[.25,.5,.25,.25],eye:[.5,.5,.25,.25],home:[.75,.5,.25,.25]};
$('feather').innerHTML=Marks.svg('feather');$('feather').href=E.feather.url;$('feather').setAttribute('aria-label',E.feather.name+', opens in a new tab');
// what can be pressed in the rooms around you
function eggs(){const m=Row.slot(F.me.z),out=[];for(let n=m-1;n<=m+1;n++){const r=S.rooms[Row.of(n)];if(!r)continue;const h=r.hd,z=n*L,add=(k,p,r)=>out.push({k,n,p,r,w:[p[0],p[1],p[2]+z]});for(const e of h.eggs)add(e.k,e.p,e.w*(e.k==='handle'?.40:.52));for(const k of['hands','elephants'])if(h.extra[k])for(const q of h.extra[k])add(k,q,q[3]*.5);if(h.spot.pots)add('pots',[h.spot.pots[0],h.spot.pots[1]+.05,h.spot.pots[2]],.55);const t=h.flames[0].p;add('torch',[t[0],t[1]+.05,t[2]],.36)}return out}
const under_=(d,far=7.2)=>{let best=null,bt=far;for(const e of eggs()){const v=e.w.map((c,i)=>c-cam.eye[i]),t=v[0]*d[0]+v[1]*d[1]+v[2]*d[2];if(t<.3||t>bt)continue;const q=Math.hypot(v[0]-d[0]*t,(v[1]-d[1]*t)*(e.k==='handle'?2.6:1),v[2]-d[2]*t);if(q<e.r&&sees(e.w)){best=e;bt=t}}if(best)best.t=bt;return best};
const sees=p=>{const e=cam.eye,l=Math.hypot(p[0]-e[0],p[2]-e[2]),k=Math.max(0,1-.75/l);for(let t=.12;t<k;t+=.3/l){const x=mix(e[0],p[0],t),z=mix(e[2],p[2],t);if(F.floor(x,z)>-.4)return false}return true};
const blown=new Set(),calmT=new Map();
function press(e){begun();if(e.k==='torch'){blown.has(e.n)?blown.delete(e.n):blown.add(e.n);snd?.[blown.has(e.n)?'puff':'flare']?.();caption(blown.has(e.n)?'You blow it out.':'It catches again.',2200);return}
  if(e.k==='home')return home();
  if(E[e.k].kind==='play'){if(e.k==='pots'){snd?.bowls?.();caption(E.pots.text,2600)}else if(e.k==='hands'){snd?.hush?.();caption(E.hands.text,3000)}else{snd?.rumble?.();shake=calm.matches?0:1;caption(E.elephants.text,3000)}hot={...e,till:performance.now()+2600};return}
  note(e)}
let hot=null,shake=0;
// back out to the evening, and the start of the walk
let restAt=null;async function home(){if(cutting||coming||!lightOn)return;if(foc>=0)leave(false,true);F.stop();keys.clear();push=0;shutNote(false);snd?.tap?.();
  await dark(async()=>{const k=Gate.kind(W/H);if(S&&mouth!==0)try{gk=k;const g=await wayIn();if(!await carry(0))throw Error('room');while(todo.length)todo.shift()();mouth=g;door=true}catch(e){console.warn(e);caption('The way back is dark just now.',3000);return}
    clearTimeout(rollT);$('scroll').hidden=true;first=0;here0=Row.jump(0);turns.clear();calmT.clear();blown.clear();F.put(restAt.x,restAt.z+here0*L,restAt.h);F.me.p=restAt.p;F.me.left=null;cam=null;moveT=1;look=[0,0];came=false;walked=0;lightOn=0;lit.fill(0);S.spot[3]=0;S.egg=null;S.eggOn=0;over=close_=hot=null;hash('');
    document.body.classList.remove('lit','in','at','still');$('trail').hidden=true;$('hint').hidden=true;$('hint').classList.remove('gone');$('gate').hidden=false;$('gate').inert=false;$('gate').offsetWidth;$('gate').classList.remove('gone')});
  if(!lightOn){say('Zen Cave');$('enter').focus({preventScroll:true});tend()}}
$('home').onclick=home;
function note(e){const g=E[e.k],c=CELLS[e.k],m=$('nmark'),h=92,w=c[2]/c[3]*h;F.stop();push=0;keys.clear();$('nname').textContent=g.name;$('ntext').textContent=g.text;$('nopen').href=g.url;$('nopen').setAttribute('aria-label','Open '+g.name+' in a new tab');
  for(const p of['maskImage','webkitMaskImage'])m.style[p]=`url(${at('look/scratches.webp')})`;const s=Math.min(1,320/w);m.style.height=h*s+'px';m.style.width=w*s+'px';for(const p of['maskSize','webkitMaskSize'])m.style[p]=w*s/c[2]+'px '+h*s/c[3]+'px';for(const p of['maskPosition','webkitMaskPosition'])m.style[p]=-c[0]*w*s/c[2]+'px '+-c[1]*h*s/c[3]+'px';
  $('note').hidden=false;$('nname').focus({preventScroll:true});snd?.tap?.()}
function shutNote(focus=true){if($('note').hidden)return;$('note').hidden=true;if(focus)root.focus?.()}
$('nleave').onclick=()=>shutNote();$('nopen').onclick=()=>setTimeout(()=>shutNote(false),50);
let capT=0;function caption(t,ms=0){const h=$('here');clearTimeout(capT);h.textContent=t;h.classList.toggle('off',!t);shown=-2;held=true;if(ms)capT=setTimeout(()=>{held=false;markAt=0;shown=-3},ms);else held=true;say(t)}let held=false;

/* ---------- drawing ---------- */
const MOST=small?1.5e6:2.9e6;
let turned=0;function size(){const cw=innerWidth,ch=innerHeight;up=cw<760||cw/ch<1.02;document.body.classList.toggle('up',up);let r=Math.min(devicePixelRatio||1,up?2:1.75);r=Math.min(r,Math.sqrt(MOST/(cw*ch)))*ratio;W=cw;H=ch;if(S){cv.width=Math.round(cw*r);cv.height=Math.round(ch*r);const k=Gate.kind(cw/ch);if(mouth&&!lightOn&&k!==gk){const t=++turned;Promise.all(sides(k).map(face)).then(()=>{if(t===turned&&!lightOn)gk=k}).catch(()=>{})}}for(const s of[$('scroll'),$('tale')])if(!s.hidden&&s.style.getPropertyValue('--h')!=='0px'&&s.style.getPropertyValue('--h'))s.style.setProperty('--h',s.querySelector('.words').offsetHeight+'px');
  $('hint').textContent=coarse?'Slide up to walk. Slide across to look.':'Scroll to walk. Drag to look.'}
let sndAt=0,markAt=0,pace=1/60,beat=[],roomWas=null;const turns=new Map(),times=[];let top=1,topAt=0;
const eyes=()=>F.eyes(W/H,look[0],look[1],calm.matches);
const wobble=(now,n,j)=>{const i=(n%50+50)%50*2.1+j*1.3;return moving?1+.10*Math.sin(now*.0081+i)*Math.sin(now*.0127+i)+.05*Math.sin(now*.023+i*5):1};
/* the way in. The passage is a room like the others, seen from its far end; what lies before it is a picture, laid over its own shape */
const sides=k=>[k,...Gate.STEPS.map(q=>k+q[0])],face=k=>Promise.all(['sky','fire','hole'].map(n=>picture(`gate/${k}-${n}.webp`))).then(([a,c,h])=>S.setGatePic(k,a,c,h));
let door=false,outdoors=0,blaze=1,glowT=0;// door: the passage is still behind the first room
const FI=1.15,DI=.36;const passage=()=>({n:here0-1,b:S.MOUTH,back:5.5});
const evening=(now,dt)=>{const w=moving?1+.09*Math.sin(now*.0061)*Math.sin(now*.0037+1.)+.06*Math.sin(now*.0143+2.)*Math.sin(now*.0021):1;glowT+=((ready?1.12:.3)*w-glowT)*(1-Math.exp(-dt*1.6))};
const scene_=z=>{outdoors=1-Gate.ss(z,-9.5,-3.5);blaze=1+.35*(1-Gate.ss(z,-3.2,.9));S.fireIn=FI*(1-Gate.ss(z,-2.6,1.2));S.dayIn=DI*(1-.7*Gate.ss(z,-6.5,-3));
  S.gate=z<Gate.GONE&&S.gateHas(gk)?{z0:here0*L,sky:1,fire:glowT,breeze:moving?1:0,mist:.3*(1-Gate.ss(z,-8.6,-6.4)),motes:glowT*.9*(1-Gate.ss(z,-7,-5)),layers:Gate.layers(z,gk)}:null};
// outside: the light breathes, the view leans a little towards your hand
function outside(now,dt){const g=mouth[gk],asp=W/H,e=k=>1-Math.exp(-dt*k),q=ptr||calm.matches?[0,0]:lookGoal;look[0]+=(q[0]-look[0])*e(1.6);look[1]+=(q[1]-look[1])*e(1.6);const b=moving?Math.sin(now*.00042):0,lean=up?.05:.16;
  cam={eye:[g.E[0]-look[0]*lean,g.E[1]+look[1]*.05+b*.012,g.E[2]+.10+b*.03+here0*L],at:null,tan:Gate.lens(g,asp),ox:0,oy:0,roll:0};cam.at=[0,1,2].map(k=>g.E[k]+(k===2?here0*L:0)+g.F[k]*7);
  evening(now,dt);scene_(-10.9);S.flick=(n,j)=>blaze*Math.min(1,glowT/1.12)*wobble(now,n,j);glow([first]);
  const p=P[first];p.since+=dt;if(p.state==='awake'&&(!p.glow||p.since>1.2))paint(first);// wake what is waiting inside before anyone sees it
  S.draw(cam,cv.width,cv.height,T,[passage(),{n:here0,b:first,first:true}]);}
// going in: one unbroken walk, from the stones outside to where your own feet take over. It moves the visitor's own body, so nothing changes hands at the end
let came=false;function walkIn(now,dt){const g=coming,r=g.way.step(dt,g.fast),q=g.way.pose(),me=F.me;g.t+=dt;evening(now,dt);if(r.foot)snd?.step(.8,false);
  me.x=q.x;me.z=q.z+here0*L;me.y=q.y-Walk.EYE;me.h=q.h;me.p=q.p;me.go=g.way.go;me.steps=g.way.steps;const c=eyes(),k=1-Gate.ss(g.t,0,1.5);c.tan=Gate.mix(g.tan,c.tan,Gate.ss(q.k,.10,.86));
  if(!g.off)g.off={eye:g.from.eye.map((v,i)=>v-c.eye[i]),dir:Walk.unit(g.from).map((v,i)=>v-Walk.unit(c)[i])};if(k>0){const d=Walk.unit(c);c.eye=c.eye.map((v,i)=>v+g.off.eye[i]*k);c.at=c.eye.map((v,i)=>v+(d[i]+g.off.dir[i]*k)*4)}
  g.cam=c;scene_(q.z);if(r.done){coming=null;came=true;S.gate=null;me.vx=me.vz=0;inside()}}
function frame(now){if(stopped)return;requestAnimationFrame(frame);const raw=(now-last)/1000||.016;last=now;if(document.hidden)return;beat.push(Math.min(.1,raw));if(beat.length>5)beat.shift();pace+=(beat.slice().sort((a,b)=>a-b)[beat.length>>1]-pace)*.35;const dt=pace; // an even stride: one late frame does not change the pace
  todo.shift()?.();
  if(moving)T+=dt;if(!lightOn){if(mouth&&S.gateHas(gk)&&F)outside(now,dt);return}const e=k=>1-Math.exp(-dt*k);pan+=(panGoal-pan)*e(5);for(const k of[0,1])look[k]+=((foc<0&&moving&&!ptr&&!talking?lookGoal[k]:0)-look[k])*e(2.4);
  // light: torches catch one after another, then the paintings, nearest first
  const me=F.me,m=foc>=0?fn:coming?here0:Row.slot(me.z),u=foc>=0||coming?.5:me.z/L-m,slots=[];for(let n=coming?m:m-1-(u<.45?1:0);n<=m+1+(u>.55?1:0);n++)if(!door||n>=here0)slots.push({n,b:Row.of(n),first:n===here0});const on=[...new Set(slots.map(s=>s.b))];
  if(lightOn){const s=(now-lightOn)/1000;S.flick=(n,j)=>{const c=calm.matches||coming||s>99?1:clamp((s-.3-Math.abs(n-here0)*.45)/.7),q=calmT.get(n)??1;return c*q*(foc>=0?.55:1)*blaze*wobble(now,n,j)};for(const{n,b}of slots){const g=snuffed||blown.has(n)?0:1;calmT.set(n,(calmT.get(n)??g)+(g-(calmT.get(n)??g))*e(g?3:9));const k=clamp((s-(coming||came?2.6:.9)-Math.abs(n-here0)*.5)/3.4);lit[b]=calm.matches?1:Walk.ease(k)*(1+.10*Math.sin(now*.02+b)*(1-k))}}
  for(const i of on)dim[i]+=((foc<0||foc===i?1:.32)-dim[i])*e(1.8);
  // feet. A finger that stays up after a swipe keeps you walking
  if(ptr&&ptr.touch&&ptr.m>8&&foc<0&&lightOn&&!talking){const up_=(ptr.y-ptr.ly)/H;if(Math.abs(up_)>.09)push=Math.abs(push)<.5||push*up_<0?.5*Math.sign(up_):push}
  if(coming){walkIn(now,dt)}else if(foc<0&&lightOn&&!cutting&&!talking){const k=n=>keys.has(n)?1:0;let f=k('f')-k('b');const s=k('r')-k('l');if(Math.abs(push)>.02&&!f){f=clamp(push*2.2,-1,1);const v=F.speed()*dt*Math.sign(push);push=Math.abs(v)>=Math.abs(push)?0:push-v;push*=1-e(.35)}else if(f)push=0;
    if((f||s)&&F.route)F.stop();if(f||s)shutNote(false);const r=S.rooms[Row.of(m)],w=r&&r.hd.pool,st=F.step(dt,{fwd:f,side:s,turn:k('q')-k('e'),fast:k('run'),hold:!!ptr&&ptr.m>8&&(!ptr.touch||now-ptr.turned<650)});if(st.step)snd?.step(st.step,!!w&&Math.hypot(me.x-w.x,me.z-m*L-w.z)<4);
    if(st.arrived){spotAt=null;if(st.arrived.n!==null)settle(st.arrived.n)}else if(st.near!==null&&f>0)settle(st.near);
    const q=Row.slot(me.z);if(roomWas!==null&&Math.abs(q-roomWas)===1){const a=Row.of(roomWas),b=Row.of(q);if(q>roomWas?a===N-1:a===0&&b<2){Row.rounds++;if(Row.rounds<4)caption(['You have been here before.','Here again.','There is no way out. There is no need of one.'][Row.rounds-1],3600)}}roomWas=q}
  const to=coming?coming.cam:foc<0?eyes():frame_();if(shake>0){shake=Math.max(0,shake-dt*.8);to.eye[1]+=Math.sin(now*.06)*.012*shake;to.roll=(to.roll||0)+Math.sin(now*.043)*.004*shake}if(moveT<1){moveT=Math.min(1,moveT+dt/moveLen);cam=Walk.between(from,to,moveT)}else cam=to;
  for(const s of slots){const h=F.hung(s.n),w=foc>=0&&s.n===fn?Walk.stand(h,W,H,[0,0,W,H],1).turn:Walk.nod(h,cam.eye),t=turns.get(s.n)??0;s.turn=t+(w-t)*(moving?e(1.7):1);turns.set(s.n,s.turn)}if(turns.size>40)for(const n of turns.keys())if(Math.abs(n-m)>4){turns.delete(n);calmT.delete(n)}
  // only the painting nearest you moves at full speed
  for(const{n,b}of slots){const p=P[b];if(n!==slots.find(s=>s.b===b).n)continue;p.since+=dt;if(p.state!=='awake'||!lightOn)continue;const near=n===(foc>=0?fn:m);if(p.since>5||moving&&!talking&&p.since>(near?.031:.6)||moving&&talking&&p.since>.12&&near)paint(b)}
  const a=foc>=0?1:0;S.air+=((a?.0030:.0055)-S.air)*e(1.4);S.dust+=((a?.12:1)-S.dust)*e(1.4);
  spotOn+=((spotAt?1:0)-spotOn)*e(7);if(spotAt)S.spot=[...spotAt,spotOn*(F.route?1.5:1)];else S.spot[3]=spotOn;
  // something that can be pressed glows when you point at it, and very faintly when you stand close
  if(hot&&now>hot.till)hot=null;let g=hot||over,ge=hot?1.5:over?1:0;if(!g&&foc<0&&lightOn&&!talking&&!coming&&now-hintAt>240){hintAt=now;close_=null;let bd=4.2;for(const q of eggs()){const d=Math.hypot(q.w[0]-cam.eye[0],q.w[2]-cam.eye[2]);if(q.k!=='torch'&&d<bd){bd=d;close_=q}}}if(!g&&foc<0&&close_){g=close_;ge=.16+.10*Math.sin(now*.0021)}
  if(g&&(!S.egg||S.egg.n!==g.n||S.egg.k!==g.k)&&S.eggOn<.03)S.egg={n:g.n,k:g.k,p:g.p,r:Math.max(.45,g.r*(g.k==='handle'?1.6:1.15))};const same=g&&S.egg&&S.egg.n===g.n&&S.egg.k===g.k;S.eggOn+=((same?ge:0)-S.eggOn)*e(same?6:14);
  glow(on);S.draw(cam,cv.width,cv.height,T,door&&cam.eye[2]<here0*L+6?[passage(),...slots]:slots);
  // the row closes behind you once you look ahead and what belongs there has come
  if(door&&!coming&&(m>here0||m===here0&&Math.cos(me.h)>.35&&R[Row.of(here0-1)].state==='here'&&now-lightOn>2000)){door=false;S.dropGate();S.dropRoom(S.MOUTH)}
  if(foc>=0)tint(foc,now);
  if(now-markAt>400){markAt=now;mark();tend()}
  if(fill){idle+=dt;document.body.classList.toggle('still',idle>3)}
  even(raw,now);sound(now,slots)}
let over=null,close_=null,hintAt=0;
// keep it smooth: give up sharpness before speed, and win it back only when there is plenty to spare
let goal=1/60,tried=null; // how long a frame should take here: some screens and battery savers hold it to 30 a second whatever we do
function even(raw,now){if(!lightOn||coming||now-lightOn<5000||now-arrivedAt<2500||raw>.25){times.length=0;return}times.push(raw);if(times.length<50)return;const s=times.slice().sort((a,b)=>a-b),mid=s[25],late=s[42];times.length=0;
  if(tried){const t=tried;tried=null;if(mid>t.mid*.93){goal=Math.max(goal,mid);ratio=t.ratio;size();return}}
  if(mid>goal*1.28||late>goal*2.1){if(ratio>.5){tried={mid,ratio};top=Math.min(top,ratio);topAt=now;ratio=Math.max(.5,ratio*(mid>goal*2?.78:.88));size()}else S.mir=.25}
  else if(ratio<1&&mid<goal*1.06&&late<goal*1.3){const n=ratio*1.07;if(n<top*.97||now-topAt>45000){ratio=Math.min(1,n);if(now-topAt>45000)top=1;size()}}}
let shown=-1;
function mark(){const m=foc>=0?fn:Row.slot(F.me.z+(Math.cos(F.me.h)>0?1.5:-1.5)),near=Row.of(m);[...$('marks').children].forEach((b,i)=>b.classList.toggle('near',i===near));if(hover<0&&!held){const i=foc>=0||Math.abs(PLACES[near].pos[2]+m*L-F.me.z)<5.5?near:-1;if(i!==shown){shown=i;if(i>=0)$('here').textContent=PLACES[i].name;$('here').classList.toggle('off',i<0)}}}
let hover=-1;const hovered=i=>{if(held&&i>=0){clearTimeout(capT);held=false}hover=i;shown=i;if(i>=0){$('here').textContent=PLACES[i].name;$('here').classList.remove('off')}else markAt=0};
function sound(now,slots){if(!snd||now-sndAt<110)return;sndAt=now;const g=Array(N).fill(0);let t=99;if(S)for(const{n,b}of slots){const r=S.rooms[b];if(!r)continue;const p=PLACES[b].pos,d=Math.hypot(cam.eye[0]-p[0],cam.eye[2]-p[2]-n*L);g[b]=Math.max(g[b],lit[b]*(foc>=0?(n===fn?1:.04):clamp(1.2-d/9,0,1)**1.7*.8));const f=r.hd.flames[0].p,q=calmT.get(n)??1;t=Math.min(t,Math.hypot(cam.eye[0]-f[0],cam.eye[2]-f[2]-n*L)+(1-q)*20)}else g[foc]=1;
  snd.set({g:Object.fromEntries(PLACES.map((p,i)=>[p.key,g[i]])),v:Object.fromEntries(PLACES.map((p,i)=>[p.key,V[i]])),torch:(lightOn?1:0)*clamp(1.1-t/6,0,1)**1.6*(foc>=0?.35:1),out:coming?outdoors:0});if(snd.playing)snd.tick()}

/* ---------- hands ---------- */
let ptr=null,seenAt=0;const xy=e=>[e.clientX/W*2-1,1-e.clientY/H*2];
const frames=()=>{const m=Row.slot(F.me.z),o=[];for(let n=m-1;n<=m+1;n++){const b=Row.of(n);if(!S.rooms[b])continue;const h=S.hang(b,turns.get(n)??0);o.push({...h,n,pos:[h.pos[0],h.pos[1],h.pos[2]+n*L]})}return o};
const under=e=>{if(!S||!cam)return{n:null};const d=Walk.ray(cam,W/H,...xy(e)),fr=frames(),p=Walk.pick(cam,fr,d),f=foc<0?F.ground(cam.eye,d):null,g=foc<0?under_(d):null;let n=p.i>=0?fr[p.i].n:null;const ft=f?Math.hypot(f[0]-cam.eye[0],f[1]-cam.eye[1],f[2]-cam.eye[2]):99;if(g&&(n===null||g.t<p.t))return{n:null,g};if(n!==null&&ft<p.t)n=null;return{n,f:n===null?f:null}};
cv.addEventListener('pointerdown',e=>{if(!lightOn&&ready&&!e.button&&!talking){enter();return}if(coming){coming.fast=true;return}if(!lightOn||e.button||ptr||talking)return;ptr={id:e.pointerId,x:e.clientX,y:e.clientY,lx:e.clientX,ly:e.clientY,p:panGoal,m:0,turned:0,touch:e.pointerType!=='mouse',note:!$('note').hidden};cv.setPointerCapture(e.pointerId);if(document.activeElement&&document.activeElement!==document.body)document.activeElement.blur?.()});
cv.addEventListener('pointermove',e=>{idle=0;if((!lightOn||coming)&&e.pointerType==='mouse'){lookGoal=xy(e);if(!lightOn)cv.classList.toggle('over',ready);return}if(!lightOn||talking||coming)return;
  if(ptr){if(e.pointerId!==ptr.id)return;const dx=e.clientX-ptr.x,dy=e.clientY-ptr.y,ax=e.clientX-ptr.lx,ay=e.clientY-ptr.ly;ptr.lx=e.clientX;ptr.ly=e.clientY;const was=ptr.m;ptr.m=Math.max(ptr.m,Math.hypot(dx,dy));if(ptr.m<=8)return;if(was<=8){cv.classList.add('drag');over=null;shutNote(false);spotAt=F&&F.route&&F.route.n===null?spotAt:null}
    if(foc<0){const me=F.me;me.h+=ax/W*(up?1.5:1.9);if(Math.abs(ax)>Math.abs(ay)*.6)ptr.turned=performance.now();if(ptr.touch){if(Math.abs(ay)>Math.abs(ax)*.5){if(F.route)F.stop();push=clamp(push-ay/H*7,-2.4,2.4)}}else me.p=clamp(me.p+ay/H*1.1,-.75,.75);begun()}else if(fill&&frame_.slack)panGoal=clamp(ptr.p-dx/(W*.6),-1,1);return}
  if(e.pointerType==='mouse'){lookGoal=xy(e);const n=performance.now();if(n-seenAt<28)return;seenAt=n;const u=under(e);over=u.g||null;cv.classList.toggle('over',!fill&&(!!u.g||u.n!==null&&!(foc>=0&&u.n===fn)||!!u.f));if(!F?.route)spotAt=u.f||null}});
const lift=e=>{const p=ptr;if(!p||e.pointerId!==p.id)return;ptr=null;cv.classList.remove('drag');if(p.m>8||e.type==='pointercancel')return;if(p.note){shutNote();return}if(fill)return sit(false);const u=under(e);if(u.g)press(u.g);else if(u.n!==null&&!(foc>=0&&u.n===fn))go(Row.of(u.n),u.n);else if(foc>=0&&u.n===null)leave(false);else if(u.f){begun();push=0;if(calm.matches||!moving)dark(()=>F.put(u.f[0],u.f[2]));else{spotAt=u.f;F.follow(u.f[0],u.f[2])}}};
cv.addEventListener('pointerup',lift);cv.addEventListener('pointercancel',lift);cv.addEventListener('pointerleave',()=>{over=null;if(!F?.route)spotAt=null;lookGoal=[0,0]});
let pull=0,pullAt=0;
addEventListener('wheel',e=>{if(coming){coming.fast=true;return}if(!lightOn&&ready&&S&&!talking&&!e.ctrlKey&&e.deltaY<-30||!lightOn&&ready&&S&&!talking&&!e.ctrlKey&&e.deltaY>30){enter();return}if(e.ctrlKey||!lightOn||!S||talking||$('scroll').contains(e.target)&&!fill)return;const d=(Math.abs(e.deltaY)>Math.abs(e.deltaX)?e.deltaY:e.deltaX)*(e.deltaMode?28:1);
  if(foc>=0){if(fill)return;const n=performance.now();if(n-pullAt>400)pull=0;pullAt=n;pull+=d;if(pull<-160){pull=0;leave(false)}return}
  if(F.route)F.stop();push=clamp(push+clamp(d,-140,140)*.0062,-2.4,2.4);begun()},{passive:true});
const KEY={ArrowUp:'f',KeyW:'f',ArrowDown:'b',KeyS:'b',KeyA:'l',KeyD:'r',ArrowLeft:'q',KeyQ:'q',ArrowRight:'e',KeyE:'e',ShiftLeft:'run',ShiftRight:'run'};
addEventListener('keydown',e=>{idle=0;if(e.key==='Escape'&&talking){tale(false);return}if(talking||!lightOn||e.metaKey||e.ctrlKey||e.altKey)return;if(coming){if(e.key===' '||e.key==='Enter'||e.key==='Escape'||KEY[e.code])coming.fast=true;return}if(e.code==='KeyM'){hear(!(snd&&snd.playing));return}if(e.key==='Escape'){if(!$('note').hidden)shutNote();else if(fill)sit(false);else if(S)leave();return}if(!S)return;const k=KEY[e.code]||KEY[e.key];
  if(foc>=0){if(k==='b'&&!fill&&!e.repeat){leave(false);e.preventDefault()}return}
  if(k){keys.add(k);if(k!=='run'){e.preventDefault();begun()}return}
  const on=e.target===document.body||e.target===cv||e.target===root;if(on&&(e.key==='Enter'||e.key===' ')){const g=eggs().filter(q=>{const d=Math.hypot(q.w[0]-cam.eye[0],q.w[2]-cam.eye[2]);return d<5&&Math.abs(Walk.turnTo(F.me.h,F.headTo(q.w[0],q.w[2])))<.30&&sees(q.w)}).sort((a,b)=>Math.abs(Walk.turnTo(F.me.h,F.headTo(a.w[0],a.w[2])))-Math.abs(Walk.turnTo(F.me.h,F.headTo(b.w[0],b.w[2]))))[0],n=F.facing(.6,9);if(n!==null&&(!g||F.facing(.12,9)!==null)){go(Row.of(n),n);e.preventDefault()}else if(g){press(g);e.preventDefault()}}
  else if(on&&e.key==='Home'||on&&e.key==='End')go(e.key==='Home'?0:N-1)});
addEventListener('keyup',e=>{const k=KEY[e.code]||KEY[e.key];if(k)keys.delete(k)});addEventListener('blur',()=>keys.clear());
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&fill)sit(false);$('ful').setAttribute('aria-label',document.fullscreenElement?'Leave full screen':'Full screen')});
$('back').onclick=()=>leave();$('fill').onclick=()=>sit(true);$('leave').onclick=()=>sit(false);
$('again').onclick=()=>{const i=foc;P[i].state='asleep';P[i].tries=0;wake(i);fillScroll(i);unroll($('scroll'),true);$('name').focus({preventScroll:true})};
$('ful').onclick=()=>{const no=()=>say('Full screen is not available here.');try{const r=document.fullscreenElement?document.exitFullscreen():root.requestFullscreen?.();r?r.catch?.(no):no()}catch{no()}};
$('mov').onclick=()=>{moving=!moving;$('mov').setAttribute('aria-pressed',moving);say(moving?'The paintings are moving.':'Everything is still.')};
let vol=.75;try{const v=parseFloat(localStorage.getItem('zencave.volume'));if(v>=0&&v<=1)vol=v}catch{}
const hear=v=>{try{if(v&&!snd){const A=window.AudioContext||window.webkitAudioContext;if(!A)return;actx=new A();snd=Sound(actx)}if(v&&vol<.02)loud(.5);snd?.volume?.(vol);snd?.on(v)}catch(e){snd=null}bell()};
const bell=()=>{const on=lightOn||snd?!!(snd&&snd.playing)&&vol>.01:vol>.01;$('snd').setAttribute('aria-pressed',on);$('vol').classList.toggle('quiet',!on);const e=$('volume');e.style.setProperty('--v',vol);e.setAttribute('aria-valuenow',Math.round(vol*100));e.setAttribute('aria-valuetext',vol<.02?'Silent':Math.round(vol*100)+' percent')};
function loud(v){vol=clamp(v);try{localStorage.setItem('zencave.volume',vol.toFixed(2))}catch{}snd?.volume?.(vol);if(lightOn&&vol>.01&&!(snd&&snd.playing))hear(true);else bell()}
// the bell hangs on a cord with a pebble on it: lift the pebble for more
{const box=$('vol'),e=$('volume');let t=0,id=null,by='',shy=false;const open=v=>{clearTimeout(t);box.classList.toggle('open',v);$('snd').setAttribute('aria-expanded',v)},later_=ms=>{clearTimeout(t);t=setTimeout(()=>{if(id===null&&!box.contains(document.activeElement))open(false)},ms)};
  const at=ev=>{const r=e.getBoundingClientRect();loud(1-(ev.clientY-r.top-16)/Math.max(1,r.height-32))};
  box.onpointerenter=ev=>{if(ev.pointerType==='mouse')open(true)};box.onpointerleave=ev=>{if(ev.pointerType==='mouse')later_(500)};box.addEventListener('focusin',()=>{if(by!=='touch'&&!shy)open(true)});box.addEventListener('focusout',()=>later_(200));
  $('snd').onpointerdown=ev=>{by=ev.pointerType};$('snd').onclick=()=>{if(!box.classList.contains('open')){open(true);if(by==='touch')later_(6000);return}if(lightOn)hear(!(snd&&snd.playing));else loud(vol>.01?0:.75)};
  e.onpointerdown=ev=>{if(ev.button)return;id=ev.pointerId;try{e.setPointerCapture(id)}catch{}e.classList.add('held');at(ev);ev.preventDefault();e.focus({preventScroll:true})};e.onpointermove=ev=>{if(ev.pointerId===id)at(ev)};e.onpointerup=e.onpointercancel=ev=>{if(ev.pointerId!==id)return;id=null;e.classList.remove('held');snd?.tap?.();if(ev.pointerType!=='mouse'){e.blur();later_(2500)}};
  e.onkeydown=ev=>{const d={ArrowUp:.05,ArrowRight:.05,ArrowDown:-.05,ArrowLeft:-.05,PageUp:.2,PageDown:-.2}[ev.key];if(d)loud(vol+d);else if(ev.key==='Home')loud(0);else if(ev.key==='End')loud(1);else if(ev.key==='Escape'){shy=true;$('snd').focus();shy=false;open(false)}else return;ev.preventDefault();ev.stopPropagation()};
  addEventListener('pointerdown',ev=>{if(!box.contains(ev.target))open(false)},true)}
document.addEventListener('visibilitychange',()=>{keys.clear();last=performance.now();if(actx)document.hidden?actx.suspend():snd?.playing&&actx.resume()});

/* ---------- begin ---------- */
$('marks').append(...PLACES.map((p,i)=>{const b=document.createElement('button');b.innerHTML=Marks.svg(p.mark);b.setAttribute('aria-label',p.name);b.onclick=()=>go(i);b.onpointerenter=e=>{if(e.pointerType==='mouse')hovered(i)};b.onpointerleave=()=>hovered(-1);b.onfocus=()=>hovered(i);b.onblur=()=>hovered(-1);return b}));
$('mov').setAttribute('aria-pressed',moving);
function enter(){if(lightOn||!ready)return;lightOn=performance.now();hear(vol>.01);document.body.classList.add('lit');$('gate').classList.add('gone');$('gate').inert=true;setTimeout(()=>{$('gate').hidden=true},1600);
  if(!S){document.body.classList.add('in');flat(Math.max(0,byHash()));return}
  tend();
  if(calm.matches||!mouth||!S.gateHas(gk)){dark(async()=>{S.gate=null;came=true;door=false;S.dropGate();if(S.rooms[S.MOUTH])S.dropRoom(S.MOUTH)}).then(inside);return}
  lightOn+=900;const me=F.me;if(!cam)outside(performance.now(),0);coming={way:Gate.way(mouth[gk],{x:me.x,y:me.y+Walk.EYE,z:me.z-here0*L,h:me.h,p:me.p}),tan:cam.tan,from:cam,cam,t:0,fast:false};say('You walk in.')}
// your own feet from here
let arrivedAt=0;function inside(){arrivedAt=performance.now();blaze=1;S.fireIn=0;document.body.classList.add('in');$('trail').hidden=false;markAt=0;say('Paintings hang along the walls.');const h=byHash();setTimeout(()=>{if(!walked&&foc<0&&!talking){$('hint').hidden=false;setTimeout(()=>$('hint').classList.add('gone'),9000)}},2600);if(h>=0&&foc<0&&!walked)go(h);else $('cave').focus?.({preventScroll:true})}
$('enter').onclick=()=>enter();
const open_=()=>{ready=true;root.style.setProperty('--near',1);$('gate').removeAttribute('aria-busy');document.body.classList.add('ready');$('wait').textContent='';$('enter').disabled=false;if(!talking)$('enter').focus({preventScroll:true})};

/* one painting at a time, for devices without 3D */
const fc=document.createElement('canvas');let fctx=null,fimg=null,fpx=null,fkey=-1;fc.id='pic';fc.setAttribute('role','img');
function flat(i){const was=foc;document.body.classList.add('flat','at');foc=i;fillScroll(i);$('scroll').hidden=false;$('fill').hidden=true;$('back').firstChild.textContent='Next painting';$('back').onclick=()=>flat((foc+1)%N);lit.fill(0);lit[i]=1;fc.setAttribute('aria-label',PLACES[i].name);if(!fc.parentNode)cv.replaceWith(fc);
  fctx=fctx||fc.getContext('2d');fkey=-1;picture('paint/'+PLACES[i].key+'.jpg').then(im=>{if(foc===i&&fkey!==i){fc.width=1600;fc.height=1000;fctx.drawImage(im,0,0,1600,1000)}}).catch(()=>{});if(was>=0&&was!==i)rest(was);wake(i);unroll($('scroll'),true);hash(PLACES[i].id);[...$('marks').children].forEach((b,k)=>b.classList.toggle('near',k===i));$('here').textContent=''}
function flatFrame(now){requestAnimationFrame(flatFrame);const dt=Math.min(.1,(now-last)/1000||0);if(now-last<32)return;last=now;if(document.hidden||foc<0||talking)return;const p=P[foc];if(moving)T+=dt;p.since+=dt;if(p.state!=='awake')return;if(moving||p.since>5)paint(foc);if(!p.out)return;
  if(fkey!==foc){fkey=foc;fc.width=p.W;fc.height=p.H;fimg=fctx.createImageData(p.W,p.H);fpx=new Uint32Array(fimg.data.buffer)}const o=new Uint32Array(p.out.buffer),m=p.la;for(let i=0;i<fpx.length;i++)fpx[i]=o[m[i*2]|m[i*2+1]<<8];p.spare=p.out;p.out=null;fctx.putImageData(fimg,0,0);sound(now)}

const fail=e=>{console.warn(e);document.body.classList.add('failed');$('wait').textContent='The cave did not load. Check the connection, then reload the page to try again.'};
// everything that stands between the evening and the first room
async function wayIn(){const b=S.MOUTH,g=await bytes('gate/gate.bin').then(Gate.open),shape=new Promise((y,n)=>{asked[b]=[y,n];hand({do:'room',b})}).then(m=>{got['room/room'+b+'.bin']=SIZES['room/room'+b+'.bin'];progress();return m}),tx=['relief','stone','reach'];
  S.dropGate();S.setGate(g);const[m,...t]=await Promise.all([shape,...tx.map(n=>picture('room/'+n+b+'.jpg')),...sides(gk).map(face)]);S.addRoom(b,m);tx.forEach((n,i)=>S.setRoomTex(b,n,t[i]));S.openRoom(b);return g}
async function begin(){
  first=Math.max(0,byHash());easel();for(const n of['paper','pebble','slab','line','rub'])new Image().src='look/'+n+'.webp';
  try{gl=cv.getContext('webgl',{antialias:!small||(devicePixelRatio||1)<2,alpha:false,powerPreference:'high-performance'});if(gl&&gl.getParameter(gl.MAX_TEXTURE_SIZE)>=2048){S=Cave.make(gl,PLACES,{simple:small});if(small)S.mir=.35}}catch(e){console.warn(e);S=null}
  size();addEventListener('resize',size);
  if(!S){document.body.classList.add('plain');open_();requestAnimationFrame(flatFrame);return}
  cv.addEventListener('webglcontextlost',e=>{e.preventDefault();stopped=true;$('veil').classList.add('cut');tale(false);for(const i of['scroll','trail','tools','hint','leave','note'])$(i).hidden=true;$('gate').hidden=false;$('gate').inert=false;$('gate').classList.remove('gone');$('lead').textContent='The torches went out.';$('enter').hidden=true;$('wait').textContent='Reload to light them again.';hear(false)});
  try{const b=first;gk=Gate.kind(W/H);need.push('gate/gate.bin',...sides(gk).flatMap(k=>['sky','fire','hole'].map(n=>`gate/${k}-${n}.webp`)),...[b,S.MOUTH].flatMap(q=>['room/room'+q+'.bin','room/relief'+q+'.jpg','room/stone'+q+'.jpg','room/reach'+q+'.jpg']),'paint/'+PLACES[b].key+'.jpg');progress();
    // the way in. Without it the cave still opens, only sooner
    const front=wayIn().catch(e=>{console.warn('gate',e);return null});
    const[grain,marks,ok]=await Promise.all([picture('look/grain.jpg'),picture('look/scratches.webp').catch(()=>null),carry(b)]);const g=await front;if(!ok)throw Error('the first room did not load');S.setGrain(grain);if(marks)S.setMarks(marks,CELLS);
    Row=World.make(N,b);F=Walk.make(S,Row,PLACES);F.me.h=mix(F.me.h,F.headTo(PLACES[b].pos[0],PLACES[b].pos[2]),up?.75:.35);{const m=F.me;if(b===0)restAt={x:m.x,z:m.z,h:m.h,p:m.p};else restAt={x:0,z:1.4,h:-.35,p:.01}}
    S.flick=()=>0;mouth=g;door=!!g;last=performance.now();requestAnimationFrame(t=>{last=t;frame(t)});if(g)requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>document.body.classList.add('drawn'))));open_();wake(b);tend();
  }catch(e){fail(e)}}
begin();
}
