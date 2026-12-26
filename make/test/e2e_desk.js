// a desktop visit: read about it, light it, walk up to a painting, use its scroll, visit all ten, press every hidden thing
const t=require('./e2e.js'),{w,d,cv,run,quick,shot,ev,key,wait,ok,x,W,H,heard}=t,$=i=>d.getElementById(i),A=()=>d.activeElement&&(d.activeElement.id||d.activeElement.tagName);
const opened=[];w.open=(...a)=>{opened.push(a)};d.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href]');if(a){opened.push(a.href);e.preventDefault()}},true);
const until=async(f,s=20)=>{for(let i=0;i<s*4;i++){if(f())return true;await quick(.25);await wait(12)}return !!f()};
(async()=>{
ok('the way in waits for the stone',$('enter').disabled);for(let i=0;i<200&&$('enter').disabled;i++)await wait(100);ok('then opens',!$('enter').disabled&&A()==='enter',A());
// the scroll about it, before going in
$('abt').focus();$('abt').click();await wait(120);ok('about opens at the gate',!$('tale').hidden&&A()==='tname',A());ok('says how it works, and gives nothing away',/Nothing in this cave is a film/.test($('tale').textContent)&&!/hidden|press what|found|across from/i.test($('tale').textContent));
$('ink').click();await quick(.3);ok('the ink moves',/hsl/.test($('tale').style.getPropertyValue('--ink')));
$('burn').click();ok('the burnt corner speaks',!$('singed').hidden);$('burn').click();ok('and again puts it back',$('singed').hidden);
ok('letters linked',$('feather').href==='https://theshubhamprakash.substack.com/'&&$('feather').target==='_blank'&&/noopener/.test($('feather').rel),$('feather').getAttribute('aria-label'));$('feather').click();ok('press on it opens it',opened.pop()==='https://theshubhamprakash.substack.com/');
$('burn').focus();key($('burn'),'Tab');const first=A();ok('Tab stays inside the scroll',first==='ink',first);key(d.body,'Escape');await wait(950);ok('Escape rolls it up',$('tale').hidden&&A()==='abt',A());
ok('the bell can be set before going in',$('volume').getAttribute('aria-valuenow')==='75');key($('volume'),'End');ok('End is loudest',$('volume').getAttribute('aria-valuetext')==='100 percent');
$('enter').click();await t.inside();ok('sound asked for',heard.includes('on true'));ok('you are inside',!x().coming&&!$('trail').hidden&&$('gate').classList.contains('gone'),'z '+x().F.me.z.toFixed(2));ok('no hint at once',$('hint').hidden);await wait(2800);ok('a short hint, if you stand still',!$('hint').hidden&&$('hint').textContent==='Scroll to walk. Drag to look.',$('hint').textContent);await shot('1');
// the pebble on the bell's cord
{const e=$('volume'),b=$('vol');e.getBoundingClientRect=()=>({top:100,height:176,left:0,width:48});ev(b,'pointerenter');ok('pointing at the bell lets the cord down',b.classList.contains('open'));ev(e,'pointerdown',{clientY:100+16+72});ok('half way is half',e.getAttribute('aria-valuenow')==='50',w.localStorage.getItem('zencave.volume')+' '+w.__snd.v);ev(e,'pointermove',{clientY:400});ok('all the way down is silent',e.getAttribute('aria-valuetext')==='Silent'&&w.__snd.v===0&&$('snd').getAttribute('aria-pressed')==='false');ev(e,'pointermove',{clientY:130});ev(e,'pointerup',{clientY:130});ok('and up again',+e.getAttribute('aria-valuenow')>85&&$('snd').getAttribute('aria-pressed')==='true',e.getAttribute('aria-valuenow'));key(e,'ArrowDown');key(e,'ArrowDown');ok('arrow keys move it',+e.getAttribute('aria-valuenow')<85);key(d.body,'m');ok('M stills the bell',!w.__snd.playing&&$('snd').getAttribute('aria-pressed')==='false');key(d.body,'m');ok('and rings it again',w.__snd.playing);key(e,'Escape');ok('Escape draws the cord up',!b.classList.contains('open')&&A()==='snd',A());$('snd').blur()}
// walk
key(d.body,'w');await until(()=>x().foc>=0,30);key(d.body,'w','keyup');ok('walking brings you to the first painting',x().foc===0,x().foc);await quick(2);await wait(100);ok('its scroll',!$('scroll').hidden&&$('name').textContent==='Two tents, one fire'||$('name').textContent,$('name').textContent+' / focus '+A());
const c=$('controls').children[0],v0=x().V[0].fire;key(c,'Home');ok('pebble moves',x().V[0][Object.keys(x().V[0])[0]]===0,c.getAttribute('aria-label')+' '+c.getAttribute('aria-valuetext'));key(c,'End');await until(()=>x().P[0].state==='awake');await run(1);await shot('2');
$('fill').click();await quick(2);ok('fills the screen',!$('leave').hidden);await shot('3');key(d.body,'Escape');await quick(1);await wait(700);ok('back to the scroll',$('leave').hidden&&!$('scroll').hidden);$('back').click();await quick(2);await wait(850);ok('steps back',x().foc===-1&&$('scroll').hidden,A());
// all ten from the row of marks
const names=[];for(let i=0;i<10;i++){$('marks').children[i].click();const g=await until(()=>x().foc===i&&!x().cutting,40);await quick(.5);await wait(90);names.push((g?'':'MISSED ')+$('name').textContent)}ok('all ten can be reached from the marks',names.every(n=>!/MISSED/.test(n))&&new Set(names).size===10,names.join(', '));
await until(()=>x().P[9].state==='awake');await run(1);await shot('4');$('back').click();await quick(1.5);
// every hidden thing on the walls, by pointer and by key
const E=x().S,proj=p=>{const{cam}=x(),f=[0,1,2].map(k=>cam.at[k]-cam.eye[k]),l=Math.hypot(...f),F=f.map(v=>v/l),R=[-F[2],0,F[0]],rl=Math.hypot(...R),r=R.map(v=>v/rl),U=[r[1]*F[2]-r[2]*F[1],r[2]*F[0]-r[0]*F[2],r[0]*F[1]-r[1]*F[0]],q=p.map((v,k)=>v-cam.eye[k]),z=q[0]*F[0]+q[1]*F[1]+q[2]*F[2];return{clientX:W*(.5+(q[0]*r[0]+q[1]*r[1]+q[2]*r[2])/z/cam.tan/(W/H)/2-(cam.ox||0)/2),clientY:H*(.5-(q[0]*U[0]+q[1]*U[1]+q[2]*U[2])/z/cam.tan/2),z}};
const LINK={handle:'https://github.com/shubhamcodess',groundwork:'https://shubhamcodess.github.io/groundwork/',paper:'https://shubhamcodess.github.io/everything-tech-newsletter/',prompt:'https://shubhamcodess.github.io/whatcmd/',tally:'https://shubhamcodess.github.io/mcp-token-optimizer/',compass:'https://shubhamcodess.github.io/tiny-browse/',porch:'https://shubhamcodess.github.io/',eye:'https://github.com/shubhamcodess/focusify-yt'};
for(const[b,ks]of[[1,['handle']],[2,['groundwork','pots','elephants']],[3,['paper']],[5,['prompt']],[6,['tally']],[7,['compass']],[8,['porch']],[9,['eye']],[0,['hands','torch']]]){
 $('marks').children[b].click();await until(()=>x().foc===b&&!x().cutting,40);$('back').click();await quick(1.6);
 for(const k of ks){const q=x(),n=q.Row.slot(q.F.me.z),e=q.eggs().find(e=>e.k===k&&e.n===n);if(!e){ok(k+' is there',false);continue}
  // stand somewhere clear and look at it
  let best=null;for(let a=0;a<48;a++)for(const r of[2.2,2.8,1.7,3.4]){const X=e.w[0]+Math.cos(a/48*6.283)*r,Z=e.w[2]+Math.sin(a/48*6.283)*r;if(Math.floor(Z/11)===n&&q.F.clear(X,Z)){const s=Math.abs(r-2.4)+Math.abs(X-q.F.path(Z));if(!best||s<best[0])best=[s,X,Z]}}
  q.F.stop?.();q.F.put(best[1],best[2],q.F.headTo(e.w[0],e.w[2])*0+Math.atan2(e.w[0]-best[1],e.w[2]-best[2]));q.F.me.p=Math.max(-.7,Math.min(.6,Math.atan2(e.w[1]-.0,2.4)));q.F.me.left=n;await quick(.8);
  const at=proj(e.w);ev(cv,'pointermove',at);await quick(.1);const hov=x().over;await run(.9);await shot('egg_'+k);
  // a drag that starts on it opens nothing
  ev(cv,'pointerdown',at);ev(cv,'pointermove',{...at,clientX:at.clientX+60});ev(cv,'pointerup',{...at,clientX:at.clientX+60});const quiet=$('note').hidden&&!opened.length;await quick(.2);
  q.F.me.h=Math.atan2(e.w[0]-q.F.me.x,e.w[2]-q.F.me.z);await quick(.3);const at2=proj(e.w);ev(cv,'pointerdown',at2);ev(cv,'pointerup',at2);await quick(.1);
  if(LINK[k]){ok(k,hov&&hov.k===k&&quiet&&!$('note').hidden&&$('nopen').href===LINK[k]&&!opened.length,`${hov?hov.k:'no hover'} -> ${$('nname').textContent}: ${$('nopen').href}, focus ${A()}`);$('nopen').click();ok('   opens only on Open it',opened.pop()===LINK[k]);await wait(80);ok('   and the note goes',$('note').hidden);
   key(d.body,'Enter');await quick(.1);ok('   Enter shows it too',!$('note').hidden,x().foc);key(d.body,'Escape');ok('   Escape puts it away',$('note').hidden);if(x().foc>=0){$('back').click();await quick(1.5)}}
  else ok(k,hov&&hov.k===k,(hov?hov.k:'no hover')+' '+heard.slice(-1)+' / '+$('here').textContent)}}
ok('no page opened by itself',!opened.length);
t.end()})().catch(e=>{console.log('STOPPED',e);t.end()});
