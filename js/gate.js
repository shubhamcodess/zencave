/* The mouth of the cave: what is known of its shape, and the way from the path outside to the first room. */
const Gate = (() => {
const mix=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,ss=(x,a,b)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
async function open(bytes){const b=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(),n=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));let o=4+n;
for(const k in h){const g=h[k],{nx,ny}=g,c=nx*ny,q=new Uint8Array(b,o,c*3);o+=c*3;g.m=q.slice(c*2);g.d=new Float32Array(c);for(let y=0;y<ny;y++){let v=0;for(let x=0;x<nx;x++){const i=y*nx+x;v=v+(q[i]<<8|q[c+i])&65535;g.d[i]=v/65535*40}}}return h}
// which picture suits the screen, and how wide to see so that it fills it
const kind=asp=>asp<.92?'tall':'wide',lens=(g,asp)=>Math.min(Math.min(-g.ay[0],g.ay[1])*.965,g.ax*.965/asp);
// the way in: a smooth line through a few places, measured in metres. end: {x,y,z,h,p} where the eyes come to rest and which way they look
function way(g,end){const P=[g.E,[.33,.085,-9.4],[.53,.08,-7.9],[.70,.08,-6.3],[.95,.07,-4.8],[1.26,.06,-3.4],[1.24,.06,-2.0],[.42,mix(.06,end.y,.6),-.35],[end.x,end.y,end.z]],E1=[Math.sin(end.h)*Math.cos(end.p),Math.sin(end.p),Math.cos(end.h)*Math.cos(end.p)],pts=[],at=[0],n=P.length;
  // the line runs on a little past the end, straight ahead, so that looking along it never jumps
  P.push([0,1,2].map(k=>P[n-1][k]+E1[k]*1.3),[0,1,2].map(k=>P[n-1][k]+E1[k]*2.6),[0,1,2].map(k=>P[n-1][k]+E1[k]*3.9));const G=i=>P[clamp(i,0,P.length-1)];
  for(let i=0;i<P.length-1;i++)for(let j=0;j<32;j++){const t=j/32,a=i?G(i-1):[0,1,2].map(k=>2*P[0][k]-P[1][k]),b=G(i),c=G(i+1),d=G(i+2);pts.push([0,1,2].map(k=>.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(3*b[k]-a[k]-3*c[k]+d[k])*t*t*t)))}
  for(let i=1;i<pts.length;i++)at.push(at[i-1]+Math.hypot(...[0,1,2].map(k=>pts[i][k]-pts[i-1][k])));const len=at[(n-1)*32],pos=s=>{s=clamp(s,0,at[at.length-1]);let a=1,b=at.length-1;while(a<b){const m=a+b>>1;at[m]<s?a=m+1:b=m}const t=(s-at[a-1])/(at[a]-at[a-1]||1);return[0,1,2].map(k=>mix(pts[a-1][k],pts[a][k],t))};
  const h0=Math.atan2(g.F[0],g.F[2]),p0=Math.asin(g.F[1]);
  return{len,pos,s:0,v:0,go:0,steps:0,
    // one moment of walking: a push off, an even stride, and a slow settling at the end
    step(dt,fast){const left=len-this.s,to=Math.min((fast?4.2:2.0)*(.18+.82*ss(this.s,0,1.1)),left*1.25+.004);this.v+=(to-this.v)*(1-Math.exp(-dt*(to<this.v?7:2.4)));const l=Math.min(left,this.v*dt),n=this.steps;this.s+=l;this.steps+=l/(.50+.13*this.v);this.go+=(clamp(this.v/1.5)-this.go)*(1-Math.exp(-dt*6));return{foot:Math.floor(this.steps+.02)>Math.floor(n+.02)&&left>.25,done:len-this.s<.02}},
    // where the body is and which way it faces
    pose(){const s=this.s,e=pos(s),a=pos(s+1.9),d=[0,1,2].map(k=>a[k]-e[k]),k=ss(s,.1,3.4),w=ss(s,len-2.6,len);return{x:e[0],y:e[1],z:e[2],h:mix(mix(h0,Math.atan2(d[0],d[2]),k),end.h,w),p:mix(mix(p0,Math.atan2(d[1],Math.hypot(d[0],d[2])),k),end.p,w),k:s/len}}}}
// how much of each picture to show from here, nearest last
const STEPS=[['b',-10.75,-9.5],['c',-9.25,-8.0]],GONE=-5.75;
const layers=(z,k)=>{const l=[[k,1]];for(const[n,a,b]of STEPS){const v=ss(z,a,b);if(v>0)l.push([k+n,v])}return l.slice(-2)};
return{open,STEPS,GONE,kind,lens,way,layers,ss,mix}})();
if(typeof module!=='undefined')module.exports=Gate;
