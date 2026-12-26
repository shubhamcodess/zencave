// node states.js key : lights a painting in many settings and moments, and writes what every slot looks like in each (for pack2.py)
const fs=require('fs'),{load}=require('../test/frame.js'),C={campfire:['fire','night','flies'],starry:['wind','stars','lamps'],monsoon:['rain','dusk','lamp'],waterfall:['flow','dawn','mist'],lilies:['hour','breeze','bloom'],kambara:['snow','dusk','lamps'],tea:['hour','mist','breeze'],lamps:['lamps','flow','dusk'],ghat:['lights','dusk','aarti'],maple:['leaves','hour','breeze']};
const k=process.argv[2],s=load(k),n=s.w.length/6,rows=[];let q=11;const r=()=>(q=q*16807%2147483647)/2147483647,mid=[.7,.55,.6];
const sets=[mid,[1,0,1],[0,1,0],[1,1,1],[.5,.15,.9],[.35,.85,.3]];let t=1;
for(const v of sets){const c=Object.fromEntries(C[k].map((a,i)=>[a,v[i]*(a==='fire'?1.3:1)]));for(let i=0;i<4;i++){t+=.61+r()*.5;s.light(t,c);const o=Buffer.alloc(n*3);for(let p=0;p<n;p++){o[p*3]=s.out[p*4];o[p*3+1]=s.out[p*4+1];o[p*3+2]=s.out[p*4+2]}rows.push(o)}}
fs.writeFileSync('../out/states_'+k+'.bin',Buffer.concat(rows));const m=Buffer.alloc(s.la.length);m.set(s.la);fs.writeFileSync('../out/map_'+k+'.bin',m);console.log(k,n,rows.length);
