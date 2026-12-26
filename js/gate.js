/* The mouth of the cave: what is known of its shape, and the way from the path outside to the first room. */
const Gate = (() => {
const mix=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,ss=(x,a,b)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
async function open(bytes){const b=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(),n=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));let o=4+n;
  for(const k in h){const g=h[k],c=g.nx*g.ny,d=new Uint16Array(b.slice(o,o+c*2));o+=c*2;g.m=new Uint8Array(b.slice(o,o+c));o+=c;g.d=Float32Array.from(d,v=>v/65535*40)}return h}
// which picture suits the screen, and how wide to see so that it fills it
const kind=asp=>asp<.92?'tall':'wide',lens=(g,asp)=>Math.min(Math.min(-g.ay[0],g.ay[1])*.965,g.ax*.965/asp);
// the way in: a smooth line through a few places, measured in metres
function way(g,end){const P=[g.E,[.36,.08,-9.2],[.62,.08,-7.2],[.86,.08,-5.4],[1.20,.08,-3.6],[1.30,.08,-2.1],[.45,.08,-.4],end.eye],pts=[],at=[0],G=i=>P[clamp(i,0,P.length-1)];
  for(let i=0;i<P.length-1;i++)for(let j=0;j<24;j++){const t=j/24,a=G(i-1),b=G(i),c=G(i+1),d=G(i+2);pts.push([0,1,2].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t*t*t)))}pts.push(end.eye);
  for(let i=1;i<pts.length;i++)at.push(at[i-1]+Math.hypot(...[0,1,2].map(k=>pts[i][k]-pts[i-1][k])));const len=at[at.length-1],pos=s=>{s=clamp(s,0,len);let i=1;while(i<at.length-1&&at[i]<s)i++;const t=(s-at[i-1])/(at[i]-at[i-1]||1);return[0,1,2].map(k=>mix(pts[i-1][k],pts[i][k],t))};
  const dir=v=>{const l=Math.hypot(...v)||1;return v.map(q=>q/l)},e1=dir([0,1,2].map(k=>end.at[k]-end.eye[k]));
  return{len,pos,s:0,v:0,steps:0,
    // one moment of walking. Gives the eye, where it looks, and whether a foot came down
    step(dt,fast){const left=len-this.s,top=(fast?4.6:2.05)*ss(this.s,-.55,1.6);this.v+=(Math.min(top,.25+Math.sqrt(2*1.25*Math.max(0,left)))-this.v)*(1-Math.exp(-dt*2.6));this.s=Math.min(len,this.s+this.v*dt);const n=this.steps;this.steps+=this.v*dt/.74;return{foot:Math.floor(this.steps)>Math.floor(n)&&left>.4,done:len-this.s<.012}},
    look(calm){const s=this.s,e=pos(s),a=pos(s+1.7),g0=ss(s,.2,3.),g1=ss(s,len-3.2,len-.05);let d=dir([0,1,2].map(k=>a[k]-e[k]));if(s+1.7>len)d=e1;d=dir([0,1,2].map(k=>mix(mix(g.F[k],d[k],g0),e1[k],g1)));
      const w=(calm?0:1)*clamp(this.v/1.5)*(1-ss(s,len-.8,len)),A=this.steps*Math.PI*2;e[1]+=-.030*w*Math.cos(A);e[0]+=.018*w*Math.sin(A/2);return{eye:e,at:[0,1,2].map(k=>e[k]+d[k]*4),roll:.004*w*Math.sin(A/2),k:s/len}}}}
// how much of each picture to show from here
const STEPS=[['near',-9.4,-8.15],['lip',-7.35,-6.35],['deep',-5.6,-4.75],['inner',-4.05,-3.35]];
const layers=(z,k)=>{const l=[[k,1,-1]];for(const[n,a,b]of STEPS){const v=ss(z,a,b);if(v>0)l.push([n,v,1-ss(z,b-.1,b+.3)])}let i=l.length-1;while(i>0&&!(l[i][1]>=1&&l[i][2]<=0))i--;return l.slice(Math.max(0,i-1))};
return{open,STEPS,kind,lens,way,layers,ss,mix}})();
if(typeof module!=='undefined')module.exports=Gate;
