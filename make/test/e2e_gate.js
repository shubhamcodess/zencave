// the mouth of the cave and the walk in
const t=require('./e2e.js'),{w,d,cv,run,quick,shot,ev,key,wait,ok,x,W,H,heard}=t,$=i=>d.getElementById(i);
(async()=>{for(let i=0;i<300&&$('enter').disabled;i++)await wait(50);ok('opens',!$('enter').disabled,$('wait').textContent);console.log(t.errs.join('\n').slice(0,1500));ok('the mouth is there',!!x().mouth,x().gk);
await run(.1);await quick(3);await shot('g0');
ok('outside, nothing is told',!/scroll|click|tap|painting/i.test($('gate').textContent),$('gate').textContent.trim().replace(/\s+/g,' '));
$('enter').click();ok('sound comes with you',heard.includes('on true'));const T=(process.env.AT||'1,2,3,3.6,4.2,4.8,5.4,6,7').split(',').map(Number);let c=0;for(const a of T){await quick(a-c);c=a;const q=x();console.log('t',a,'z',q.cam.eye[2].toFixed(2),'x',q.cam.eye[0].toFixed(2),q.coming?'walking':'inside');await shot('w'+a)}
let n=0;while(x().coming&&n++<60)await quick(.25);console.log('arrived after',(c+n*.25).toFixed(1));ok('inside',!x().coming&&!$('trail').hidden);await quick(3);await shot('in');t.end()})().catch(e=>{console.log('STOPPED',e);t.end()});
