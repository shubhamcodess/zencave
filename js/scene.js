/* The cave. Draws stone, things lying about, torches, water, paintings and air with WebGL.
   The cave is a row of rooms that never ends. Each room is drawn in its own measure (0 to 11 m), so nothing drifts however far you walk,
   and each is lit by its own painting and by the two torches at its ends. */
const Cave = (() => {
const COMMON = `
precision highp float;
uniform vec3 uEye;
uniform vec3 uPos,uRight,uFace;            // the painting: middle, sideways, the way it faces
uniform vec2 uSize;
uniform vec3 uGlow[NK];                    // light from NK patches of it
uniform vec3 uMean;
uniform vec3 uTP[2],uTC[2];                // the torches at both ends
uniform vec3 uAP[2],uAF[2],uAM[2],uAT[2],uAC[2]; // what lights the air: nearest to the visitor
uniform vec4 uEgg;uniform float uEggOn;    // something here can be pressed: it warms when you point at it
uniform float uAir;
vec3 show(vec3 x){return pow(1.-exp(-3.*max(x,0.)),vec3(1./1.8));}
vec3 undo(vec3 c){return -log(1.-pow(min(c,.985),vec3(1.8)))/3.;}
float seg(vec3 q,vec3 v,float L,float k){float b=dot(q,v),h=sqrt(max(dot(q,q)-b*b,0.)+k);return (atan((L-b)/h)-atan(-b/h))/h;}
vec3 air(vec3 p){
  vec3 v=p-uEye;float L=length(v);v/=L;vec3 s=vec3(0.);
  for(int i=0;i<2;i++){
    s+=uAM[i]*seg(uAP[i]+uAF[i]*.35-uEye,v,L,.22)*(.35+.65*max(0.,dot(normalize(uEye-uAP[i]),uAF[i])));
    s+=uAC[i]*seg(uAT[i]-uEye,v,L,.03);
  }
  return s*uAir;
}`;
const LIGHT = `
float ends(float z){return smoothstep(0.,2.4,min(z,LEN-z));}
vec3 lightAt(vec3 P,vec3 N,float vis,float vt,float ao){
  vec3 q=uPos-P,E=vec3(0.);float dq=dot(q,q),v=vis*vis*(3.-2.*vis),ar=uSize.x*uSize.y/float(NK);
  if(v>.002)for(int k=0;k<NK;k++){
#if NK==6
    float fx=mod(float(k),3.)-1.,fy=k<3?.25:-.25;
#else
    float fx=0.,fy=k<1?.25:-.25;
#endif
    vec3 l=q+uRight*fx*uSize.x/3.+vec3(0.,fy*uSize.y,0.);float d2=dot(l,l);l/=sqrt(d2);
    float em=smoothstep(-.42,1.,dot(-l,uFace));em*=em;
    E+=uGlow[k]*em*max(dot(N,l)*.88+.12,0.)*ar/(d2+.80);
  }
  vec3 c=E*v*(.35+.65*ao)*1.15+uMean*ao*ao*(.5+.5*dot(N,normalize(q)))*(.34/(3.+dq))*ends(P.z);
  float t=smoothstep(4.2,6.8,P.z);
  for(int i=0;i<2;i++){
    vec3 l=uTP[i]-P;float d2=dot(l,l),far=(1.-smoothstep(30.,72.,d2))*(i==0?1.-t:t);l/=sqrt(d2);
    c+=uTC[i]*far*(vt*max(dot(N,l)*.85+.15,0.)*(.35+.65*ao)/(d2+.42)+ao*ao*.022/(1.+d2));
  }
  return c;
}
vec3 warm(vec3 P,vec3 al){vec3 d=(P-uEgg.xyz)/uEgg.w;return uEggOn>.001?al*vec3(1.,.60,.26)*uEggOn*exp(-dot(d,d)*1.6)*(.8+.2*uEggOn):vec3(0.);}`;
const GRAIN = `
uniform sampler2D tGrain;`;
const ROCK_V = `
attribute vec4 aPos;attribute vec3 aNor;attribute float aT;uniform mat4 uVP;varying vec3 vP,vN;varying vec2 vU;varying float vA;
void main(){vP=aPos.xyz*vec3(16.,16.,12.)-vec3(8.,8.,.5);vN=aNor;vU=vec2(aPos.w,aT);vA=aT*6.2831853;gl_Position=uVP*vec4(vP,1.);}`;
const ROCK_F = `
#ifdef GL_EXT_shader_texture_lod
#extension GL_EXT_shader_texture_lod:enable
#endif
` + COMMON + LIGHT + GRAIN + `
varying vec3 vP,vN;varying vec2 vU;varying float vA;
uniform sampler2D tStone,tRelief,tReach,tPic,tMarks;uniform float uCut,uFine,uIn,uBack;uniform vec4 uFireIn,uDayIn;uniform vec4 uSpot,uMk,uCell;uniform float uMkS;
vec3 lod(sampler2D t,vec2 u,float l){
#ifdef GL_EXT_shader_texture_lod
  return texture2DLodEXT(t,u,l).rgb;
#else
  return texture2D(t,u,l*.6).rgb;
#endif
}
vec3 mirror(vec3 P,vec3 r,float rough){
  float dn=dot(r,uFace);if(dn>-.02)return vec3(0.);
  float d=dot(uPos-P,uFace)/dn;if(d<0.)return vec3(0.);
  vec3 h=P+r*d-uPos;vec2 q=vec2(dot(h,uRight),h.y)/uSize;
  float soft=.06+rough*d*.42;vec2 e=smoothstep(vec2(.5+soft),vec2(.5-soft),abs(q));
  return undo(lod(tPic,clamp(vec2(q.x+.5,.5-q.y),.02,.98),clamp(log2(1.+rough*d*620.),0.,8.)))*e.x*e.y;
}
void main(){
  if(vP.y<uCut||vP.z<uBack)discard;
  vec2 U=vec2(mix(uIn,1.-uIn,vU.x),vU.y);
  vec3 rl=texture2D(tRelief,U).rgb,al=texture2D(tStone,U).rgb,ra=texture2D(tReach,vU).rgb;al*=al;al=mix(al,sqrt(al)*al,.2);
  // the fine grain is laid on from three sides, so it never stretches
  vec3 W=normalize(vN),aw=abs(W),wt=aw*aw;wt*=wt;wt/=wt.x+wt.y+wt.z;wt=max(wt-.06,0.);wt/=wt.x+wt.y+wt.z;float fl=smoothstep(.55,.9,W.y);vec3 g1=vec3(0.),g2=vec3(0.),bn=vec3(0.);vec3 G=vP/1.55;
  if(wt.x>0.){vec3 a=texture2D(tGrain,G.zy).rgb,b=texture2D(tGrain,G.zy*.37+.31).rgb;g1+=a*wt.x;g2+=b*wt.x;vec2 t=(a.xy-.5)*1.05+(b.xy-.5)*.9;bn+=vec3(0.,t.y,t.x)*wt.x;}
  if(wt.y>0.){vec3 a=texture2D(tGrain,G.xz).rgb,b=texture2D(tGrain,G.xz*.41+.17).rgb;g1+=a*wt.y;g2+=b*wt.y;vec2 t=(a.xy-.5)*1.05+(b.xy-.5)*.9;bn+=vec3(t.x,0.,t.y)*wt.y;}
  if(wt.z>0.){vec3 a=texture2D(tGrain,G.xy).rgb,b=texture2D(tGrain,G.xy*.39+.53).rgb;g1+=a*wt.z;g2+=b*wt.z;vec2 t=(a.xy-.5)*1.05+(b.xy-.5)*.9;bn+=vec3(t.x,t.y,0.)*wt.z;}
  float dist=length(vP-uEye);
  vec3 b=vec3(-sin(vA),cos(vA),0.),B=normalize(b-W*dot(W,b)),T=cross(B,W);
  vec2 s=(rl.xy-.5)*3.2;
  // scratches with a secret
  float mk=0.;
  if(uMk.w>0.&&(vP.x-uMk.x)*uMkS>-1.1){vec2 q=vec2((vP.z-uMk.z)*uMkS/uMk.w,(uMk.y-vP.y)/uMk.w*uCell.z/uCell.w)+.5;
    if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec2 m=uCell.xy+q*uCell.zw,e=vec2(1.6/1024.,0.);mk=texture2D(tMarks,m).r;
      float mx=texture2D(tMarks,m+e.xy).r-texture2D(tMarks,m-e.xy).r,my=texture2D(tMarks,m+e.yx).r-texture2D(tMarks,m-e.yx).r;s+=vec2(0.,0.)+vec2(dot(T,vec3(0.,-my,mx*uMkS)),dot(B,vec3(0.,-my,mx*uMkS)))*1.5;}}
  vec3 N=normalize(W-s.x*T-s.y*B-bn*uFine*(1.-.5*fl));
  float ao=rl.z;al*=.52+.98*mix(g1.z,g2.z,.42);al=mix(al,min(al*2.2+.15,.70),mk*.9);
  vec3 c=al*lightAt(vP,N,ra.x,ra.y,ao)+warm(vP,al*(.7+2.2*mk));
  // the passage in from outside: what comes back off the lit stones round the bend, and the evening that falls in
  if(uFireIn.w>0.){float k=.30+.70*ao;vec3 f=normalize(vec3(.6,.5,11.4)-vP),d=normalize(vec3(.65,1.2,3.6)-vP);
    c+=al*k*(uFireIn.rgb*ra.x*ra.x*(.12+1.15*max(dot(N,f),0.))+uDayIn.rgb*ra.z*ra.z*(.14+1.05*max(dot(N,d),0.)));ra.x=ra.z=0.;}
  else if(uFireIn.r>0.)c+=al*(.30+.70*ao)*uFireIn.rgb*0.513*(1.-smoothstep(.0,3.2,vP.z))*(.35+.9*max(dot(N,normalize(vec3(-1.2,.5,1.6)-vP)),0.));
  float wet=clamp(ra.z*1.25+(g2.z-.5)*.5,0.,1.)*(1.-mk);
  if(ra.x>.02){vec3 V=(uEye-vP)/dist,r=reflect(-V,N);float v=ra.x*ra.x*(3.-2.*ra.x);
    c+=mirror(vP,r,mix(.55,.10,wet))*(.035+.75*pow(1.-max(dot(N,V),0.),5.))*v*ao*(.4+2.2*wet);}
  if(uSpot.w>0.){float d=length((vP-uSpot.xyz)*vec3(1.,.4,1.));c+=vec3(1.,.72,.40)*uSpot.w*(exp(-pow((d-.24)/.035,2.))*.075+exp(-d*d*14.)*.022)*(.5+g1.z);}
  gl_FragColor=vec4(show(c*exp(-dist*.045)+air(vP)),1.);
}`;
const PROP_V = `
attribute vec3 aPos,aNor;attribute vec4 aCol;attribute vec2 aVis;uniform mat4 uVP;uniform vec3 uLo,uSc;varying vec3 vP,vN,vC;varying vec3 vV;
void main(){vP=uLo+aPos*uSc;vN=aNor;vC=aCol.rgb*aCol.rgb;vV=vec3(aVis,aCol.a);gl_Position=uVP*vec4(vP,1.);}`;
const PROP_F = COMMON + LIGHT + GRAIN + `
varying vec3 vP,vN,vC,vV;uniform float uCut;
void main(){
  if(vP.y<uCut)discard;
  vec3 N=normalize(vN),w=pow(abs(N),vec3(4.));w/=w.x+w.y+w.z;vec3 q=vP*1.1;
  vec3 gx=texture2D(tGrain,q.zy).rgb,gy=texture2D(tGrain,q.xz).rgb,gz=texture2D(tGrain,q.xy).rgb;
  vec3 b=(vec3(0.,gx.y-.5,gx.x-.5)*w.x+vec3(gy.x-.5,0.,gy.y-.5)*w.y+vec3(gz.x-.5,gz.y-.5,0.)*w.z);
  N=normalize(N-b*1.1);float g=gx.z*w.x+gy.z*w.y+gz.z*w.z;
  vec3 al=vC*(.62+.76*g),c=al*lightAt(vP,N,vV.x,vV.y,vV.z)+warm(vP,al*2.);
  gl_FragColor=vec4(show(c*exp(-length(vP-uEye)*.045)+air(vP)),1.);
}`;
const WATER_V = `attribute vec3 aPos;uniform mat4 uVP;varying vec3 vP;varying vec4 vC;void main(){vP=aPos;vC=uVP*vec4(aPos,1.);gl_Position=vC;}`;
const WATER_F = COMMON + `
varying vec3 vP;varying vec4 vC;uniform sampler2D tMir;uniform float uT;
void main(){
  vec2 p=vP.xz;vec2 n=vec2(0.);
  n+=vec2(1.,.4)*cos(dot(p,vec2(2.1,.9))+uT*.55)*.5+vec2(-.5,1.)*cos(dot(p,vec2(-1.3,3.4))+uT*.72)*.4;
  n+=vec2(.7,-.8)*cos(dot(p,vec2(5.2,-4.1))-uT*1.1)*.22+vec2(.2,1.)*cos(dot(p,vec2(1.1,8.7))+uT*1.4)*.16;
  vec3 v=uEye-vP;float d=length(v);v/=d;
  vec2 u=vC.xy/vC.w*.5+.5;u+=n*vec2(.0042,.011)/(1.+d*.05);
  vec3 r=undo(texture2D(tMir,clamp(u,.002,.998)).rgb*.6+texture2D(tMir,clamp(u+n*.006+vec2(0.,.004),.002,.998)).rgb*.4);
  float f=.20+.80*pow(1.-max(v.y,0.),3.4);
  gl_FragColor=vec4(show(r*f*1.15),(1.-f)*.62);
}`;
const PANEL_V = `attribute vec3 aPos;attribute vec2 aUV;uniform mat4 uVP;varying vec3 vP;varying vec2 vU;void main(){vP=aPos;vU=aUV;gl_Position=uVP*vec4(aPos,1.);}`;
const PANEL_F = COMMON + GRAIN + `
varying vec3 vP;varying vec2 vU;uniform sampler2D tPic;uniform float uKind,uLit,uCut;uniform vec3 uEdge;
void main(){
  if(vP.y<uCut)discard;
  if(uKind>.5){float g=texture2D(tGrain,vU*vec2(.12,1.6)).b*.7+texture2D(tGrain,vU*vec2(.5,4.)+.3).b*.6;gl_FragColor=vec4(show(uEdge*g*g*1.7+air(vP)),1.);return;}
  vec3 c=texture2D(tPic,vU).rgb;
  gl_FragColor=vec4(c*uLit+show(air(vP))*.25*(1.-c),1.);
}`;
const DUST_V = `attribute vec4 aD;uniform mat4 uVP;uniform float uT,uPx,uDust;uniform vec3 uEye2,uAP[2],uAM[2],uAF[2];varying vec3 vC;
void main(){vec3 p=aD.xyz+vec3(sin(uT*.11+aD.w*40.),sin(uT*.07+aD.w*71.)*.7,cos(uT*.09+aD.w*23.))*.35;
  vec3 c=vec3(0.);for(int i=0;i<2;i++){vec3 q=p-uAP[i];float d=dot(q,q);c+=uAM[i]*smoothstep(-.1,.8,dot(normalize(q),uAF[i]))/(.6+d);}
  float e=length(p-uEye2);vC=c*(.4+.6*fract(aD.w*9.))*smoothstep(1.4,4.2,e)*1.5*uDust;gl_Position=uVP*vec4(p,1.);gl_PointSize=clamp(uPx*(.010+.012*fract(aD.w*5.))/e,1.,9.);}`;
const DUST_F = `precision highp float;varying vec3 vC;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vC*smoothstep(1.,.0,d),1.);}`;
// a torch flame: three tongues of paint, one inside the other, pushed about by slow noise
const FLAME_V = `attribute vec2 aPos;uniform mat4 uVP;uniform vec3 uAt,uSide;uniform float uS;varying vec2 vU;void main(){vU=vec2(aPos.x*1.1,aPos.y*1.0+.62);gl_Position=uVP*vec4(uAt+uSide*vU.x*uS+vec3(0.,vU.y*uS,0.),1.);}`;
const FLAME_F = `precision highp float;varying vec2 vU;uniform float uT,uOn;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){return n(p)*.54+n(p*2.03+7.1)*.28+n(p*4.1+3.7)*.13+n(p*8.3)*.05;}
void main(){
  float t=uT;vec2 u=vU*vec2(.80,1.)+vec2(0.,.05);float y=u.y/1.16;
  // the whole flame leans and stretches; hot gas climbs faster the higher it is
  float lean=(fb(vec2(t*.55,3.))-.5)*.62,tall=.80+.42*n(vec2(t*1.7,9.));u.x-=lean*y*abs(y)*1.0;y=y>0.?y/tall:y;
  float ry=u.y*1.55-t*2.15;vec2 q=vec2(u.x*3.1,ry);
  vec2 w=vec2(fb(q+vec2(1.7,0.)),fb(q*1.1+vec2(9.2,4.)))-.5;u.x+=w.x*.52*smoothstep(-.05,.9,y);
  float a=fb(vec2(u.x*4.6,u.y*1.75-t*2.75)+w*1.5),b=fb(vec2(u.x*9.5+4.,u.y*3.1-t*3.9)+w*2.2);
  float wide=.30*pow(max(y+.09,0.),.46)*pow(max(1.-y*.90,0.),.78)*2.05,s=abs(u.x)/max(wide,.001);
  // heat falls off towards the edge and the top, and the smoke eats into it from outside
  float f=(1.-s*s)*1.05+.18-y*.62+(a-.5)*(1.05+1.9*y)+(b-.5)*(.25+.75*y);f*=smoothstep(-.085,.06,y)*smoothstep(1.22,.75,y);
  f=clamp(f,0.,1.35);float edge=smoothstep(.10,.42,f);
  // thin sheets glow brightest where they are seen edge on
  float sheet=.72+.55*pow(1.-abs(2.*b-1.),3.);
  vec3 c=vec3(1.15,.20,.018)*edge*.55+vec3(1.5,.62,.10)*smoothstep(.30,.80,f)*.95+vec3(1.3,1.02,.48)*smoothstep(.66,1.18,f)*1.05;c*=sheet;
  c*=mix(.34,1.,smoothstep(-.03,.24,y));c+=vec3(.05,.08,.26)*edge*smoothstep(.09,-.03,y)*.35; // clear and bluish at the root
  // sparks
  for(int i=0;i<5;i++){float k=float(i),l=fract(t*(.42+.09*k)+k*.37),id=floor(t*(.42+.09*k)+k*.37);vec2 p=vec2((h(vec2(id,k))-.5)*.34+sin(l*7.+k*2.)*.07+lean*l*.9,.25+l*1.25);float d=length((vU-p)*vec2(1.,.72));c+=vec3(1.4,.50,.10)*exp(-d*d*9000.)*(1.-l)*step(.35,h(vec2(k,id+4.)))*2.;}
  float d=length(vU*vec2(1.,.78)-vec2(0.,.30));c+=vec3(1.,.40,.11)*(.075*exp(-d*d*6.))*max(0.,1.-d*.98)*(.8+.4*tall);
  gl_FragColor=vec4(1.-exp(-2.6*c*uOn),1.);
}`;
// the mouth of the cave, from outside: a picture laid over its own shape, so that it opens up as you walk into it. Two lights: the sky's, and the fire's from inside
const GATE_V = `attribute vec3 aPos;attribute vec3 aUV;uniform mat4 uVP;varying vec3 vP,vU;void main(){vP=aPos;vU=aUV;gl_Position=uVP*vec4(aPos,1.);}`;
const GATE_F = `precision highp float;varying vec3 vP,vU;uniform sampler2D tSky,tWarm,tHole,tNext,tGrain;uniform vec4 uK;uniform float uT,uNear; // uK: sky, fire, all, breeze
uniform vec3 uNE,uNF,uNR,uNU;uniform vec4 uNA; // the next picture along the way: where it was seen from, how wide, and how much of it shows
vec3 show(vec3 x){return pow(1.-exp(-3.*max(x,0.)),vec3(1./1.8));}
vec3 undo(vec3 c){return -log(1.-pow(min(c,.985),vec3(1.8)))/3.;}
float frame(vec2 u){vec2 e=min(u,1.-u);return smoothstep(.004,.075,min(e.x,e.y));}
void main(){
  float hole=texture2D(tHole,vU.xy).r;if(hole>.996)discard;
  vec2 u=vU.xy+vU.z*uK.w*vec2(sin(uT*1.3+vP.x*2.1+vP.y*1.3)+.5*sin(uT*2.9+vP.x*7.),cos(uT*1.1+vP.z*2.+vP.x*1.7))*vec2(.0011,.0008);
  vec3 c=undo(texture2D(tSky,u).rgb)*uK.x+undo(texture2D(tWarm,u).rgb)*uK.y;
  float a=uK.z*(1.-hole);if(uNear>.5)a*=frame(vU.xy);
  // where the next picture already shows, step aside for its opening
  if(uNA.w>0.){vec3 d=vP-uNE;float f=dot(d,uNF);if(f>.05){vec2 q=vec2(dot(d,uNR),dot(d,uNU))/f;q=vec2(q.x/uNA.x*.5+.5,(uNA.z-q.y)/(uNA.z-uNA.y));if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)a*=1.-uNA.w*frame(q)*texture2D(tNext,q).r;}}
  // close to the stone its own grain takes over from the picture's
  float gd=smoothstep(-1.0,-1.35,vP.y),g=mix(texture2D(tGrain,vP.xy*.93).b*.62+texture2D(tGrain,vP.xy*.37+.3).b*.38,texture2D(tGrain,vP.xz*.93).b*.62+texture2D(tGrain,vP.xz*.37+.3).b*.38,gd);
  c*=1.+(g-.5)*.62*(1.-vU.z);
  float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);
  gl_FragColor=vec4(show(c)+(n-.5)/160.,a);
}`;
// breath of the ground: thin sheets of mist, standing one behind the other
const MIST_V = `attribute vec2 aPos;uniform mat4 uVP;uniform vec4 uAt;varying vec2 vU;varying vec3 vP;void main(){vU=aPos;vP=vec3(uAt.x+aPos.x*uAt.w,uAt.y+aPos.y*.95,uAt.z);gl_Position=uVP*vec4(vP,1.);}`;
const MIST_F = `precision highp float;varying vec2 vU;varying vec3 vP;uniform sampler2D tGrain;uniform float uT,uOn;uniform vec3 uSky,uFire;
void main(){vec2 q=vP.xy*vec2(.085,.17)+vec2(vP.z*.37+uT*.011,vP.z*.21);float n=texture2D(tGrain,q).b*.62+texture2D(tGrain,q*2.1+vec2(uT*.013,-uT*.004)).b*.38;
  float a=smoothstep(.40,.72,n)*smoothstep(1.,.35,abs(vU.x))*smoothstep(1.,-.35,vU.y)*smoothstep(-1.,-.55,vU.y)*uOn;float f=exp(-pow((vP.x-.7)/1.5,2.));gl_FragColor=vec4((uSky+uFire*f)*a,a*.85);}`;
// sparks that wander out of the dark
const MOTE_V = `attribute vec4 aD;uniform mat4 uVP;uniform float uT,uPx;varying float vA;void main(){float t=fract(uT*.021*(.6+aD.w)+aD.w*7.),k=aD.w*40.;vec3 p=vec3(aD.x+sin(uT*.5+k)*.35+sin(uT*.23+k*2.)*.5,aD.y+t*1.5+sin(uT*.7+k)*.15,aD.z-t*2.2);vA=sin(3.1416*t)*(.35+.65*pow(.5+.5*sin(uT*(1.1+aD.w)+k*3.),2.));vec4 q=uVP*vec4(p,1.);gl_Position=q;gl_PointSize=clamp(uPx*.034/q.w,1.5,26.);}`;
const MOTE_F = `precision mediump float;varying float vA;uniform float uOn;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.58,.20)*(exp(-d*d*22.)*1.3+exp(-d*d*4.)*.16*(1.-d*d))*max(0.,1.-d)*vA*uOn,1.);}`;
const PIC_V = `attribute vec2 aPos;varying vec2 vU;void main(){vU=aPos*.5+.5;gl_Position=vec4(aPos,0.,1.);}`;
// the slot trick on the graphics chip: each pixel of the map holds a slot number, and a 256 x 256 table holds that slot's color right now
const PIC_F = `precision highp float;varying vec2 vU;uniform sampler2D tMap,tTab;uniform vec2 uSz;
vec3 at(vec2 p){vec4 m=texture2D(tMap,(p+.5)/uSz);return texture2D(tTab,(vec2(m.r,m.a)*255.+.5)/256.).rgb;}
void main(){vec2 p=vU*uSz-.5,i=floor(p),f=p-i;gl_FragColor=vec4(mix(mix(at(i),at(i+vec2(1.,0.)),f.x),mix(at(i+vec2(0.,1.)),at(i+vec2(1.,1.)),f.x),f.y),1.);}`;

const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nrm=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l)};
const M = {
  mul(a,b){const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s}return o},
  // ox, oy slide the picture sideways without turning the camera
  persp(tan,asp,n,f,ox=0,oy=0){const o=new Float32Array(16);o[0]=1/(tan*asp);o[5]=1/tan;o[8]=-ox;o[9]=-oy;o[10]=(f+n)/(n-f);o[11]=-1;o[14]=2*f*n/(n-f);return o},
  look(e,t,up){let z=nrm(sub(e,t)),x=nrm(crs(up,z)),y=crs(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1])}
};
const WATER=-1.66,LEN=11;

function make(gl,places,o={}){
  const small=!!o.simple,NK=small?2:6,NB=places.length,head=`#define NK ${NK}\n#define LEN 11.\n`;
  gl.getExtension('EXT_shader_texture_lod');gl.getExtension('OES_element_index_uint');const aniso=gl.getExtension('EXT_texture_filter_anisotropic');
  const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s.includes('#ifdef GL_EXT')?s.replace('#endif\n','#endif\n'+head):head+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}
    gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
    const u={},a={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name;u[n.replace('[0]','')]=gl.getUniformLocation(p,n)}
    for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_ATTRIBUTES);i++){const n=gl.getActiveAttrib(p,i).name;a[n]=gl.getAttribLocation(p,n)}return{p,u,a}};
  const P={rock:prog(ROCK_V,ROCK_F),prop:prog(PROP_V,PROP_F),water:prog(WATER_V,WATER_F),panel:prog(PANEL_V,PANEL_F),dust:prog(DUST_V,DUST_F),flame:prog(FLAME_V,FLAME_F),pic:prog(PIC_V,PIC_F),gate:prog(GATE_V,GATE_F),mist:prog(MIST_V,MIST_F),mote:prog(MOTE_V,MOTE_F)};let G=null;
  const PASSAGE={pos:[.2,-60,10.6],yaw:0,w:1,h:1}; // the way in has no painting
  const S={gl,places,MOUTH:NB,pics:[...places,0].map(()=>({})),rooms:[...places,0].map(()=>null),fireIn:0,dayIn:0,glow:new Float32Array(NB*18+18),mean:new Float32Array(NB*3+3),gate:null,air:.0055,fine:.38,dust:1,spot:[0,0,0,0],spotN:0,egg:null,eggOn:0,flick:()=>1,held:{buffers:0,textures:0}};
  const buf=(d,t=gl.ARRAY_BUFFER,use=gl.STATIC_DRAW)=>{const b=gl.createBuffer();S.held.buffers++;gl.bindBuffer(t,b);gl.bufferData(t,d,use);return b},freeB=b=>{if(b){gl.deleteBuffer(b);S.held.buffers--}},freeT=t=>{if(t){gl.deleteTexture(t);S.held.textures--}};
  const tex=(src,o={})=>{const t=gl.createTexture();S.held.textures++;gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);const F=o.fmt||gl.RGB;
    if(src.data)gl.texImage2D(gl.TEXTURE_2D,0,F,src.width,src.height,0,F,gl.UNSIGNED_BYTE,src.data);else gl.texImage2D(gl.TEXTURE_2D,0,F,F,gl.UNSIGNED_BYTE,src);
    const w=o.wrap||[gl.CLAMP_TO_EDGE,gl.REPEAT];gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w[0]);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w[1]);
    if(o.near||o.flat){const f=o.near?gl.NEAREST:gl.LINEAR;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,f);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,f)}
    else{gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(aniso)gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,small?2:o.an||4)}
    src.close?.();return t};
  const target=(w,h,mip,depth)=>{const t=gl.createTexture();S.held.textures++;gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
    if(mip&&aniso)gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,small?2:8);
    const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);let d=null;
    if(depth){d=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,d);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,w,h);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d)}
    if(mip){gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.generateMipmap(gl.TEXTURE_2D)}gl.bindFramebuffer(gl.FRAMEBUFFER,null);return{t,f,d,w,h}};
  const freeR=r=>{if(r){freeT(r.t);gl.deleteFramebuffer(r.f);if(r.d)gl.deleteRenderbuffer(r.d)}};
  const one=(...c)=>tex({data:new Uint8Array(c),width:1,height:1},{flat:1}),grey=one(128,128,210),dull=one(110,96,84),black=one(0,0,0),CL=[gl.CLAMP_TO_EDGE,gl.CLAMP_TO_EDGE];
  const quad=buf(new Float32Array([-1,-1,1,-1,-1,1,1,1])),pbuf=buf(new Float32Array(9000),gl.ARRAY_BUFFER,gl.DYNAMIC_DRAW),nets={};let grain=null,marks=null,mir=null,cells={};
  S.setGrain=src=>{grain=tex(src,{an:8,wrap:[gl.REPEAT,gl.REPEAT]})};
  S.setMarks=(src,c)=>{marks=tex(src,{wrap:CL});cells=c};
  // a room arrives from the easel as finished lists of points, and leaves again when it is far behind
  const coming=[];S.addRoom=(b,r)=>{if(S.rooms[b]||coming[b])return;const h=r.hd;if(!nets.fine){const C=h.mu+1;for(const[n,g]of[['fine',1],['light',2]]){const ix=new Uint32Array(h.mt*h.mu*6/g/g);let k=0;for(let a=0;a<h.mt;a+=g)for(let c=0;c<h.mu;c+=g){const p=a*C+c,q=p+C*g;ix[k++]=p;ix[k++]=q;ix[k++]=p+g;ix[k++]=p+g;ix[k++]=q;ix[k++]=q+g}nets[n]={b:buf(ix,gl.ELEMENT_ARRAY_BUFFER),n:k}}}
    let s=7+b*13;const rn=()=>(s=s*16807%2147483647)/2147483647,p=places[b]||PASSAGE,n=b<NB?170:1,d=new Float32Array(n*4);for(let i=0;i<n;i++)d.set([p.pos[0]*(.2+rn()*.5)+(rn()-.5)*6,(rn()-.35)*3.2,.6+rn()*9.8,rn()],i*4);
    const w=h.pool;coming[b]={hd:h,floor:r.floor,rock:buf(r.rock),pv:buf(r.pv),pi:buf(r.pi,gl.ELEMENT_ARRAY_BUFFER),pn:h.prop.f,lo:h.prop.lo,sc:h.prop.sc.map(q=>q*65535),dust:buf(d),dn:n,tx:{},
      water:w&&buf(new Float32Array([w.x-w.rx*1.3,WATER,w.z-w.rz*1.3,w.x+w.rx*1.3,WATER,w.z-w.rz*1.3,w.x-w.rx*1.3,WATER,w.z+w.rz*1.3,w.x+w.rx*1.3,WATER,w.z+w.rz*1.3]))}};
  S.openRoom=b=>{if(coming[b]){S.rooms[b]=coming[b];coming[b]=null}};
  S.setRoomTex=(b,n,src)=>{const r=S.rooms[b]||coming[b];if(!r){src.close?.();return}freeT(r.tx[n]);r.tx[n]=tex(src,n==='reach'?{flat:1}:{an:n==='relief'?8:4})};
  S.dropRoom=b=>{const r=S.rooms[b]||coming[b];if(!r)return;coming[b]=null;for(const k of['rock','pv','pi','dust','water'])freeB(r[k]);for(const k in r.tx)freeT(r.tx[k]);S.rooms[b]=null;const q=S.pics[b];if(q.still){freeT(q.still);q.still=null}};
  // a still of the painting, shown until its slots arrive and while it is far away
  S.setStill=(i,src)=>{const p=S.pics[i];freeT(p.still);p.still=tex(src,{wrap:CL,an:8})};
  S.setMap=(i,W,H,la)=>{const p=S.pics[i];S.sleep(i);p.map=tex({data:la,width:W,height:H},{fmt:gl.LUMINANCE_ALPHA,near:1,wrap:CL});p.sz=[W,H];p.tab=tex({data:new Uint8Array(262144),width:256,height:256},{fmt:gl.RGBA,near:1,wrap:CL})};
  // give a far painting's memory back
  S.sleep=i=>{const p=S.pics[i];freeR(p.rt);freeT(p.map);freeT(p.tab);p.rt=p.map=p.tab=null};
  const RW=small?1024:2048,RH=small?512:1024;
  S.setColors=(i,u8)=>{const p=S.pics[i];if(!p.map)return;p.rt=p.rt||target(RW,RH,1);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,p.tab);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,256,256,gl.RGBA,gl.UNSIGNED_BYTE,u8);
    gl.bindFramebuffer(gl.FRAMEBUFFER,p.rt.f);gl.viewport(0,0,RW,RH);gl.disable(gl.DEPTH_TEST);gl.disable(gl.BLEND);gl.useProgram(P.pic.p);
    gl.uniform1i(P.pic.u.tTab,0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,p.map);gl.uniform1i(P.pic.u.tMap,1);gl.uniform2fv(P.pic.u.uSz,p.sz);
    use(P.pic,()=>{gl.bindBuffer(gl.ARRAY_BUFFER,quad);attr(P.pic.a.aPos,2,0,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)});
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,p.rt.t);gl.generateMipmap(gl.TEXTURE_2D);gl.bindFramebuffer(gl.FRAMEBUFFER,null)};
  const picTex=i=>{const p=S.pics[i];return p.rt?p.rt.t:p.still||black};
  // how a painting hangs in its room
  const hang=S.hang=(i,turn=0)=>{const p=places[i]||PASSAGE,y=p.yaw+turn;return{pos:p.pos,f:[Math.sin(y),0,-Math.cos(y)],r:[-Math.cos(y),0,-Math.sin(y)],w:p.w,h:p.h}};
  const bind=(n,t,u)=>{if(u==null)return;gl.activeTexture(gl.TEXTURE0+n);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(u,n)};
  let onA=[];const attr=(l,n,st,o,t,norm)=>{if(l==null||l<0)return;gl.enableVertexAttribArray(l);onA.push(l);gl.vertexAttribPointer(l,n,t||gl.FLOAT,!!norm,st,o)};
  const use=(p,f)=>{gl.useProgram(p.p);onA=[];f();onA.forEach(l=>gl.disableVertexAttribArray(l))};
  const v3=(u,l)=>u!=null&&gl.uniform3fv(u,new Float32Array(l.flat())),up=p=>[p[0],p[1]+.17,p[2]],off=(p,z)=>[p[0],p[1],p[2]+z];
  const heat=(n,j,k=1)=>{const v=S.flick(n,j)*k;return[1.45*v,.62*v,.185*v]};
  let AIR,PJ,CAM; // the frame being drawn: air lights (whole cave), lens, camera
  const view=(sl,R)=>{const z=sl.n*LEN,V=M.look(off(CAM.eye,-z),off(CAM.at,-z),CAM.up);sl.VP=M.mul(M.mul(PJ,V),R||I);sl.eye=off(CAM.eye,-z);if(R)sl.eye[1]=2*WATER-sl.eye[1]};
  const I=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
  const common=(p,sl)=>{const u=p.u,z=-sl.n*LEN;gl.uniformMatrix4fv(u.uVP,false,sl.VP);u.uEye!=null&&gl.uniform3fv(u.uEye,sl.eye);u.uAir!=null&&gl.uniform1f(u.uAir,S.air);v3(u.uAP,AIR.p.map(q=>off(q,z)));v3(u.uAF,AIR.f);v3(u.uAM,AIR.m);v3(u.uAT,AIR.t.map(q=>off(q,z)));v3(u.uAC,AIR.c)};
  const TP=[-9,0,0];const lights=(p,sl)=>{const u=p.u,q=sl.F,i=sl.b;v3(u.uPos,q.pos);v3(u.uRight,q.r);v3(u.uFace,q.f);gl.uniform2f(u.uSize,q.w,q.h);
    const g=new Float32Array(3*NK);for(let z=0;z<6;z++)for(let c=0;c<3;c++){if(NK===6)g[z*3+c]=S.glow[i*18+z*3+c];else g[(z<3?0:3)+c]+=S.glow[i*18+z*3+c]/3}
    gl.uniform3fv(u.uGlow,g);gl.uniform3fv(u.uMean,S.mean.subarray(i*3,i*3+3));const t=S.rooms[i].hd.flames[0].p;v3(u.uTP,[up(t),up(off(t,LEN))]);v3(u.uTC,[sl.back?[0,0,0]:heat(sl.n,0),heat(sl.n+1,0)]);if(u.uFireIn!=null){const f=sl.back?S.flick(sl.n+1,0)*S.fireIn:S.fireIn&&sl.first?S.flick(sl.n,0)*S.fireIn:0,d=S.dayIn;gl.uniform4f(u.uFireIn,1.45*f,.62*f,.185*f,sl.back?1:0);gl.uniform4f(u.uDayIn,.62*d,.78*d,1.10*d,0)}
    const e=S.egg&&S.egg.n===sl.n?S.egg:null;gl.uniform4fv(u.uEgg,e?[e.p[0],e.p[1],e.p[2],e.r]:[0,-90,0,1]);gl.uniform1f(u.uEggOn,e?S.eggOn:0)};
  const seen=(sl,fw)=>{const e=sl.eye;for(const z of[0,LEN])for(const x of[-5.5,5.5])for(const y of[-2.2,4.4])if((x-e[0])*fw[0]+(y-e[1])*fw[1]+(z-e[2])*fw[2]>0)return true;return false};
  function world(list,fw,cut,t){const mirror=cut>-9;gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
    let p=P.rock,u=p.u;use(p,()=>{gl.uniform1f(u.uCut,cut);gl.uniform1f(u.uFine,S.fine);bind(3,grain||grey,u.tGrain);bind(5,marks||black,u.tMarks);const net=mirror||small?nets.light:nets.fine;gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,net.b);
      for(const sl of list){const r=S.rooms[sl.b],h=r.hd,e=h.eggs[0],c=e&&cells[e.k];common(p,sl);lights(p,sl);gl.uniform1f(u.uBack,sl.back??-99);gl.uniform1f(u.uIn,h.margin);gl.uniform4fv(u.uSpot,S.spot[3]>0?[S.spot[0],S.spot[1],S.spot[2]-sl.n*LEN,S.spot[3]]:[0,0,0,0]);
        gl.uniform4fv(u.uMk,c&&marks?[...e.p,e.w]:[0,0,0,0]);if(c){gl.uniform4fv(u.uCell,c);gl.uniform1f(u.uMkS,e.side)}
        bind(0,r.tx.stone||dull,u.tStone);bind(1,r.tx.relief||grey,u.tRelief);bind(2,r.tx.reach||black,u.tReach);bind(4,picTex(sl.b),u.tPic);
        gl.bindBuffer(gl.ARRAY_BUFFER,r.rock);attr(p.a.aPos,4,16,0,gl.UNSIGNED_SHORT,1);attr(p.a.aNor,3,16,8,gl.BYTE,1);attr(p.a.aT,1,16,12,gl.UNSIGNED_SHORT,1);gl.drawElements(gl.TRIANGLES,net.n,gl.UNSIGNED_INT,0)}});
    p=P.prop;use(p,()=>{gl.uniform1f(p.u.uCut,cut);bind(3,grain||grey,p.u.tGrain);
      for(const sl of list){if(sl.back)continue;const r=S.rooms[sl.b];common(p,sl);lights(p,sl);gl.uniform3fv(p.u.uLo,r.lo);gl.uniform3fv(p.u.uSc,r.sc);gl.bindBuffer(gl.ARRAY_BUFFER,r.pv);
        attr(p.a.aPos,3,20,0,gl.UNSIGNED_SHORT,1);attr(p.a.aNor,3,20,8,gl.BYTE,1);attr(p.a.aCol,4,20,12,gl.UNSIGNED_BYTE,1);attr(p.a.aVis,2,20,16,gl.UNSIGNED_BYTE,1);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,r.pi);gl.drawElements(gl.TRIANGLES,r.pn,gl.UNSIGNED_SHORT,0)}});
    // paintings: front, a rough wooden frame, cords
    p=P.panel;u=p.u;use(p,()=>{gl.uniform1f(u.uCut,cut);bind(3,grain||grey,u.tGrain);
      for(const sl of list){if(sl.back)continue;const i=sl.b,q=sl.F,at=(x,y,z)=>[q.pos[0]+q.r[0]*x+q.f[0]*z,q.pos[1]+y,q.pos[2]+q.r[2]*x+q.f[2]*z],w=q.w/2,h=q.h/2,D=-.07,v=[];common(p,sl);
        const face=(a,b,c,d,uv=[[0,0],[1,0],[0,1],[1,1]])=>{for(const[k,m]of[[a,0],[b,1],[c,2],[c,2],[b,1],[d,3]])v.push(...k,...uv[m])};
        face(at(-w,h,0),at(w,h,0),at(-w,-h,0),at(w,-h,0));
        const e=.062,W2=w+e,H2=h+e,Fz=.030,wob=(x,k)=>Math.sin(x*5.1+k*2.7+i)*.007+Math.sin(x*13.3+k)*.003; // hand cut: never quite straight
        const bar=(along,s,k)=>{const n=9;for(let j=0;j<n;j++){const a0=-1.03+2.06*j/n,a1=-1.03+2.06*(j+1)/n,L=along?W2:H2,O=along?h:w,y=(a,o)=>s*(O+(o?e+wob(a*L,k):-.004+wob(a*L,k+5)*.5)),pt=(a,o,z)=>along?at(a*L,y(a,o),z):at(y(a,o),a*L,z),uv=[[a0*L+k,0],[a1*L+k,0],[a0*L+k,.12],[a1*L+k,.12]];
          face(pt(a0,1,Fz),pt(a1,1,Fz),pt(a0,0,Fz*.8),pt(a1,0,Fz*.8),uv);face(pt(a0,1,D),pt(a1,1,D),pt(a0,1,Fz),pt(a1,1,Fz),uv);face(pt(a0,0,-.01),pt(a1,0,-.01),pt(a0,0,Fz*.8),pt(a1,0,Fz*.8),uv)}};
        bar(1,1,1);bar(1,-1,2);bar(0,1,3);bar(0,-1,4);face(at(-W2,H2,D),at(W2,H2,D),at(-W2,-H2,D),at(W2,-H2,D));
        const cord=(a,b,t)=>{const s=[q.r[0]*t,0,q.r[2]*t];face(a,a.map((c,k)=>c+s[k]),b,b.map((c,k)=>c+s[k]),[[0,0],[.1,0],[0,3],[.1,3]])},top=at(0,h+.95,-.10);
        cord(at(-w*.70,h,-.02),top,.017);cord(at(w*.70,h,-.02),top,.017);cord(top,at(.01,h+5,-.12),.020);
        gl.bindBuffer(gl.ARRAY_BUFFER,pbuf);gl.bufferSubData(gl.ARRAY_BUFFER,0,new Float32Array(v));attr(p.a.aPos,3,20,0);attr(p.a.aUV,2,20,12);
        bind(0,picTex(i),u.tPic);gl.uniform1f(u.uKind,0);gl.uniform1f(u.uLit,places[i].lit??1);gl.drawArrays(gl.TRIANGLES,0,6);
        const m=S.mean,k=i*3;gl.uniform1f(u.uKind,1);gl.uniform3f(u.uEdge,.004+m[k]*.012,.003+m[k+1]*.009,.002+m[k+2]*.007);gl.drawArrays(gl.TRIANGLES,6,v.length/5-6)}});
    // flames
    p=P.flame;use(p,()=>{gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_COLOR);gl.depthMask(false);gl.bindBuffer(gl.ARRAY_BUFFER,quad);attr(p.a.aPos,2,0,0);
      for(const sl of list){if(sl.back)continue;gl.uniformMatrix4fv(p.u.uVP,false,sl.VP);S.rooms[sl.b].hd.flames.forEach((f,j)=>{const e=sl.eye,d=[f.p[0]-e[0],0,f.p[2]-e[2]],l=Math.hypot(d[0],d[2]),on=S.flick(sl.n,j);if(on<=.01||d[0]*fw[0]+d[2]*fw[2]<-1||mirror&&l>12)return;gl.uniform3fv(p.u.uAt,f.p);gl.uniform3f(p.u.uSide,-d[2]/l,0,d[0]/l);gl.uniform1f(p.u.uS,f.s);gl.uniform1f(p.u.uT,t+((sl.n%97+97)%97)*7.3+j*3.1);gl.uniform1f(p.u.uOn,Math.min(1,on)*Math.exp(-l*.04));gl.drawArrays(gl.TRIANGLE_STRIP,0,4)})}
      gl.depthMask(true);gl.disable(gl.BLEND)})}
  // the pictures of the mouth. g: {name: {E,F,R,U,ax,ay:[lo,hi],nx,ny,d,m}} with d the distance of each point of a net, m how much of it is leaves
  S.setGate=g=>{G={nets:{},pics:{}};const N=170,mo=new Float32Array(22*4);let s=5;const rn=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<22;i++)mo.set([.7+(rn()-.5)*3.4,-1.2+rn()*1.6,-5.2-rn()*1.6,rn()],i*4);G.motes=buf(mo);
    for(const k in g){const q=g[k],{nx,ny}=q,v=new Float32Array(nx*ny*6),ix=new Uint32Array((nx-1)*(ny-1)*6);let o=0,c=0;
      for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const u=i/(nx-1),w=j/(ny-1),a=(u*2-1)*q.ax,b=q.ay[1]-w*(q.ay[1]-q.ay[0]),r=[0,1,2].map(e=>q.F[e]+q.R[e]*a+q.U[e]*b),l=Math.hypot(...r),t=q.d[j*nx+i]/l;v[o++]=q.E[0]+r[0]*t;v[o++]=q.E[1]+r[1]*t;v[o++]=q.E[2]+r[2]*t;v[o++]=u;v[o++]=w;v[o++]=q.m[j*nx+i]/255}
      for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const p=j*nx+i;ix[c++]=p;ix[c++]=p+nx;ix[c++]=p+1;ix[c++]=p+1;ix[c++]=p+nx;ix[c++]=p+nx+1}
      // where something near stands before something far, the net would stretch between them as you walk. Those pieces are left out, and what shows there is the same picture on a smooth sheet further back
      const at=(p,a,b)=>{const m=Math.min(q.d[p],q.d[a],q.d[b]);return Math.max(q.d[p],q.d[a],q.d[b])-m>.08+m*.045};c=0;for(let e=0;e<ix.length;e+=3)if(!at(ix[e],ix[e+1],ix[e+2])){ix[c++]=ix[e];ix[c++]=ix[e+1];ix[c++]=ix[e+2]}const kept=c;
      const soft=(s,f,r)=>{const t=new Float32Array(nx*ny),w=new Float32Array(nx*ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let a=0,n=0;for(let e=-r;e<=r;e++){const v=s[j*nx+Math.min(nx-1,Math.max(0,i+e))];if(f)a=Math.max(a,v);else a+=v;n++}t[j*nx+i]=f?a:a/n}for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){let a=0,n=0;for(let e=-r;e<=r;e++){const v=t[Math.min(ny-1,Math.max(0,j+e))*nx+i];if(f)a=Math.max(a,v);else a+=v;n++}w[j*nx+i]=f?a:a/n}return w};
      const far=soft(soft(soft(q.d,true,5),false,6),false,6),vb=new Float32Array(v);for(let p=0;p<nx*ny;p++){const s=(far[p]+.03)/q.d[p];for(let e=0;e<3;e++)vb[p*6+e]=q.E[e]+(v[p*6+e]-q.E[e])*s}
      const all=new Uint32Array((nx-1)*(ny-1)*6);let g2=0;for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const p=j*nx+i;all[g2++]=p;all[g2++]=p+nx;all[g2++]=p+1;all[g2++]=p+1;all[g2++]=p+nx;all[g2++]=p+nx+1}
      G.nets[k]={q,v:buf(v),i:buf(ix.subarray(0,kept),gl.ELEMENT_ARRAY_BUFFER),n:kept,vb:buf(vb),ib:buf(all,gl.ELEMENT_ARRAY_BUFFER),nb:all.length}}};
  S.setGatePic=(k,sky,fire,hole)=>{if(!G){for(const q of[sky,fire,hole])q.close?.();return}const p=G.pics[k];if(p)for(const n in p)freeT(p[n]);G.pics[k]={sky:tex(sky,{flat:1,wrap:CL}),fire:tex(fire,{flat:1,wrap:CL}),hole:tex(hole,{flat:1,wrap:CL})}};
  S.gateHas=k=>!!(G&&G.pics[k]);
  S.dropGate=()=>{if(!G)return;for(const k in G.nets){for(const n of['v','i','vb','ib'])freeB(G.nets[k][n])}for(const k in G.pics)for(const n in G.pics[k])freeT(G.pics[k][n]);freeB(G.motes);G=null};
  // g: z0 where the first room begins on the row, sky, fire, breeze, layers [[name, how much]]. The passage itself is already drawn: the pictures leave it open
  function drawGate(g,H,t){const e=off(CAM.eye,-g.z0),V=M.look(e,off(CAM.at,-g.z0),CAM.up),VP=M.mul(PJ,V);gl.enable(gl.BLEND);gl.enable(gl.DEPTH_TEST);
    use(P.gate,()=>{const{u,a}=P.gate;gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.uniformMatrix4fv(u.uVP,false,VP);gl.uniform1f(u.uT,t);bind(4,grain||grey,u.tGrain);const L=g.layers.filter(([k,al])=>al>0&&G.nets[k]&&G.pics[k]);
      L.forEach(([k,al],i)=>{const n=G.nets[k],p=G.pics[k],q=L[i+1],Q=q&&G.nets[q[0]].q;gl.clear(gl.DEPTH_BUFFER_BIT);gl.uniform4f(u.uK,g.sky,g.fire,al,g.breeze);gl.uniform1f(u.uNear,i?1:0);bind(0,p.sky,u.tSky);bind(1,p.fire,u.tWarm);bind(2,p.hole,u.tHole);bind(3,q?G.pics[q[0]].hole:black,u.tNext);
        gl.uniform4f(u.uNA,...(q?[Q.ax,...Q.ay,q[1]]:[1,0,0,0]));if(q){gl.uniform3fv(u.uNE,Q.E);gl.uniform3fv(u.uNF,Q.F);gl.uniform3fv(u.uNR,Q.R);gl.uniform3fv(u.uNU,Q.U)}
        for(const[v,e,c]of[[n.vb,n.ib,n.nb],[n.v,n.i,n.n]]){gl.bindBuffer(gl.ARRAY_BUFFER,v);attr(a.aPos,3,24,0);attr(a.aUV,3,24,12);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,e);gl.drawElements(gl.TRIANGLES,c,gl.UNSIGNED_INT,0)}})});
    gl.disable(gl.DEPTH_TEST);gl.depthMask(false);
    if(grain&&g.mist>0)use(P.mist,()=>{const{u,a}=P.mist;gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.uniformMatrix4fv(u.uVP,false,VP);gl.uniform1f(u.uT,t);bind(0,grain,u.tGrain);gl.bindBuffer(gl.ARRAY_BUFFER,quad);attr(a.aPos,2,0,0);
      for(const z of[-5.9,-6.9,-8.0,-9.2]){const d=z-e[2];if(d<.25)continue;const n=Math.min(1,(d-.25)/1.6);gl.uniform1f(u.uOn,g.mist*n);gl.uniform4f(u.uAt,.4,-.95,z,7.);gl.uniform3f(u.uSky,.20*g.sky,.25*g.sky,.34*g.sky);const f=g.fire*(z>-7?.30:.16);gl.uniform3f(u.uFire,f,f*.44,f*.13);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}});
    if(g.motes>0)use(P.mote,()=>{const{u,a}=P.mote;gl.blendFunc(gl.ONE,gl.ONE);gl.uniformMatrix4fv(u.uVP,false,VP);gl.uniform1f(u.uT,t);gl.uniform1f(u.uPx,H/CAM.tan);gl.uniform1f(u.uOn,g.motes);gl.bindBuffer(gl.ARRAY_BUFFER,G.motes);attr(a.aD,4,0,0);gl.drawArrays(gl.POINTS,0,22)});
    gl.depthMask(true);gl.disable(gl.BLEND)}
  // cam: eye, at, tan (half height), ox, oy, roll. slots: the rooms round the visitor, as {n: place in the row, b: which room, turn}
  S.draw=(cam,W,H,t,slots,out=null)=>{
    const fw=nrm(sub(cam.at,cam.eye)),rl=cam.roll||0,side=nrm(crs(fw,[0,1,0])),here=slots.filter(s=>S.rooms[s.b]);CAM={tan:cam.tan,eye:cam.eye,at:cam.at,up:[side[0]*rl,1,side[2]*rl]};PJ=M.persp(cam.tan,W/H,.08,46,cam.ox||0,cam.oy||0);
    for(const s of here){s.F=hang(s.b,s.turn);view(s)}
    // the air is lit by whatever is nearest; each fades out before it would be swapped for another
    const fd=(d,a,b)=>1-Math.min(1,Math.max(0,(d-a)/(b-a))),dist=(p,s)=>Math.hypot(p[0]-s.eye[0],p[2]-s.eye[2]),near=here.filter(s=>!s.back).map(s=>[dist(s.F.pos,s),s]).sort((a,b)=>a[0]-b[0]).slice(0,2),
      nt=here.filter(s=>!s.back).map(s=>{const p=S.rooms[s.b].hd.flames[0].p;return[dist(p,s),s,p]}).sort((a,b)=>a[0]-b[0]).slice(0,2),pad=(l,v)=>{while(l.length<2)l.push(v);return l};
    AIR={p:pad(near.map(([,s])=>off(s.F.pos,s.n*LEN)),[0,-60,0]),f:pad(near.map(([,s])=>s.F.f),[0,0,1]),m:pad(near.map(([d,s])=>[...S.mean.subarray(s.b*3,s.b*3+3)].map(v=>v*fd(d,6.5,10.5))),[0,0,0]),t:pad(nt.map(([,s,p])=>off(up(p),s.n*LEN)),[0,-60,0]),c:pad(nt.map(([d,s])=>heat(s.n,0,.42*fd(d,6,10))),[0,0,0])};
    const m=near[0]?S.mean.subarray(near[0][1].b*3):[0,0,0],k0=near[0]?fd(near[0][0],6,10):0,dim=v=>Math.min(.09,Math.sqrt(Math.max(0,v*k0)*.004)),back=()=>gl.clearColor(dim(m[0]),dim(m[1]),dim(m[2]),1);
    const list=here.filter(s=>seen(s,fw)).sort((a,b)=>Math.abs(a.eye[2]-LEN/2)-Math.abs(b.eye[2]-LEN/2));gl.depthMask(true);
    const ws=list.find(s=>{const w=S.rooms[s.b].hd.pool;return w&&s.eye[2]>-3.5&&s.eye[2]<LEN+3.5&&(w.x-s.eye[0])*fw[0]+(w.z-s.eye[2])*fw[2]>-3});
    if(ws){const q=S.mir||.5,mw=Math.max(256,Math.round(W*q)),mh=Math.max(256,Math.round(H*q));if(!mir||mir.w!==mw||mir.h!==mh){freeR(mir);mir=target(mw,mh,0,1)}
      const w=S.rooms[ws.b].hd.pool,ms={n:ws.n,b:ws.b,F:ws.F};view(ms,new Float32Array([1,0,0,0,0,-1,0,0,0,0,1,0,0,2*WATER,0,1]));back();gl.bindFramebuffer(gl.FRAMEBUFFER,mir.f);gl.viewport(0,0,mir.w,mir.h);
      // only the part of the picture that the pool covers is worth painting twice
      let x0=1,x1=-1,y0=1,y1=-1,all=false;for(const a of[-1.3,1.3])for(const b of[-1.3,1.3]){const v=[w.x+w.rx*a,WATER,w.z+w.rz*b],c=[0,1,3].map(k=>ws.VP[k]*v[0]+ws.VP[4+k]*v[1]+ws.VP[8+k]*v[2]+ws.VP[12+k]);if(c[2]<.1){all=true;break}x0=Math.min(x0,c[0]/c[2]);x1=Math.max(x1,c[0]/c[2]);y0=Math.min(y0,c[1]/c[2]);y1=Math.max(y1,c[1]/c[2])}
      if(all)x0=y0=-1,x1=y1=1;const px=(v,n)=>Math.max(0,Math.min(n,Math.round((v*.5+.5)*n)));gl.enable(gl.SCISSOR_TEST);gl.scissor(px(x0-.06,mir.w),px(y0-.08,mir.h),px(x1+.06,mir.w)-px(x0-.06,mir.w),px(y1+.08,mir.h)-px(y0-.08,mir.h));
      gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);world([ms],[fw[0],-fw[1],fw[2]],WATER+.002,t);gl.disable(gl.SCISSOR_TEST)}
    back();gl.bindFramebuffer(gl.FRAMEBUFFER,out);gl.viewport(0,0,W,H);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);world(list,fw,-99,t);
    gl.enable(gl.BLEND);gl.depthMask(false);
    if(ws)use(P.water,()=>{gl.blendFunc(gl.ONE,gl.SRC_ALPHA);const p=P.water;common(p,ws);gl.uniform1f(p.u.uT,t);bind(0,mir.t,p.u.tMir);gl.bindBuffer(gl.ARRAY_BUFFER,S.rooms[ws.b].water);attr(p.a.aPos,3,0,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)});
    if(S.dust>0)use(P.dust,()=>{gl.blendFunc(gl.ONE,gl.ONE);const u=P.dust.u;gl.uniform1f(u.uT,t);gl.uniform1f(u.uDust,S.dust);gl.uniform1f(u.uPx,H/cam.tan);for(const[d,s]of near)if(d<10){const r=S.rooms[s.b];common(P.dust,s);gl.uniform3fv(u.uEye2,s.eye);gl.bindBuffer(gl.ARRAY_BUFFER,r.dust);attr(P.dust.a.aD,4,0,0);gl.drawArrays(gl.POINTS,0,r.dn)}});
    gl.depthMask(true);gl.disable(gl.BLEND);if(S.gate&&G)drawGate(S.gate,H,t)};
  return S;
}
return{make,M,sub,dot,crs,nrm,WATER,LEN};
})();
if(typeof module!=='undefined')module.exports=Cave;
