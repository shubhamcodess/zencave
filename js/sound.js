/* Every sound here is made in code: fire, crickets, water, rain, wind, birds, frogs, drips, temple bells, leaves, slow bowls and your own steps, all inside one stone room. */
const Sound = ctx => {
  const now=()=>ctx.currentTime,R=Math.random,G=(v=0,to)=>{const g=ctx.createGain();g.gain.value=v;to&&g.connect(to);return g},
    F=(type,f,q,to)=>{const b=ctx.createBiquadFilter();b.type=type;b.frequency.value=f;b.Q.value=q;b.connect(to);return b},clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v;
  const master=G(0),lim=ctx.createDynamicsCompressor();lim.threshold.value=-14;lim.ratio.value=6;master.connect(lim);lim.connect(ctx.destination);
  const buf=(s,f,ch=1)=>{const n=Math.floor(s*ctx.sampleRate),b=ctx.createBuffer(ch,n,ctx.sampleRate);for(let c=0;c<ch;c++)f(b.getChannelData(c),n);return b};
  const white=buf(4,(d,n)=>{for(let i=0;i<n;i++)d[i]=R()*2-1}),brown=buf(7,(d,n)=>{let l=0;for(let i=0;i<n;i++){l=(l+.02*(R()*2-1))/1.02;d[i]=l*3.5}const m=2000;for(let i=0;i<m;i++){const k=i/m;d[n-m+i]=d[n-m+i]*(1-k)+d[i]*k}});
  // the room: a long dark echo off stone
  const room=ctx.createConvolver();room.buffer=buf(3.6,(d,n)=>{let l=0;for(let i=0;i<n;i++){const t=i/n;l+=((R()*2-1)-l)*(.55-.42*t);d[i]=l*Math.pow(1-t,2.6)*(i<900?i/900:1)}},2);
  const wet=G(.55,master);room.connect(wet);const send=G(.5,room);
  const loop=(b,to,rate=1)=>{const s=ctx.createBufferSource();s.buffer=b;s.loop=true;s.playbackRate.value=rate;s.connect(to);s.start(0,R()*2);return s};
  const pan=(x,to)=>{if(!ctx.createStereoPanner)return to;const p=ctx.createStereoPanner();p.pan.value=x;p.connect(to);return p};
  const layer=(echo,...src)=>{const g=G(0,master);if(echo)g.connect(G(echo,send));for(const f of src)f(g);return g};
  const air=G(.03,master);loop(brown,F('lowpass',170,.4,air),.7);
  const roar=layer(.22,g=>loop(brown,F('lowpass',420,.3,g))),hiss=layer(.1,g=>loop(white,F('bandpass',2600,.5,g))),fire=G(1,master);fire.connect(G(.22,send));
  const torch=layer(.12,g=>loop(brown,F('bandpass',300,.4,g),1.3));
  // night
  const night=layer(.12),cricket=buf(1,(d,n)=>{for(const[a,k]of[[0,1],[.055,1],[.11,.9]])for(let i=0;i<.034*ctx.sampleRate;i++){const t=i/ctx.sampleRate,e=Math.sin(Math.PI*t/.034)**2;d[Math.floor(a*ctx.sampleRate)+i]=e*k*(Math.sin(2*Math.PI*4350*t)+.25*Math.sin(2*Math.PI*8700*t))}});
  for(const[r,x,g]of[[.93,-.7,.075],[1.04,.6,.062],[.985,.1,.034]]){const l=G(g,pan(x,night)),s=ctx.createBufferSource(),o=ctx.createOscillator(),d=G(g*.6,l.gain);s.buffer=cricket;s.loop=true;s.loopEnd=.62+R()*.3;s.playbackRate.value=r;s.connect(l);s.start(0,R()*.5);o.frequency.value=.07+R()*.08;o.connect(d);o.start()}
  // water, falling and lying
  const low=layer(.25,g=>loop(brown,F('lowpass',260,.4,g))),mid=layer(.25,g=>loop(white,F('bandpass',760,.35,g),.9)),high=layer(.2,g=>loop(white,F('highpass',2400,.3,g)));
  const lap=layer(.2,g=>{const s=G(.6,g),o=ctx.createOscillator(),d=G(.4,s.gain);o.frequency.value=.23;o.connect(d);o.start();loop(brown,F('bandpass',420,.7,s),1.2)});
  // rain on leaves and on a tiled roof
  const rain=layer(.10,g=>loop(white,F('highpass',3200,.2,G(.5,g))),g=>loop(white,F('bandpass',1500,.3,g),.8),g=>loop(brown,F('lowpass',340,.3,g),1.1));
  // wind: two slow gusts, one that sighs and one that whistles a little
  const wind=layer(.25,g=>{for(const[f,q,r,v]of[[240,.8,.061,.9],[520,2.4,.043,.35]]){const s=G(.55,g),b=F('bandpass',f,q,s),o=ctx.createOscillator(),d=G(.40,s.gain),e=G(f*.35,b.frequency);o.frequency.value=r;o.connect(d);o.connect(e);o.start();loop(brown,G(v*2,b),1)}});
  const birds=G(0,send),notes=G(.5,send);birds.connect(G(.5,master));notes.connect(G(.4,master));
  const env=(g,t,a,p,d)=>{g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(p,t+a);g.gain.exponentialRampToValueAtTime(.0001,t+a+d)};
  const pop=(t,lv)=>{const s=ctx.createBufferSource(),g=G(0,pan(R()*.8-.4,fire)),f=F('bandpass',900+R()**2*5200,1.2+R()*5,g);s.buffer=white;const big=R()<.08;env(g,t,.0008,(big?.75:.10+.35*R()**2)*lv,big?.06:.006+.024*R());s.connect(f);s.start(t,R()*3,.12)};
  const drip=(t,v=1,f=620+R()*900)=>{const o=ctx.createOscillator(),g=G(0,pan(R()*1.6-.8,send));o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*1.7,t+.05);env(g,t,.002,(.10+.08*R())*v,.09);o.connect(g);o.start(t);o.stop(t+.2)};
  const bowl=(t,f,v)=>{for(const[m,a,d]of[[1,1,7],[2.01,.35,4.5],[2.74,.28,3.4],[5.2,.08,1.6]]){const o=ctx.createOscillator(),g=G(0,notes);o.frequency.value=f*m*(1+(R()-.5)*.002);env(g,t,.05,v*a,d);o.connect(g);o.start(t);o.stop(t+d+.2)}};
  const bird=t=>{const f=2300+R()*1500,p=pan(R()*1.6-.8,birds);let q=t;const n=2+(R()*4|0);for(let i=0;i<n;i++){const o=ctx.createOscillator(),g=G(0,p),h=f*(.86+R()*.34);o.frequency.setValueAtTime(h,q);o.frequency.exponentialRampToValueAtTime(h*(R()<.5?1.28:.80),q+.08);env(g,q,.012,.10,.085);o.connect(g);o.start(q);o.stop(q+.2);q+=.10+R()*.09}};
  const frog=(t,v)=>{const f=170+R()*150,p=pan(R()*1.4-.7,send),n=2+(R()*3|0);for(let i=0;i<n;i++){const o=ctx.createOscillator(),g=G(0,F('bandpass',f*4,3,p)),q=t+i*.17;o.type='sawtooth';o.frequency.setValueAtTime(f,q);o.frequency.linearRampToValueAtTime(f*.8,q+.12);env(g,q,.02,.16*v,.10);o.connect(g);o.start(q);o.stop(q+.2)}};
  // a hand bell on the steps: bright, uneven, rung in a slow shake
  const bells=G(0,send);bells.connect(G(.22,master));const bell=t=>{const f=1180+R()*60;for(let i=0,q=t;i<7;i++,q+=.19+R()*.03)for(const[m,a,d]of[[1,.05,.9],[2.42,.03,.5],[3.9,.016,.28]]){const o=ctx.createOscillator(),g=G(0,bells);o.frequency.value=f*m;env(g,q,.002,a*(.6+R()*.5),d);o.connect(g);o.start(q);o.stop(q+d+.1)}};
  // many people, a long way off, saying nothing in particular
  const crowd=layer(.5,g=>{for(const[f,q,r]of[[330,1.6,.31],[560,2,.47],[820,2.4,.39]]){const s=G(.5,g),o=ctx.createOscillator(),d=G(.4,s.gain);o.frequency.value=r;o.connect(d);o.start();loop(brown,F('bandpass',f,q,s),.8+r)}});
  const burst=(f,q,v,d,type='bandpass',b=white,a=.01)=>{if(!on)return;const t=now()+.01,s=ctx.createBufferSource(),g=G(0,master);g.connect(G(.4,send));s.buffer=b;env(g,t,a,v,d);s.connect(F(type,f,q,g));s.start(t,R()*2,d+a+.2)};
  // a foot on grit: the heel, then the roll of the sole
  let foot=1,on=false,lv=1.31;const step=(v,near)=>{const t=now()+.005;foot=-foot;const p=pan(foot*.12,G(.8,master));p.connect(G(.55,send));for(const[a,f,q,g,d]of[[0,150+R()*40,1.2,.55,.07],[.012,900+R()*500,.7,.10,.05],[.075+R()*.03,2100+R()*900,.6,.055,.09]]){const s=ctx.createBufferSource(),e=G(0,p);s.buffer=a?white:brown;env(e,t+a,.006,g*v*(a?1:2.2),d);s.connect(F('bandpass',f*(near?1.2:1),q,e));s.start(t+a,R()*3,.3)}if(near&&R()<.35)drip(t+.05,.5)};
  const Z={fire:0,night:0,flies:0};let g={},v={},tor=0,tPop=0,tDrip=2,tBowl=3,tBird=4,tFrog=3,tBell=2,ring=0,bi=0,rate=0,croak=0,wetness=0,main='campfire',popLv=0;
  const to=(n,x,k=.25)=>n.gain.setTargetAtTime(x,now(),k);
  // a few slow notes for each painting
  const NOTES={campfire:[146.83,220,174.61,196,130.81,220,164.81],starry:[110,164.81,220,246.94,329.63,146.83],monsoon:[146.83,174.61,261.63,220,130.81],waterfall:[293.66,440,392,587.33,349.23,523.25],lilies:[277.18,369.99,415.30,554.37,311.13],kambara:[329.63,392,493.88,587.33,659.26],tea:[261.63,293.66,392,440,523.25],lamps:[174.61,220,261.63,349.23,196],ghat:[138.59,207.65,277.18,311.13,415.30,185],maple:[293.66,349.23,440,392,523.25,587.33]},LOUD={waterfall:.13,kambara:.12,lilies:.14,tea:.15,maple:.13,ghat:.16};
  const api={
    set(o){g=o.g;v=o.v;tor=o.torch;const out=o.out||0;const a=k=>g[k]||0,q=(k,c)=>v[k]?v[k][c]:0;main=Object.keys(g).reduce((b,k)=>g[k]>g[b]?k:b,main);
      const f=q('campfire','fire')*a('campfire');popLv=f;to(roar,.13*Math.min(1,f)**.8);to(hiss,.016*f);to(torch,.10*tor);
      to(night,out*.75+(1-out)*(a('campfire')*(.12+.88*Math.min(1,q('campfire','night')*1.25))+a('starry')*.30+a('lamps')*(.10+.35*q('lamps','dusk'))+a('tea')*Math.max(0,.4-q('tea','hour'))));
      const w=a('waterfall'),l=q('waterfall','flow'),p=Math.max(a('lamps'),a('ghat')*.8),c=a('ghat')>a('lamps')?.45:q('lamps','flow');to(low,w*.14*l+p*.05*c);to(mid,w*(.05+.16*l)+p*.045*c);to(high,w*(.010+.030*l*(1-.45*q('waterfall','mist'))));
      to(lap,a('lilies')*(.08+.24*q('lilies','breeze'))+p*(.06+.12*c));const rn=q('monsoon','rain')*a('monsoon');to(rain,.15*rn**.8);wetness=a('monsoon')*(.25+q('monsoon','rain'));
      to(wind,out*.16+a('starry')*(.03+.30*q('starry','wind'))+a('kambara')*(.07+.10*q('kambara','snow'))+a('tea')*.18*q('tea','breeze')+a('lilies')*.05*q('lilies','breeze')+a('maple')*(.05+.20*q('maple','breeze')));to(crowd,a('ghat')*.16);ring=a('ghat')*q('ghat','aarti');to(bells,Math.min(1,ring*1.2));
      rate=a('waterfall')*Math.max(0,q('waterfall','dawn')-.25)*1.3+a('tea')*clamp(q('tea','hour')*1.3-.15)+a('lilies')*.45*(1-q('lilies','hour'))+a('maple')*.55*(1-Math.abs(q('maple','hour')-.35));to(birds,Math.min(1,rate));croak=a('lilies')*q('lilies','hour')+rn*.35},
    // called a few times a second: lines up the next moments of sound
    tick(t=now(),span=.3){const e=t+span;while(tPop<e){if(tPop<t)tPop=t;const all=popLv+tor*.35;if(all>.02)pop(tPop,R()*all<popLv?.5+popLv*.5:.22*tor);tPop+=-Math.log(1-R()*.999)/(.8+13*popLv**1.3+3.5*tor)}
      while(tDrip<e){if(tDrip>=t)drip(tDrip);tDrip=Math.max(t,tDrip)+(wetness>.05?.25+R()*1.6/wetness:3+R()*8)}
      while(tBird<e){if(tBird>=t&&rate>.05)bird(tBird);tBird=Math.max(t,tBird)+1.2+R()*4}while(tBell<e){if(tBell>=t&&ring>.05)bell(tBell);tBell=Math.max(t,tBell)+2.2+R()*2.6}while(tFrog<e){if(tFrog>=t&&croak>.08)frog(tFrog,Math.min(1,croak));tFrog=Math.max(t,tFrog)+1.5+R()*5}
      while(tBowl<e){if(tBowl>=t){const n=NOTES[main]||NOTES.campfire;bowl(tBowl,n[bi++*3%n.length],LOUD[main]||.20)}tBowl=Math.max(t,tBowl)+6+R()*7}},
    step(x,near){if(on)step(x,near)},puff(){burst(480,.5,.5,.32,'lowpass',brown,.05)},flare(){burst(700,.6,.55,.6,'bandpass',brown,.12);if(on)for(let i=0;i<9;i++)pop(now()+.05+R()*.6,.7)},bowls(){if(on)[130.81,196,261.63,174.61].forEach((f,i)=>bowl(now()+.02+i*.34,f,.5))},hush(){burst(1500,.4,.10,1.1,'bandpass',white,.5);if(on)bowl(now()+.3,110,.3)},rumble(){if(!on)return;const t=now()+.02;for(const[f,v]of[[46,.5],[69,.28],[92,.12]]){const o=ctx.createOscillator(),g=G(0,master);g.connect(G(.5,send));o.type='sawtooth';o.frequency.setValueAtTime(f,t);o.frequency.linearRampToValueAtTime(f*1.35,t+.5);o.frequency.linearRampToValueAtTime(f*.8,t+1.9);env(g,t,.3,v*.5,1.8);o.connect(F('lowpass',240,1.2,g));o.start(t);o.stop(t+2.4)}},tap(){if(on)drip(now()+.005,.35,240+R()*60)},
    on(x){on=x;ctx.resume?.();master.gain.cancelScheduledValues(now());master.gain.setTargetAtTime(x?lv:0,now(),x?1.1:.12)},volume(v){lv=2.2*Math.pow(v,1.8);if(on)master.gain.setTargetAtTime(lv,now(),.08)},get playing(){return on}
  };
  return api};
if(typeof module!=='undefined')module.exports=Sound;
