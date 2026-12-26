const t=require('./e2e.js'),{d,run,quick,shot,wait,x}=t,$=i=>d.getElementById(i);const until=async f=>{for(let i=0;i<200;i++){if(f())return;await quick(.25);await wait(15)}};
(async()=>{for(let i=0;i<300&&$('enter').disabled;i++)await wait(100);$('enter').click();await t.inside();await quick(4);await until(()=>x().P[0].state==='awake');await run(.5);await shot('start');
if(process.env.MORE)for(const i of[7,8,1]){$('marks').children[i].click();await until(()=>x().foc===i&&!x().cutting);await until(()=>x().P[i].state==='awake');await run(1);await shot('at'+i);$('back').click();await quick(1.5)}
t.end()})();
