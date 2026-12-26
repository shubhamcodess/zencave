// walks round the endless cave for a long time, both ways, and watches that nothing piles up
const t=require('./e2e.js'),{w,d,cv,run,quick,shot,ev,key,wait,ok,x}=t,$=i=>d.getElementById(i);
(async()=>{for(let i=0;i<200&&$('enter').disabled;i++)await wait(100);ok('opens',!$('enter').disabled);$('enter').click();await t.inside();
const seen=[],held=[];let last=null,opened=[],stuck=0,lz=0;const log=()=>{const q=x(),m=q.Row.slot(q.F.me.z);if(m!==last){last=m;seen.push(q.Row.of(m));held.push([q.S.held.buffers,q.S.held.textures,q.R.filter(r=>r.state==='here').length,q.P.filter(p=>p.state==='awake').length,q.Row.size,q.turns.size,t.bitmaps(),Math.round(process.memoryUsage().arrayBuffers/1e6)])}if(q.foc>=0){opened.push(q.foc);$('back').click()}};
const go=async(k,rooms)=>{key(d.body,k);const n=seen.length;let c=0;while(seen.length<n+rooms&&c<rooms*60){await quick(1.5,()=>{log();return false});await wait(15);c++;const z=x().F.me.z;if(Math.abs(z-lz)<.02)stuck++;lz=z}key(d.body,k,'keyup');return c};
const a=await go('w',+(process.env.ROOMS||34));ok('walks on and on',seen.length>=+(process.env.ROOMS||34),seen.join(' ')+' in '+a+' s, stood still '+stuck+' s');ok('paintings opened on the way',opened.length>8,opened.join(' '));
const bad=[];for(let i=1;i<seen.length;i++){const p=seen[i-1],q=seen[i];if(!(p<9?q===p+1:q<2))bad.push(p+'>'+q)}ok('order holds, and the end leads to the first or second',!bad.length,bad.join());ok('rounds counted',x().Row.rounds>=2,x().Row.rounds);
console.log('buffers textures rooms awake row turns bitmaps MB');held.filter((_,i)=>i%4===3).forEach(h=>console.log(h.join(' ')));const h=held.slice(8);ok('nothing piles up',Math.max(...h.map(q=>q[0]))<=45&&Math.max(...h.map(q=>q[1]))<=50&&Math.max(...h.map(q=>q[2]))<=7);
// turn round and walk back past the first room
{const n=seen.length;x().F.me.h=Math.PI;const m0=x().Row.slot(x().F.me.z);await go('w',+(process.env.BACK||8));const b=seen.slice(n);console.log('back:',b.join(' '));ok('walks back too',b.length>=+(process.env.BACK||8))}
t.end()})();
