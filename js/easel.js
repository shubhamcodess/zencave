/* Does the heavy lifting away from the page's own thread, so walking never waits: opens paintings, recolours their slots, and cuts rooms out of their files.
   Runs as a worker. If the browser gives no worker, the page runs the same code itself. */
function Easel(post,P,Slots,base,mark={}){
  const live=[],get=async n=>{for(let t=0;;t++)try{const r=await fetch(base+n+(mark[n]?'?'+mark[n]:''));if(!r.ok)throw Error(n+' '+r.status);return await r.arrayBuffer()}catch(e){if(t===2)throw e;await new Promise(y=>setTimeout(y,600*3**t))}};
  const inflate=async b=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  const wake=async(i,key)=>{live[i]=null;const{j,raw}=await Slots.open(await get('paint/'+key+'.bin')),s=P[key](j,raw);live[i]=s;const la=s.la;s.la=null;post({is:'awake',i,W:j.W,H:j.H,la},[la.buffer])};
  // a room: its wall as a grid of distances from a wandering centre line, its floor, and the things lying in it
  const room=async b=>{const a=await get('room/room'+b+'.bin'),dv=new DataView(a),h=dv.getUint32(4,true),hd=JSON.parse(new TextDecoder().decode(new Uint8Array(a,8,h))),d=await inflate(new Uint8Array(a,8+h));let o=0;
    const u=n=>d.subarray(o,o+=n),run=(R,C)=>{const l=u(R*C),m=u(R*C),v=new Uint16Array(R*C);for(let r=0;r<R;r++){let s=0;for(let c=0;c<C;c++){const i=r*C+c;v[i]=s=s+(l[i]|m[i]<<8)&65535}}return v};
    const C=hd.mu+1,R=hd.mt,L=hd.L,K=hd.K,qr=run(R,C),qz=run(R,C),[fz,fx]=hd.floor,qf=run(fz,fx),floor=new Float32Array(fz*fx);for(let i=0;i<floor.length;i++)floor[i]=qf[i]===65535?9:qf[i]/13000-3;
    const cx=z=>{let i=0;while(i<K.length-2&&z>=K[i+1][0])i++;let t=(z-K[i][0])/(K[i+1][0]-K[i][0]);t=t<0?0:t>1?1:t;t=t*t*(3-2*t);return K[i][1]+(K[i+1][1]-K[i][1])*t};
    const n=hd.prop.n,f=hd.prop.f,lo=u(n*3),hi=u(n*3),nn=u(n*3),cc=u(n*3),vv=u(n*3),il=u(f),ih=u(f),ring=new Int8Array(u(R*3)),pv=new Uint8Array(n*20),pi=new Uint16Array(f);
    for(let i=0;i<n;i++){const q=i*20;for(let k=0;k<3;k++){pv[q+k*2]=lo[k*n+i];pv[q+k*2+1]=hi[k*n+i];pv[q+8+k]=nn[k*n+i];pv[q+12+k]=cc[k*n+i]}pv[q+15]=vv[2*n+i];pv[q+16]=vv[i];pv[q+17]=vv[n+i]}for(let i=0,v=0;i<f;i++)pi[i]=v=v+(il[i]|ih[i]<<8)&65535;
    // points and the way each one faces
    const X=new Float32Array(R*C*3);for(let a=0;a<R;a++){const th=(a/R)*Math.PI*2+Math.PI/hd.nt,c=Math.cos(th),s=Math.sin(th);for(let e=0;e<C;e++){const i=a*C+e,r=qr[i]/65535*7,z=e===0?0:e===C-1?L:e/hd.mu*L+(qz[i]/65535-.5)*6;X[i*3]=cx(z)+c*r;X[i*3+1]=s*r;X[i*3+2]=z}}
    const rock=new ArrayBuffer((R+1)*C*16),pu=new Uint16Array(rock),pn=new Int8Array(rock);
    for(let a=0;a<=R;a++){const A=a%R,p=((A+R-1)%R)*C,q=((A+1)%R)*C;for(let e=0;e<C;e++){const i=A*C+e,l=(A*C+Math.max(0,e-1))*3,r=(A*C+Math.min(C-1,e+1))*3,u0=(p+e)*3,d0=(q+e)*3,k=i*3,o=(a*C+e)*8;let x,y,z;
        if(e===0||e===C-1){x=ring[A]/127;y=ring[R+A]/127;z=ring[2*R+A]/127}
        else{const ax=X[d0]-X[u0],ay=X[d0+1]-X[u0+1],az=X[d0+2]-X[u0+2],bx=X[r]-X[l],by=X[r+1]-X[l+1],bz=X[r+2]-X[l+2];x=ay*bz-az*by;y=az*bx-ax*bz;z=ax*by-ay*bx;let m=Math.hypot(x,y,z)||1;if(x*(cx(X[k+2])-X[k])-y*X[k+1]<0)m=-m;x/=m;y/=m;z/=m}
        pu[o]=(X[k]+8)/16*65535+.5;pu[o+1]=(X[k+1]+8)/16*65535+.5;pu[o+2]=(X[k+2]+(e===0?-.004:e===C-1?.004:0)+.5)/12*65535+.5;pu[o+3]=e/(C-1)*65535;pn[o*2+8]=x*127;pn[o*2+9]=y*127;pn[o*2+10]=z*127;pu[o+6]=(a/R)*65535+.5}}
    post({is:'room',b,hd,rock:pu,pv,pi,floor},[rock,pv.buffer,pi.buffer,floor.buffer])};
  return m=>{const s=live[m.i];
    if(m.do==='wake')wake(m.i,m.key).catch(e=>post({is:'lost',i:m.i,why:String(e&&e.message||e)}));
    else if(m.do==='room')room(m.b).catch(e=>post({is:'noroom',b:m.b,why:String(e&&e.message||e)}));
    else if(m.do==='sleep')live[m.i]=null;
    else if(m.do==='light'&&s){s.light(m.t,m.c);const out=m.out||new Uint8Array(262144);out.set(s.out);post({is:'lit',i:m.i,out,glow:s.glow.slice()},[out.buffer])}}}
if(typeof importScripts==='function'){importScripts('paintings.js?c8052466','slots.js?43776dd6');let h=null;onmessage=e=>{if(e.data.base){h=Easel((m,t)=>postMessage(m,t),Paintings,Slots,e.data.base,e.data.mark)}else h(e.data)}}
