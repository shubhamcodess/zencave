const t=require('./e2e.js'),{w,d,cv,run,quick,shot,ev,key,wait,ok,x,W,H}=t,$=i=>d.getElementById(i);
(async()=>{for(let i=0;i<200&&$('enter').disabled;i++)await wait(100);ok('loads and offers the way in',!$('enter').disabled,$('wait').textContent);console.log(t.errs.join('\n').slice(0,1500));
$('enter').click();await run(.3);await quick(6);await wait(1500);await quick(1);
const v=process.argv.slice(2);for(const a of v){const[n,b,X,Z,tx,ty,tz]=a.split(/[:,]/);const q=x(),nn=q.Row.find(+b,q.Row.slot(q.F.me.z),12);
 const z=nn*11+ +Z;q.F.put(+X,z,Math.atan2(+tx-X,+tz-Z));q.F.me.p=Math.atan2(+ty-1.58+1.45,Math.hypot(tx-X,tz-Z))*0+ +ty;for(let i=0;i<14;i++){await quick(.5);await wait(120)}q.F.put(+X,z,Math.atan2(+tx-X,+tz-Z));q.F.me.p=+ty;for(let i=0;i<60&&(q.R[+b].state!=='here'||q.P[+b].state!=='awake');i++){await quick(.5);await wait(100)}await quick(1.5);q.F.put(+X,z,Math.atan2(+tx-X,+tz-Z));q.F.me.p=+ty;await shot(n);console.log(n,q.R.map(r=>r.state[0]).join(''),q.P.map(r=>r.state[0]).join(''))}
t.end()})();
