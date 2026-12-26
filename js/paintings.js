/* The living paintings. Each is a fixed map of numbered slots; light() only ever recolors the slots. */
const Paintings = (() => {
const TAU=Math.PI*2, TONE=new Uint8Array(8192);for(let i=0;i<8192;i++){const v=(i/8191)**2*6;TONE[i]=Math.round(255*(1-Math.exp(-3*v))**(1/1.8))}
const tone=v=>v<=0?0:TONE[v>=6?8191:Math.sqrt(v/6)*8191|0], mix=(a,b,t)=>a+(b-a)*t, clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v;
const reader=raw=>{let o=0;const u8=k=>raw.subarray(o,o+=k),u16=(k,mx,sq)=>{const b=u8(k*2),f=new Float32Array(k);for(let i=0;i<k;i++){const v=(b[i*2]|b[i*2+1]<<8)/65535;f[i]=sq?v*v*mx:v*mx}return f},un=(k,mx)=>{const b=u8(k),f=new Float32Array(k);for(let i=0;i<k;i++)f[i]=(b[i]/255)**2*mx;return f};return{u8,u16,un}};
// slot map as two bytes a pixel for the graphics chip, and how much of each slot sits in each of six patches, for the light it throws
function common(s,j,lo,hi){const N=j.W*j.H,la=new Uint8Array(N*2),w=new Float32Array(j.n*6);
  for(let y=0,i=0;y<j.H;y++){const r=y*2<j.H?0:3;for(let x=0;x<j.W;x++,i++){la[i*2]=lo[i];la[i*2+1]=hi[i];w[(lo[i]|hi[i]<<8)*6+r+(x*3/j.W|0)]++}}
  for(let i=0;i<w.length;i++)w[i]*=6/N;
  s.la=la;s.w=w;s.out=new Uint8Array(65536*4);s.lin=new Float32Array(j.n*3);s.glow=new Float32Array(18);return s}
function finish(s){const{n,lin,out,w,glow}=s;glow.fill(0);
  for(let i=0,k=0,o=0,q=0;i<n;i++,k+=3,o+=4,q+=6){const r=lin[k],g=lin[k+1],b=lin[k+2];out[o]=tone(r);out[o+1]=tone(g);out[o+2]=tone(b);out[o+3]=255;
    for(let z=0;z<6;z++){const v=w[q+z];if(v){glow[z*3]+=v*r;glow[z*3+1]+=v*g;glow[z*3+2]+=v*b}}}}

function campfire(j,raw){
  const R=reader(raw),N=j.W*j.H,n=j.n,lo=R.u8(N),hi=R.u8(N);
  const s=common({j,n},j,lo,hi);Object.assign(s,{A:R.u16(n*3,4,1),F:R.u16(n*3,8,1),D:R.u16(n*3,2,1),m:R.u16(n,2,1),ph:R.u16(n,TAU),ix:R.u16(n,65535),x:R.u16(n,65535/16),y:R.u16(n,65535/16),ty:R.u8(n)});
  s.WA=R.un(j.nw*72,2);s.WF=R.un(j.nw*72,4);s.L=R.un(j.nf*40,1);s.fly=new Float32Array(n*3);
  const bins=new Map();for(let i=0;i<n;i++)if(s.ty[i]===5){const k=(s.y[i]>>5)*64+(s.x[i]>>5);(bins.get(k)||bins.set(k,[]).get(k)).push(i)}
  const loopAt=(o,u)=>{const f=(n,p)=>Math.sin(TAU*n*u+p);return[o.x+o.ax*(.7*f(o.n[0],o.p[0])+.3*f(o.n[1],o.p[1])),o.y+o.ay*(.7*f(o.n[2],o.p[2])+.3*f(o.n[3],o.p[3]))]};
  s.light=(t,c)=>{ // c.fire 0..1.3, c.night 0 (last of the sunset) .. 1 (deep night), c.flies 0..1
    const{A,F,D,m,ph,ix,x,y,ty,WA,WF,L,fly,lin}=s;fly.fill(0);const lv=c.fire,nt=c.night;
    const f=lv*(1+.085*Math.sin(t*7.3)+.06*Math.sin(t*11.9+1)+.05*Math.sin(t*17.7+2)+.05*Math.sin(t*2.1));
    const dusk=clamp(1-nt/.55)**1.5, cold=nt<.6?mix(1.3,1,nt/.6):mix(1,.34,(nt-.6)/.4), lamp=mix(.8,1,clamp(nt*2)), star=clamp((nt-.12)/.5)*(1+.9*clamp((nt-.6)/.4)), haze=mix(1.25,.55,nt);
    const wq=t/11%1*24,w0=wq|0,w1=(w0+1)%24,wf=wq-w0,lq=t/3.1%1*40,l0=lq|0,l1=(l0+1)%40,lf=lq-l0;let fi=0;const FN=68;
    for(const o of j.movers){let px,py,b,R;
      if(o.k){const u=(t/o.P+o.q)%1;px=o.x+o.dx*u+Math.sin(u*7+o.q*9)*o.a*u;py=o.y-o.h*u;b=lv*(1-u)**1.4*Math.min(1,u*9)*1.9;R=5*o.s}
      else{const on=clamp(c.flies*(FN+4)-((fi*29)%FN));fi++;if(!on)continue;[px,py]=loopAt(o,t/60%1);const v=Math.sin(t*o.w+o.q)*.5+.5;b=(.06+.94*v*v*(3-2*v))*on;R=23*o.s}
      for(let by=py-R>>5;by<=py+R>>5;by++)for(let bx=px-R>>5;bx<=px+R>>5;bx++)for(const i of bins.get(by*64+bx)||[]){const d=Math.hypot(x[i]-px,y[i]-py)/o.s;if(d*o.s>R)continue;const k=i*3;
        if(o.k){const v=b*Math.exp(-d*d*.45);fly[k]+=v*1.6;fly[k+1]+=v*.62;fly[k+2]+=v*.12}else{const v=b*(1.5*Math.exp(-d*d*.19)+.17*Math.exp(-d/5.5)*(1-d/23));fly[k]+=v*.74;fly[k+1]+=v;fly[k+2]+=v*.24}}}
    for(let i=0,k=0;i<n;i++,k+=3){let a0,a1,a2,f0,f1,f2;const T=ty[i];
      if(T===3){const a=(ix[i]*24+w0)*3,b=(ix[i]*24+w1)*3;a0=mix(WA[a],WA[b],wf);a1=mix(WA[a+1],WA[b+1],wf);a2=mix(WA[a+2],WA[b+2],wf);f0=mix(WF[a],WF[b],wf);f1=mix(WF[a+1],WF[b+1],wf);f2=mix(WF[a+2],WF[b+2],wf)}
      else{a0=A[k];a1=A[k+1];a2=A[k+2];f0=F[k];f1=F[k+1];f2=F[k+2]}
      const c0=Math.min(a0,a2*.62),c1=Math.min(a1,a2*1.15);              // the cold part of the still light; the rest is lantern
      let r=c0*cold+(a0-c0)*lamp+f*f0+D[k]*dusk,g=c1*cold+(a1-c1)*lamp+f*f1+D[k+1]*dusk,b=a2*cold+f*f2+D[k+2]*dusk;
      if(T===0){if(m[i]){const v=m[i]*haze*(.5+.5*Math.sin(ph[i]-t*.42));r+=v*(.42+dusk*.8);g+=v*.86;b+=v}}
      else if(T===1){const v=m[i]*lv*(.5+.5*Math.sin(ph[i]-t*1.25));r+=v*.8;g+=v*.9;b+=v}
      else if(T===2){const p=ph[i],v=star*m[i]*(.56+.30*Math.sin(t*(.55+p*.13)+p*5)+.14*Math.sin(t*1.7+p*9));r+=v*.9;g+=v*.96;b+=v}
      else if(T===4){const v=mix(L[ix[i]*40+l0],L[ix[i]*40+l1],lf)*Math.min(1,lv*1.15);if(v>.001){r+=2.3*v**1.1;g+=1.15*v**1.9;b+=.3*v**3.4}}
      else if(T===5){const q=ix[i]>.5,v=m[i]*(q?lv:haze)*(.5+.5*Math.sin(ph[i]-t*(q?1.25:.42)));r+=fly[k]+v*(q?.8:.42);g+=fly[k+1]+v*(q?.9:.86);b+=fly[k+2]+v}
      lin[k]=r;lin[k+1]=g;lin[k+2]=b}
    finish(s)};
  return s}

function waterfall(j,raw){
  const R=reader(raw),N=j.W*j.H,n=j.n,lo=R.u8(N),hi=R.u8(N);
  const s=common({j,n},j,lo,hi);Object.assign(s,{A:R.u16(n*3,2,1),D:R.u16(n*3,2,1),m:R.u16(n,2,1),ph:R.u16(n,TAU),ix:R.u16(n,65535),ty:R.u8(n)});
  s.WA=R.un(j.nw*216,1);s.WD=R.un(j.nw*216,2); // the pool, painted with no water, some and all of it
  s.B=R.un(j.nf*32,2.5);s.Q=R.un(j.nf*32,1);
  s.light=(t,c)=>{ // c.flow 0..1, c.dawn 0 (moonlight) .. 1 (sunrise), c.mist 0..1
    const{A,D,m,ph,ix,ty,WA,WD,B,Q,lin}=s,h=c.dawn,kM=mix(1,.12,h*h*(3-2*h)),kD=h**1.7,star=clamp(1-h*2.4),w=[.155*kM+.80*kD,.235*kM+.60*kD,.335*kM+.50*kD],ms=c.mist*1.7,mc=[(.42*kM+4.2*kD)*ms,(.80*kM+3.0*kD)*ms,(1.05*kM+2.5*kD)*ms];
    const wq=t/7%1*24,w0=wq|0,w1=(w0+1)%24,wf=wq-w0,lq=t/3.4%1*32,l0=lq|0,l1=(l0+1)%32,lf=lq-l0;
    const some=c.flow<.4,fa=some?0:72,ff=some?c.flow/.4:(c.flow-.4)/.6,wet=clamp(c.flow/.1);
    const pool=(W,o)=>mix(mix(W[o+w0*3],W[o+w1*3],wf),mix(W[o+72+w0*3],W[o+72+w1*3],wf),ff);
    for(let i=0,k=0;i<n;i++,k+=3){let r=A[k]*kM+D[k]*kD,g=A[k+1]*kM+D[k+1]*kD,b=A[k+2]*kM+D[k+2]*kD;const T=ty[i];
      if(T===0){if(m[i]){const v=m[i]*(.5+.5*Math.sin(ph[i]-t*.5));r+=v*mc[0];g+=v*mc[1];b+=v*mc[2]}}
      else if(T===2){const p=ph[i],v=star*m[i]*(.56+.30*Math.sin(t*(.55+p*.13)+p*5)+.14*Math.sin(t*1.7+p*9));r+=v*.9;g+=v*.96;b+=v}
      else if(T===3){const o=ix[i]*216+fa;r=pool(WA,o)*kM+pool(WD,o)*kD;g=pool(WA,o+1)*kM+pool(WD,o+1)*kD;b=pool(WA,o+2)*kM+pool(WD,o+2)*kD}
      else if(T===4){const o=ix[i]*32,v=clamp((c.flow-m[i])/.16+.5)*wet,q=1-mix(Q[o+l0],Q[o+l1],lf)*v*.93,e=mix(B[o+l0],B[o+l1],lf)*v;y=ph[i]/TAU*.045;r=r*q+w[0]*e+y*mc[0];g=g*q+w[1]*e+y*mc[1];b=b*q+w[2]*e+y*mc[2]}
      lin[k]=r;lin[k+1]=g;lin[k+2]=b}
    finish(s)};
  return s}

/* The newer paintings share one kind of file: a few layers of light that are added together, a swell (how much m, and when ph) and rows of loops */
function opened(j,raw){
  const R=reader(raw),N=j.W*j.H,n=j.n,s=common({j,n},j,R.u8(N),R.u8(N));for(const[k,mx]of j.layers)s[k]=R.u16(n*3,mx,1);
  s.m=R.u16(n,2,1);s.ph=R.u16(n,TAU);s.ix=R.u16(n,65535);s.ty=R.u8(n).slice();for(const l of j.loops)s[l.name]=R.un(l.n*l.C,l.mx);return s}
// sine by table: fast enough to ask fifty thousand times a frame
const SIN=new Float32Array(4097);for(let i=0;i<4097;i++)SIN[i]=Math.sin(i/4096*TAU);
const sin=x=>SIN[((x/TAU%1+1)%1)*4096|0];
// time that runs faster or slower with a control, without jumping
const clock=()=>{let a=0,l=null;return(t,k)=>{if(l!==null&&t>l&&t-l<1)a+=(t-l)*k;l=t;return a}};

function starry(j,raw){const s=opened(j,raw),{N,S,V,m,ph,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.wind, c.stars, c.lamps: 0..1
    const a=run(t,.25+1.9*c.wind),w=.25+.95*c.wind,st=(.05+1.25*c.stars)*(1+.05*Math.sin(t*.9)),nt=.80+.28*c.stars,lv=c.lamps*1.45*(1+.03*Math.sin(t*5.1)+.03*Math.sin(t*8.7));
    for(let i=0,k=0;i<n;i++,k+=3){let q=1;if(m[i]>.02)q=1+m[i]*w*sin(ph[i]-a*1.5);lin[k]=(N[k]*nt+S[k]*st)*q+V[k]*lv;lin[k+1]=(N[k+1]*nt+S[k+1]*st)*q+V[k+1]*lv;lin[k+2]=(N[k+2]*nt+S[k+2]*st)*q+V[k+2]*lv}
    finish(s)};return s}
// where a loop of C moments stands: [this, next, how far between]
const beat=(p,C)=>{const q=((p%1)+1)%1*C,a=q|0;return[a,(a+1)%C,q-a]};
function kambara(j,raw){const s=opened(j,raw),{E,L,m,ix,ty,snow,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.snow, c.dusk, c.lamps: 0..1
    const[a,b,f]=beat(run(t,1/7.5),64),d=c.dusk,e=[mix(1.05,.10,d**.8),mix(1.02,.145,d**.8),mix(1.02,.27,d**.8)],lv=c.lamps*mix(.55,1.35,d)*(1+.02*Math.sin(t*4.3)+.02*Math.sin(t*7.7)),sn=[e[0]*1.05+.03,e[1]*1.1+.035,e[2]*1.1+.05];
    for(let i=0,k=0;i<n;i++,k+=3){let r=E[k]*e[0]+L[k]*lv,g=E[k+1]*e[1]+L[k+1]*lv,q=E[k+2]*e[2]+L[k+2]*lv;
      if(ty[i]===2){const on=clamp((c.snow*1.12-m[i])*8);if(on){const o=ix[i]*64,v=Math.min(1,mix(snow[o+a],snow[o+b],f)*on*1.5);r+=(sn[0]*.62-r)*v;g+=(sn[1]*.62-g)*v;q+=(sn[2]*.62-q)*v}}
      lin[k]=r;lin[k+1]=g;lin[k+2]=q}
    finish(s)};return s}
function lilies(j,raw){const s=opened(j,raw),{M,A,B,m,ph,ty,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.hour (morning, evening), c.breeze, c.bloom: 0..1
    const h=c.hour,e=h*h*(3-2*h),kM=(1-e)*1.02,kA=e*.98,a=run(t,.20+1.5*c.breeze),w=.25+1.35*c.breeze,fr=kM+e*1.05,fg=kM+e*.70,fb=kM+e*.50;
    for(let i=0,k=0;i<n;i++,k+=3){let q=1;if(m[i]>.05&&ty[i]===0)q=1+m[i]*w*(sin(ph[i]-a*1.6)+.35*sin(ph[i]*2+a*1.1));let r=(M[k]*kM+A[k]*kA)*q,g=(M[k+1]*kM+A[k+1]*kA)*q,b=(M[k+2]*kM+A[k+2]*kA)*q;
      if(ty[i]===3){const v=clamp((c.bloom*1.1-m[i])*12);if(v){r+=(B[k]*fr-r)*v;g+=(B[k+1]*fg-g)*v;b+=(B[k+2]*fb-b)*v}}
      lin[k]=r;lin[k+1]=g;lin[k+2]=b}
    finish(s)};return s}
function tea(j,raw){const s=opened(j,raw),{D,S,m,ph,ty,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.hour (before dawn, morning), c.mist, c.breeze: 0..1
    const h=c.hour,kD=mix(.55,1.05,h),kS=(h*1.05)**1.5*1.25,a=run(t,.3+1.3*c.breeze),ms=c.mist*1.45,fr=.055*kD+.50*kS,fg=.085*kD+.36*kS,fb=.135*kD+.26*kS,w=.05+.30*c.breeze;
    for(let i=0,k=0;i<n;i++,k+=3){const T=ty[i];let q=1,f=m[i]*ms;if(T===1)q=1+w*sin(ph[i]-a*1.7);else f*=.72+.42*sin(ph[i]-a*.35);f=f>.96?.96:f<0?0:f;
      lin[k]=(D[k]*kD+S[k]*kS*q)*(1-f)+fr*f;lin[k+1]=(D[k+1]*kD+S[k+1]*kS*q)*(1-f)+fg*f;lin[k+2]=(D[k+2]*kD+S[k+2]*kS*q)*(1-f)+fb*f}
    finish(s)};return s}
function monsoon(j,raw){const s=opened(j,raw),{E,L,m,ix,ty,rain,flame,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.rain, c.dusk, c.lamp: 0..1
    const[a,b,f]=beat(run(t,1/1.5*(.75+.35*c.rain)),48),[p,q,o]=beat(t/2.9,40),d=c.dusk,e=[mix(1.12,.085,d**.75),mix(1.10,.125,d**.75),mix(1.06,.21,d**.75)],gust=1+.06*Math.sin(t*.7)*c.rain,fl=c.lamp*(1+.05*Math.sin(t*6.1)+.05*Math.sin(t*9.7+1)+.04*Math.sin(t*2.3)),lv=fl*mix(.85,1.30,d);
    for(let i=0,k=0;i<n;i++,k+=3){let r=E[k]*e[0]+L[k]*lv,g=E[k+1]*e[1]+L[k+1]*lv,u=E[k+2]*e[2]+L[k+2]*lv;
      if(ty[i]===2){const on=clamp((c.rain*1.15-m[i])*8);if(on){const x=ix[i]*48,v=mix(rain[x+a],rain[x+b],f)*on*gust;r+=(e[0]*.46+lv*L[k]*.6)*v;g+=(e[1]*.50+lv*L[k+1]*.6)*v;u+=(e[2]*.53+lv*L[k+2]*.6)*v}}
      else if(ty[i]===4&&c.lamp>.01){const x=ix[i]*40,v=mix(flame[x+p],flame[x+q],o)*clamp(c.lamp*3);r+=2.4*v**1.2;g+=1.35*v**1.8;u+=.5*v**3}
      lin[k]=r;lin[k+1]=g;lin[k+2]=u}
    finish(s)};return s}
function lamps(j,raw){const s=opened(j,raw),{N,G,V,m,ph,ix,ty,boats,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.lamps (how many), c.dusk (sunset glow to night), c.flow: 0..1
    const[a,b,f]=beat(run(t,c.flow*c.flow*.16+.035*c.flow),48),d=c.dusk,kN=mix(1.05,.72,d),kG=(1-d)**1.5*1.15,on=[clamp(c.lamps*3.2),clamp(c.lamps*3.2-1),clamp(c.lamps*3.2-2)],fk=1+.03*Math.sin(t*5.3)+.03*Math.sin(t*8.1),lv=fk*mix(.85,1.1,d),st=clamp((d-.1)*1.6),q=t*(.35+.9*c.flow);
    for(let i=0,k=0;i<n;i++,k+=3){const T=ty[i];let x=1;if(T===0&&m[i]>.03)x=1+m[i]*1.5*(sin(ph[i]+q*1.3)+.4*sin(ph[i]*2-q));let r=(N[k]*kN+G[k]*kG)*x+V[k]*fk,g=(N[k+1]*kN+G[k+1]*kG)*x+V[k+1]*fk,u=(N[k+2]*kN+G[k+2]*kG)*x+V[k+2]*fk;
      if(T===2){const o=ix[i]*144;let v=0;for(let z=0;z<3;z++)if(on[z]>0)v+=mix(boats[o+z*48+a],boats[o+z*48+b],f)*on[z];v*=lv;if(v>.002){r+=1.9*v**1.15;g+=.80*v**1.45;u+=.22*v**2.2}}
      else if(T===1){const p=ph[i],v=st*m[i]*(.6+.3*sin(t*(.55+p*.13)+p*5));r+=v*.9;g+=v*.95;u+=v}
      lin[k]=r;lin[k+1]=g;lin[k+2]=u}
    finish(s)};return s}
function ghat(j,raw){const s=opened(j,raw),{N,G,V,m,ph,ix,ty,flames,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.lights (temples, houses, strings of bulbs), c.dusk (sunset to night), c.aarti (the fire that goes round, and its smoke): 0..1
    const[a,b,f]=beat(t/6.4,48),d=c.dusk,kN=mix(1.12,.62,d),kG=(1-d)**1.6*1.05,lv=c.lights*mix(1.0,1.28,d)*(1+.012*Math.sin(t*2.1)),st=clamp((d-.15)*1.5),q=run(t,1.15),af=clamp(c.aarti*1.6)*(1+.04*Math.sin(t*6.3)+.03*Math.sin(t*9.9)),sm=c.aarti*.85,sr=.10*kN+.30*af+.10*lv+.08*kG,sg=.13*kN+.15*af+.06*lv+.03*kG,sb=.19*kN+.07*af+.03*lv+.03*kG;
    for(let i=0,k=0;i<n;i++,k+=3){const T=ty[i];let x=1;if(T===0&&m[i]>.03)x=1+m[i]*1.25*(sin(ph[i]-q*1.25)+.4*sin(ph[i]*2+q*.8));let r=(N[k]*kN+G[k]*kG+V[k]*lv)*x,g=(N[k+1]*kN+G[k+1]*kG+V[k+1]*lv)*x,u=(N[k+2]*kN+G[k+2]*kG+V[k+2]*lv)*x;
      if(T===2){if(af>.01){const o=ix[i]*48,v=mix(flames[o+a],flames[o+b],f)*af;if(v>.002){r+=1.9*v**1.15;g+=.95*v**1.35;u+=.32*v*v}}}
      else if(T===3){const v=m[i]*sm*(.72+.42*sin(ph[i]-q*.45));r+=(sr-r)*v;g+=(sg-g)*v;u+=(sb-u)*v}
      else if(T===1){const p=ph[i],v=st*m[i]*(.6+.3*sin(t*(.55+p*.13)+p*5));r+=v*.9;g+=v*.95;u+=v}
      lin[k]=r;lin[k+1]=g;lin[k+2]=u}
    finish(s)};return s}
function maple(j,raw){const s=opened(j,raw),{D,S,m,ph,ix,ty,fall,lin,n}=s,run=clock();
  s.light=(t,c)=>{ // c.leaves (how many are falling), c.hour (first light to last sun), c.breeze: 0..1
    const[a,b,f]=beat(run(t,(.085+.085*c.breeze)),64),h=c.hour,e=Math.sin(Math.min(1,h*1.25+.12)*Math.PI*.5),kD=mix(.34,.88,e)*mix(1,.62,clamp(h*2.2-1.2)),dr=mix(.72,1,e),db=mix(1.35,1,e)*mix(1,1.08,h),kS=1.25*clamp(h*1.5)**1.2*mix(1,.92,h),sg=mix(1.05,.70,h*h),sb=mix(1.1,.42,h*h),q=run2(t,.5+1.5*c.breeze),w=.22+1.0*c.breeze;
    for(let i=0,k=0;i<n;i++,k+=3){const T=ty[i];let x=1;if(T===1)x=Math.max(0,1+m[i]*w*(sin(ph[i]-q*1.4)+.5*sin(ph[i]*2+q*.9)));const s0=kS*x;let r=D[k]*kD*dr+S[k]*s0,g=D[k+1]*kD+S[k+1]*s0*sg,u=D[k+2]*kD*db+S[k+2]*s0*sb;
      if(T===2){const on=clamp((c.leaves*1.1-m[i])*9);if(on){const o=ix[i]*64,v=mix(fall[o+a],fall[o+b],f)*on;if(v>.01){const z=.5+.5*sin(ph[i]),l=.62*kD+.55*kS;r+=((.46+.12*z)*l-r)*v;g+=((.035+.115*z)*l*mix(1,sg,.5)-g)*v;u+=((.018+.012*z)*l-u)*v}}}
      lin[k]=r;lin[k+1]=g;lin[k+2]=u}
    finish(s)};const run2=clock();return s}

return{campfire,waterfall,starry,kambara,lilies,tea,monsoon,lamps,ghat,maple};
})();
if(typeof module!=='undefined')module.exports=Paintings;
