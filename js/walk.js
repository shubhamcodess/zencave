/* Feet, eyes and hands-off guidance. A visitor has weight: it takes a moment to start and to stop, every step lands,
   and walking forwards leads along the cave or, when you look at a painting, right up to it. */
const Walk = (() => {
const mix=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v,ease=t=>t*t*t*(t*(t*6-15)+10),TAU=Math.PI*2;
const turnTo=(a,b)=>{const d=(b-a)%TAU;return d>Math.PI?d-TAU:d<-Math.PI?d+TAU:d};
const EYE=1.58;
/* S.rooms holds what has been carried in so far; W is the endless row of rooms. Places on the row are x, z in metres, room n covers n*11 to n*11+11. */
function make(S,W,places,startZ=1.4){
  const L=W.L,DZ=.25,NZ=L/DZ,ways=[],spotsOf=[];
  const room=n=>S.rooms[W.of(n)];
  const floor=(x,z)=>{const n=Math.floor(z/L),r=room(n);if(!r)return 9;const[fz,fx,x0,d]=r.hd.floor,b=clamp((z-n*L)/d,0,fz-1.001),g=clamp((x-x0)/d,0,fx-1.001),i=b|0,k=g|0,u=b-i,v=g-k,F=r.floor,q=i*fx+k;return(F[q]*(1-u)+F[q+fx]*u)*(1-v)+(F[q+1]*(1-u)+F[q+fx+1]*u)*v};
  // may a foot stand here, in room b's own measure?
  const stone=(b,x,z)=>{const h=S.rooms[b].hd;for(const q of h.balls)if(Math.abs(q[1]-z)<1.3&&Math.hypot(q[0]-x,q[1]-z)<q[2]+.05)return true;return false};
  const spot=(x,z)=>{const f=floor(x,z);if(f>-1.02||f<-2.2)return false;const n=Math.floor(z/L),b=W.of(n),h=S.rooms[b].hd,q=z-n*L,p=h.pool;if(p&&((x-p.x)/p.rx)**2+((q-p.z)/p.rz)**2<1&&f<-1.6)return false;return!stone(b,x,q)};
  const clear=(x,z)=>{const r=.20;if(!spot(x,z)||!spot(x+r,z)||!spot(x-r,z)||!spot(x,z+r)||!spot(x,z-r))return false;
    const n=Math.floor(z/L),p=places[W.of(n)],dx=x-p.pos[0],dz=z-n*L-p.pos[2],k=dx*Math.sin(p.yaw)-dz*Math.cos(p.yaw),s=dx*Math.cos(p.yaw)+dz*Math.sin(p.yaw);return!(k<1.15&&k>-1&&Math.abs(s)<p.w/2+.35)};
  const open=(x0,z0,x1,z1)=>{const d=Math.hypot(x1-x0,z1-z0),n=Math.ceil(d/.3);for(let i=1;i<=n;i++)if(!clear(mix(x0,x1,i/n),mix(z0,z1,i/n)))return false;return true};
  // the way through a room: as close to its middle as boulders and pots allow, found once by weighing every step. Every way begins and ends at x = 0
  const middle=(h,z)=>{const K=h.K;let i=0;while(i<K.length-2&&z>K[i+1][0])i++;let t=clamp((z-K[i][0])/(K[i+1][0]-K[i][0]));t=t*t*(3-2*t);return mix(K[i][1],K[i+1][1],t)};
  const wayOf=(b,n)=>{if(ways[b])return ways[b];const h=S.rooms[b].hd,NX=91,gx=a=>-4.5+a*.1,cost=new Float32Array((NZ+1)*NX),from=new Int16Array((NZ+1)*NX),way=new Float32Array(NZ+1),ok2=(x,z)=>{const q=clamp(z,.21,L-.21);return clear(x,n*L+q)};
    for(let e=0;e<=NZ;e++){const z=e*DZ,m=middle(h,z)*.80,ok=[];for(let a=0;a<NX;a++)ok.push(ok2(gx(a),z));
      for(let a=0;a<NX;a++){let close=ok[a]?0:40;for(let q=1;q<=5;q++){if(!ok[a-q])close+=1/q;if(!ok[a+q])close+=1/q}const here=Math.abs(gx(a)-m)*.25+close*.35;
        if(!e){cost[a]=here+Math.abs(gx(a))*9;continue}let best=1e9,f=a;for(let q=-3;q<=3;q++){const o=a+q;if(o<0||o>=NX)continue;const c=cost[(e-1)*NX+o]+q*q*.10;if(c<best){best=c;f=o}}cost[e*NX+a]=best+here;from[e*NX+a]=f}}
    let a=0;for(let q=0;q<NX;q++)if(cost[NZ*NX+q]+Math.abs(gx(q))*9<cost[NZ*NX+a]+Math.abs(gx(a))*9)a=q;way.cost=cost[NZ*NX+a];for(let e=NZ;e>=0;e--){way[e]=gx(a);a=from[e*NX+a]}way[0]=way[NZ]=0;
    for(let k=0;k<4;k++){const o=way.slice();for(let e=1;e<NZ;e++){const v=(o[e-1]+o[e]*2+o[e+1])/4;if(ok2(v,e*DZ))way[e]=v}}
    return ways[b]=way};
  const path=z=>{const n=Math.floor(z/L),b=W.of(n);if(!S.rooms[b])return 0;const w=wayOf(b,n),q=clamp((z-n*L)/DZ,0,NZ-.001),i=q|0;return mix(w[i],w[i+1],q-i)};
  const me={x:path(startZ),z:startZ,y:0,h:0,p:.01,vx:0,vz:0,steps:0,go:0,moving:true,left:null,stuck:0};
  me.y=floor(me.x,me.z);me.h=Math.atan2(path(startZ+3)-me.x,3);
  const speed=()=>Math.hypot(me.vx,me.vz);
  // a painting where it hangs on the row, in room n
  const hung=n=>{const p=places[W.of(n)];return{...p,pos:[p.pos[0],p.pos[1],p.pos[2]+n*L]}};
  // the place to stand in front of it
  const before=n=>{const b=W.of(n);if(!S.rooms[b])return null;if(!spotsOf[b]){const p=hung(n),c=stand(p,1600,900,[60,50,1080,850]),x=c.eye[0],z=c.eye[2],m=[Math.sin(p.yaw),-Math.cos(p.yaw)];let r=null;
      for(const d of[0,.3,-.3,.6,-.6,.9,-.9,1.2])for(const s of[0,.35,-.35,.7,-.7]){const a=x+m[0]*d-m[1]*s,e=z+m[1]*d+m[0]*s;if(!r&&clear(a,e))r=[a,e-n*L]}spotsOf[b]=r||[path(p.pos[2]-2),p.pos[2]-2-n*L]}
    const q=spotsOf[b];return[q[0],q[1]+n*L]};
  const headTo=(x,z)=>Math.atan2(x-me.x,z-me.z);
  // the painting you are looking at, if you could walk up to it
  const facing=(wide=.42,reach=7.5)=>{let best=null,bs=9;const m=W.slot(me.z);for(let n=m-1;n<=m+1;n++){if(!room(n))continue;const p=hung(n),dx=p.pos[0]-me.x,dz=p.pos[2]-me.z,d=Math.hypot(dx,dz);if(d>reach||-(dx*Math.sin(p.yaw)-dz*Math.cos(p.yaw))/d<.12)continue;const a=Math.abs(turnTo(me.h,Math.atan2(dx,dz)))-Math.atan(p.w*.3/d);if(a<wide&&a<bs){bs=a;best=n}}return best};
  let route=null;
  const follow=(x,z,n=null)=>{route={x,z,n,t:0,best:1e9,wait:0}},stop=()=>{route=null};
  /* one moment of walking. want: fwd and side from -1 to 1, turn, fast. Gives back what happened: a step landed, an arrival */
  function step(dt,want){
    const out={step:0,arrived:null,near:null};let dx=0,dz=0,top=want.fast?2.9:1.75,gaze=null,rate=1.3;
    if(route){const r=route,d=Math.hypot(r.x-me.x,r.z-me.z),far=Math.abs(r.z-me.z);let ax=r.x,az=r.z;
      if(d>1.1&&!open(me.x,me.z,r.x,r.z)){const s=Math.sign(r.z-me.z)||1,b=me.z+s*Math.min(1.5,Math.max(.5,far));ax=far>.8?path(b):r.x;az=far>.8?b:r.z}
      const l=Math.hypot(ax-me.x,az-me.z)||1;dx=(ax-me.x)/l;dz=(az-me.z)/l;top=Math.min(d>7?2.6:2.0,.30+Math.sqrt(2*1.7*Math.max(0,d-.12)));
      const pp=r.n!==null&&hung(r.n).pos;if(pp&&Math.hypot(pp[0]-me.x,pp[2]-me.z)<6.8)gaze=headTo(pp[0],pp[2]);else if(d>.8)gaze=Math.atan2(dx,dz);rate=2.1;
      if(d<r.best-.03){r.best=d;r.wait=0}else r.wait+=dt;
      if(d<.22||r.wait>.5){out.arrived=r;route=null}}
    else if(want.fwd||want.side){
      let h=me.h;const f=want.fwd;
      if(f>0&&!want.side){const i=facing();
        if(i!==null&&i!==me.left){const s=before(i),d=Math.hypot(s[0]-me.x,s[1]-me.z);if(d<.55)out.near=i;else{h=headTo(s[0],s[1]);if(Math.abs(turnTo(me.h,h))>1.5)h=me.h}if(!want.hold){const q=hung(i).pos;gaze=headTo(q[0],q[2]);rate=1.0}}
        else{const s=Math.cos(me.h)>=0?1:-1,b=me.z+s*1.9,g=headTo(path(b),b),off=turnTo(me.h,g);if(Math.abs(off)<1.15){h=me.h+off*.92;if(!want.hold){gaze=g;rate=.9}}}}
      const sx=Math.sin(h),cz=Math.cos(h);dx=sx*f-Math.cos(me.h)*want.side;dz=cz*f+Math.sin(me.h)*want.side;const l=Math.hypot(dx,dz)||1,k=Math.min(1,l);dx=dx/l*k;dz=dz/l*k;if(f<0)top*=.72;
    }
    if(me.left!==null){const p=hung(me.left).pos;if(Math.hypot(p[0]-me.x,p[2]-me.z)>5.6||facing(.42,9)!==me.left&&facing(1.2,9)!==me.left)me.left=null}
    // legs: push off over a quarter of a second, settle a little faster; each stride surges
    const v0=speed(),surge=1+.13*Math.cos(TAU*(me.steps-.18))*clamp(v0),tx=dx*top*surge,tz=dz*top*surge,go=dx||dz,k=1-Math.exp(-dt*(go?4.2:6.5));me.vx+=(tx-me.vx)*k;me.vz+=(tz-me.vz)*k;
    const v=speed(),l=v*dt;let moved=0;
    if(l>1e-5){const a=Math.atan2(me.vx,me.vz);for(const o of[0,.35,-.35,.7,-.7,1.05,-1.05,1.35,-1.35]){const q=l*Math.cos(o),x=me.x+Math.sin(a+o)*q,z=me.z+Math.cos(a+o)*q;if(clear(x,z)||!clear(me.x,me.z)&&Math.abs(x-path(z))<Math.abs(me.x-path(me.z))){me.x=x;me.z=z;moved=q;if(o){me.vx=Math.sin(a+o)*v*Math.cos(o*.5);me.vz=Math.cos(a+o)*v*Math.cos(o*.5)}break}}if(!moved){me.vx*=.6;me.vz*=.6}}
    const s0=me.steps;if(v<.12&&!go)me.steps+=(Math.round(me.steps)-me.steps)*(1-Math.exp(-dt*7));else me.steps+=moved/(.50+.13*v);if(Math.floor(me.steps+.02)>Math.floor(s0+.02)&&moved)out.step=clamp(v/1.8,.25,1.2);
    me.go+=(clamp(v/1.5)-me.go)*(1-Math.exp(-dt*6));
    me.h+=(want.turn||0)*dt*1.7;if(gaze!==null)me.h+=clamp(turnTo(me.h,gaze)*rate,-1.5,1.5)*dt*Math.min(1,v+(route?.5:0));
    if(!want.hold&&go)me.p+=(.01-me.p)*(1-Math.exp(-dt*.9));
    {const f=floor(me.x,me.z);if(f<0)me.y+=(f-me.y)*(1-Math.exp(-dt*7))}return out}
  // what the eyes see, with the give of each step in it
  const eyes=(asp,lx=0,ly=0,calm)=>{const g=calm?0:me.go,a=TAU*me.steps,b=-.030*g*Math.cos(a),s=.020*g*Math.sin(a/2),h=me.h-lx*.10,p=clamp(me.p+ly*.06,-.7,.7)-.006*g*Math.cos(a),e=[me.x-Math.cos(h)*s,me.y+EYE+b,me.z+Math.sin(h)*s];
    return{eye:e,at:[e[0]+Math.sin(h)*Math.cos(p)*4,e[1]+Math.sin(p)*4,e[2]+Math.cos(h)*Math.cos(p)*4],tan:asp>1?.56:Math.min(.86,.50/Math.max(asp,.45)*.8),ox:0,oy:0,roll:.0045*g*Math.sin(a/2)}};
  // where a line from the eye meets the floor
  const ground=(e,d)=>{for(let t=.4;t<14;t+=.12){const x=e[0]+d[0]*t,y=e[1]+d[1]*t,z=e[2]+d[2]*t,f=floor(x,z);if(y<=f){return f<-1&&clear(x,z)?[x,f,z]:null}}return null};
  const put=(x,z,h)=>{me.x=x;me.z=z;me.y=floor(x,z);if(h!=null)me.h=h;me.vx=me.vz=0;me.go=0;me.steps=Math.round(me.steps)};
  return{me,path,floor,clear,open,before,hung,wayOf,facing,follow,stop,step,eyes,ground,put,headTo,speed,get route(){return route}}}

// a painting turns a little towards someone walking by
const nod=(p,eye)=>{const dx=eye[0]-p.pos[0],dz=eye[2]-p.pos[2],d=Math.hypot(dx,dz);return clamp(turnTo(p.yaw,Math.atan2(dx,-dz)),-.30,.30)*(1-clamp((d-3.2)/6))};
/* Stand square in front of painting p so that it fits the box [x0,y0,x1,y1] (pixels) of a W x H screen. fill: cover the whole box instead. */
const stand=(p,W,H,box,fill,pan=0)=>{const T=-Math.sign(p.yaw)*.16,yaw=p.yaw+T,n=[Math.sin(yaw),0,-Math.cos(yaw)],bw=box[2]-box[0],bh=box[3]-box[1];
  let ppm=fill?Math.max(bw/p.w,bh/p.h):Math.min(bw/(p.w+.16),bh/(p.h+.16)),r=[-Math.cos(yaw),0,-Math.sin(yaw)],tan=.52,d=H/(2*tan*ppm);if(d>3.9){d=3.9;tan=H/(2*d*ppm)}if(d<1.9){d=1.9;tan=H/(2*d*ppm)}
  const slack=fill?Math.max(0,(p.w*ppm-bw)/2/ppm):0,s=clamp(pan,-1,1)*slack,c=[p.pos[0]+r[0]*s,p.pos[1],p.pos[2]+r[2]*s];
  return{eye:[c[0]+n[0]*d,c[1],c[2]+n[2]*d],at:c,tan,ox:(box[0]+box[2])/W-1,oy:1-(box[1]+box[3])/H,turn:T,slack,roll:0}};
const between=(a,b,t)=>{const k=ease(clamp(t)),m=(p,q)=>p.map((v,i)=>mix(v,q[i],k)),da=a.at.map((v,i)=>v-a.eye[i]),db=b.at.map((v,i)=>v-b.eye[i]),la=Math.hypot(...da),lb=Math.hypot(...db),eye=m(a.eye,b.eye),dir=da.map((v,i)=>mix(v/la,db[i]/lb,k));
  return{eye,at:eye.map((v,i)=>v+dir[i]*4),tan:mix(a.tan,b.tan,k),ox:mix(a.ox,b.ox,k),oy:mix(a.oy,b.oy,k),roll:mix(a.roll||0,b.roll||0,k)}};
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>a.map((v,i)=>v-b[i]),cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nr=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)};
// the line from the eye through a point of the screen (x, y from -1 to 1)
const ray=(cam,asp,x,y)=>{const f=nr(sub(cam.at,cam.eye)),r=nr(cr(f,[0,1,0])),u=cr(r,f),X=(x-cam.ox)*cam.tan*asp,Y=(y-cam.oy)*cam.tan;return nr(f.map((v,i)=>v+r[i]*X+u[i]*Y))};
// which painting is on that line, and how far
const pick=(cam,frames,d,reach=15)=>{let best=-1,bt=reach;frames.forEach((q,i)=>{const k=dot(d,q.f);if(k>-.02)return;const t=dot(sub(q.pos,cam.eye),q.f)/k;if(t<0||t>bt)return;const h=sub(cam.eye.map((v,j)=>v+d[j]*t),q.pos);if(Math.abs(dot(h,q.r))<q.w/2+.10&&Math.abs(h[1])<q.h/2+.10){best=i;bt=t}});return{i:best,t:bt}};
const unit=c=>{const d=[0,1,2].map(k=>c.at[k]-c.eye[k]),l=Math.hypot(...d)||1;return d.map(v=>v/l)};
return{make,EYE,unit,nod,stand,between,ray,pick,ease,clamp,mix,turnTo}})();
if(typeof module!=='undefined')module.exports=Walk;
