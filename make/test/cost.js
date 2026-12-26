const t=require(process.env.H2||'./e2e.js'),{d,run,quick,wait,x}=t,$=i=>d.getElementById(i);
(async()=>{for(let i=0;i<300&&$('enter').disabled;i++)await wait(100);$('enter').click();await quick(6);await wait(1500);await run(.5);
const gl=d.getElementById('cave').getContext('webgl');const res=[];
for(const at of JSON.parse(process.env.AT)){const q=x();const n=q.Row?q.Row.slot(q.F.me.z):0;if(at[0]==='go'){$('marks').children[at[1]].click();for(let i=0;i<160&&x().foc!==at[1];i++){await quick(.25);await wait(15)}await quick(2);await run(.3)}else{q.F.put(at[1],at[2],at[3]);for(let i=0;i<8;i++){await quick(.4);await wait(60)}q.F.put(at[1],at[2],at[3])}
 const o=[];const px=new Uint8Array(4);for(let i=0;i<5;i++){const D=x().S;const f=D.draw;let ms=0;D.draw=(...a)=>{const s=process.hrtime.bigint();D.d0(...a);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);ms=Number(process.hrtime.bigint()-s)/1e6};await run(.03);D.draw=f;o.push(ms)}o.sort((a,b)=>a-b);res.push(at[0]+' '+o[2].toFixed(0))}
console.log(res.join(' | '),'ms');process.exit(0)})()
