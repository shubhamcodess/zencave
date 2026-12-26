"""River of small lamps: our own. Oil lamps in leaf boats go down the river after sunset, past old stone steps. N is the night, G the last of the glow, V the lights on the bank."""
from kit import *
r=np.random.default_rng(55);R=lambda a,b:float(r.uniform(a,b));xs=np.arange(W,dtype=np.float32);full=lambda c:np.broadcast_to(np.asarray(c,np.float32),(H,W,3))
HY=418;MX,MY=1180,120
six=lambda n,g,v=None:np.concatenate([n,g,np.zeros_like(n) if v is None else v],-1)
t=cl(Y/HY);n1=noise(420,60,1,5);N=mixc(hexl('#0d1838'),hexl('#35527e'),t**1.2)*.62;cl_=sm(n1,.50,.74)*sm(Y,60,200);N=mixc(N,hexl('#4a6690')*.62,cl_*.55);md=np.hypot(X-MX,Y-MY);N+=(np.exp(-md/60)*.10+np.exp(-md/240)*.035)[...,None]*c3(.75,.88,1.)
g=np.exp(-((Y-HY)/120)**2);side=.40+.75*np.exp(-((X-760)/520)**2);G_=(g*side)[...,None]*c3(.62,.235,.085)+(np.exp(-((Y-HY+130)/110)**2)*side)[...,None]*c3(.22,.075,.085)+(np.exp(-((Y-150)/150)**2))[...,None]*c3(.035,.020,.06)+(cl_*side)[...,None]*c3(.36,.12,.08)*(.4+t)[...,None]
P=six(N,G_).astype(np.float32);hg=np.zeros((H,W));ph=np.zeros((H,W));strokes(P,hg,ph,P.copy(),.05*np.sin(X/170)+.12*(noise(280,70,2)-.5),6000,100,9,3,Y<HY+20,.06,keep=.65,bris=.5)
def lay(m,c):
    global P
    P=P*(1-m[...,None])+c*m[...,None]
cr=(md<27)&(np.hypot(X-MX+13,Y-MY-5)>24);cm=G(cr.astype(np.float32),.8);P[...,:3]=P[...,:3]*(1-cm)[...,None]+(cm*1.15)[...,None]*c3(.95,.97,.86)
SD=np.zeros((H,W),np.float32);SP=np.zeros((H,W),np.int32)
for i in range(420):
    x,y=r.random()*W,r.random()**1.3*330;b=(.05+.32*r.random()**3)*(1-y/420);s=R(.62,.9);k=3;q=(slice(max(0,int(y)-k),int(y)+k+1),slice(max(0,int(x)-k),int(x)+k+1));v=b*np.exp(-((X[q]-x)**2+(Y[q]-y)**2)/(2*s*s));w=v>SD[q];SP[q]=np.where(w,i%24,SP[q]);SD[q]=np.maximum(SD[q],v)
SKY=np.ones((H,W),np.float32)
def back(ys,nc,gc,seed,k):
    global SKY
    m=sm(Y,ys[None]-1.2,ys[None]+1.2);tx=noise(30,14,seed,4);a=np.full((H,W),k,np.float32);lay(m,mixc(six(mixc(hexl(nc)*.35,hexl(nc),tx),mixc(hexl(gc)*.3,hexl(gc),tx)*.5),six(full(hexl('#35527e')*.45),full(c3(.34,.125,.055))*side[...,None]),a));SKY*=1-m
nz=lambda s,g,o=3:(noise(g,900,s,o)[300]-.5)*2
back(HY-34-46*np.exp(-((xs-1180)/330)**2)-30*np.exp(-((xs-420)/260)**2)-12*nz(4,180),'#1c2c4a','#4a2a34',5,.62);back(HY-14-20*np.exp(-((xs-900)/420)**2)-9*nz(6,90),'#14203a','#38202a',7,.36)
# far trees along the water
def canopy(x0,x1,base,h,seed,k,step=16):
    global SKY
    rr=np.random.default_rng(seed);A=Image.new('L',(W*2,H*2),0);B=Image.new('L',(W*2,H*2),0);a,b=ImageDraw.Draw(A),ImageDraw.Draw(B);x=x0
    while x<x1:
        hh=h*rr.uniform(.55,1.15);yb=base(x);a.line([(x*2,yb*2),(x*2,(yb-hh*.6)*2)],fill=255,width=max(2,int(h*.05)))
        for i in range(int(110+h*3.2)):
            an=rr.random()*TAU;q=np.array([math.cos(an),math.sin(an)])*rr.random()**.6*(1+.18*math.sin(3*an+x)+.12*math.sin(7*an+x*2))*(.62,.44);cx,cy=x+q[0]*hh*.95,yb-hh*.66+q[1]*hh*.8;s=max(.9,h*.0145)*rr.uniform(.6,1.5);sh=int(np.clip(110-150*q[1]*1.6+rr.normal()*34,8,255));e=[(cx-s*1.5)*2,(cy-s)*2,(cx+s*1.5)*2,(cy+s)*2];a.ellipse(e,fill=255);b.ellipse(e,fill=sh)
        x+=step*rr.uniform(.6,1.5)
    a=np.asarray(A.resize((W,H),Image.BOX),np.float32)/255;b=np.asarray(B.resize((W,H),Image.BOX),np.float32)/255;v=np.where(a>.02,b/np.maximum(a,.02),0);air=np.full((H,W),k,np.float32);lay(a,mixc(six(mixc(hexl('#060d18'),hexl('#2c4a56'),v)*.50,mixc(c3(.006,.004,.004),hexl('#8a4a30')*.5,v**1.5)),six(full(hexl('#35527e')*.42),full(c3(.30,.11,.05))*side[...,None]),air));SKY*=1-a
canopy(560,1060,lambda x:HY+4,34,11,.34,11);canopy(1040,1640,lambda x:HY+8+(x-1040)*.03,78,12,.16,20)
# ---- the river
bankL=lambda y:560-(y-HY)**1.06*1.18+16*np.sin(y/46.);bankR=lambda y:1075+(y-HY)**1.02*1.15+18*np.sin(y/60.+1)
dy=np.maximum(Y-HY,0);p_=dy/(H-HY);wn=noise(300,24,21,4);src=np.clip(HY-dy*.80-8,0,H-1);wob=6*(noise(90,9,22,3)-.5)*(1+10*p_);blur=np.stack([G(P[...,i],(3,6)) for i in range(9)],-1);ref=np.stack([mc(blur[...,i],[src,np.clip(X+wob*3,0,W-1)],order=1) for i in range(9)],-1)
wat=ref*(.62+.25*wn)[...,None]*c3(.80,.95,1.,.95,.9,.9,1,1,1)+six(full(hexl('#0d2740')*.16),full(c3(.012,.005,.006)));wm=sm(Y,HY+3,HY+6)
P=P*(1-wm[...,None])+wat*wm[...,None];PHI=(np.log(np.maximum(dy,2))*17+noise(170,40,23,3)*7).astype(np.float32);T=P.astype(np.float32).copy();P=P.astype(np.float32);fl=.05*np.sin(X/140)+.10*(noise(130,40,24)-.5);wa=Y>HY+8
far_=wa&(Y<HY+130);strokes(P,hg,ph,T,fl,7000,26,2.4,25,far_,.10,keep=.8,bris=.4);strokes(P,hg,ph,T,fl,6500,64,5.4,26,wa&~far_,.12,keep=.85,bris=.5);strokes(P,hg,ph,T*1.12,fl,7000,38,2.8,27,wa&~far_,.18,keep=.8,bris=.5)
gl=np.exp(-((X-MX+30*np.sin(Y/37))/(16+dy*.16))**2)*sm(noise(60,7,28,3),.50,.74)*wa*np.exp(-dy/420);P[...,:3]+=(gl*.30)[...,None]*c3(.75,.88,1.)
AMP=.16*wa.astype(np.float32);WATER=wa.copy()
# ---- old steps going down into the water on the left, and what stands on them
def slab(pts,nc,gc,seed,lit=0.,k=1.):
    m=poly(pts);tx=noise(60,16,seed,4)*.7+.3*noise(7,5,seed+1,2);c=six(mixc(hexl(nc)*.35,hexl(nc),tx)*.50*k,mixc(hexl(gc)*.2,hexl(gc),tx)*.18*k);lay(m,c);global SKY,AMP,WATER;AMP*=1-m;WATER&=~(m>.3);SKY*=1-m;return m
E_=[]
ST=11
for i in range(ST):
    f=i/ST;q=(1-f)**1.6;yt=HY+16+(H-HY+120)*(i/ST)**1.75;xe=bankL(max(yt,HY+2))+36-10*i*0
    hh=6+62*(i/ST)**1.35;slab([(-20,yt-hh*2.2),(xe-hh*2.6,yt-hh*2.2),(xe,yt),(-20,yt)],'#3d5270','#8a5a48',40+i);slab([(-20,yt),(xe,yt),(xe-hh*.10,yt+hh),(-20,yt+hh)],'#16223a','#3a2426',60+i);E_.append((xe,yt,hh))
def tower(x,y,w,h,seed,win=()):
    """a small river temple: tiers that curve up to a point"""
    L,Rr=[],[]
    for i in range(41):t=i/40;ww=w*(1-t**1.9)*(1+.05*(i%4<2))*.5+1.2;L.append((x-ww,y-h*.34-h*.66*t));Rr.append((x+ww,y-h*.34-h*.66*t))
    m=slab(L+Rr[::-1],'#2c3e5c','#7a4c3c',seed);b=slab([(x-w*.62,y),(x+w*.62,y),(x+w*.62,y-h*.34),(x-w*.62,y-h*.34)],'#33476a','#84543f',seed+1);v=(np.exp(-((X-x-w*.45)/(w*.35))**2)*(m+b)*.10)[...,None]*c3(1.,.5,.2);P[...,3:6]+=v*.6;sh=(sm(x-X,-w*.05,w*.5)*(m+b)*.45).clip(0,1);P[...]*=(1-sh)[...,None]
    for i in range(3):
        a=x+(i-1)*w*.38;ar=poly([(a-w*.11,y)]+[(a+w*.11*math.cos(q),y-h*.15-h*.09*math.sin(q)) for q in np.linspace(math.pi,0,12)]+[(a+w*.11,y)]);k=.9 if i==1 else .55;P[...,:6]*=(1-.8*ar)[...,None];P[...,6:]+=(ar*k*np.exp(-((Y-y+h*.06)/(h*.16))**2))[...,None]*c3(1.,.50,.15);P[...,6:]+=(np.exp(-np.hypot(X-a,(Y-y+h*.06)*1.2)/(w*.5))*.05*k)[...,None]*c3(1.,.45,.14)
    P[...,6:]+=(np.exp(-np.hypot(X-x,Y-y+h*1.03)/2.2)*.9)[...,None]*c3(1.,.55,.2);fg=lines([([(x,y-h*.98),(x,y-h*1.10)],1.6)]);lay(fg,six(full(hexl('#0c1526')*.4),full(c3(.03,.012,.008))))
canopy(-40,330,lambda x:HY+26,190,13,.05,44)
tower(330,HY+10,92,196,80);tower(196,HY+22,124,282,82);tower(438,HY+4,58,112,84);tower(60,HY+30,84,176,86)
def lampat(x,y,k):
    """a lamp that stands still on the steps"""
    bow=sm(1-np.hypot((X-x)/(9*k),(Y-y)/(3.6*k)),0,.3)*(Y>y-1.6*k);lay(bow,six(full(hexl('#2a1c16')*.2),full(c3(.05,.02,.01)),full(c3(.55,.22,.06))));f=np.exp(-((X-x)/(2.1*k))**2-((Y-y+7*k)/(5.2*k))**2);P[...,6:]+=(f*2.1)[...,None]*c3(1.,.62,.22)+(np.exp(-np.hypot(X-x,(Y-y+4*k))/(20*k))*.24)[...,None]*c3(1.,.46,.13)
for i in range(3,ST):
    xe,yt,hh=E_[i];n=3 if i<8 else 2
    for j in range(n):
        x=xe-hh*(1.5+2.5*j+R(-.4,.4))
        if x>10 and yt-hh*.8<H-20:lampat(x,yt-hh*(.55+.7*r.random()),.42+hh/34)
# someone sitting on the steps, wrapped in a shawl
def sitter(x,y,h,nc,gc,seed):
    p=lambda u,v:(x+u*h,y-v*h);slab(bez(p(-.30,0),p(-.34,.42),p(-.16,.78),p(.02,.80),n=14)+bez(p(.02,.80),p(.18,.72),p(.20,.44),p(.42,.36),n=12)+bez(p(.42,.36),p(.52,.18),p(.50,.05),p(.52,0),n=8),nc,gc,seed);hd=sm(1-np.hypot(X-p(.04,.90)[0],Y-p(.04,.90)[1])/(h*.125),0,.12);lay(hd,six(full(hexl('#131c2e')*.45),full(c3(.03,.014,.010))));P[...,6:]+=((np.exp(-np.hypot(X-p(.55,.3)[0],Y-p(.55,.3)[1])/(h*.35))*hd*.5)+np.exp(-((X-p(.40,.36)[0])/(h*.10))**2-((Y-p(.40,.30)[1])/(h*.22))**2)*.12)[...,None]*c3(1.,.48,.16)
sitter(74,694,104,'#24344f','#6a3a34',95);lampat(146,694,1.5)
# reeds near us on the right
sg=[]
for i in range(130):
    x=1290+330*r.random()**.6;h=R(90,330)*(.5+.5*(x-1290)/330);b=R(-60,20);sg.append((bez((x,1010),(x+b*.2,1010-h*.6),(x+b,1010-h),n=12),R(1.6,4.2)))
m=lines(sg,1);lay(m,six(mixc(hexl('#050b14'),hexl('#1e3644'),noise(8,60,96,2))*.4,mixc(c3(.004,.002,.002),c3(.10,.035,.018),noise(8,60,97,2))));AMP*=1-m;REED=m
sm_=.30*np.exp(-((Y-HY-10)/16)**2)*(.4+noise(260,20,98,3));P=P*(1-sm_[...,None])+six(full(hexl('#4a6690')*.42),full(c3(.30,.12,.06)))*sm_[...,None]
P=edge(P*(1+.4*(impasto(hg,.05)-1))[...,None]);N,G_,V=[P[...,i:i+3].astype(np.float32) for i in(0,3,6)];print('painted',time.time()-T0,flush=True)
# ---- the lamps on the water. Each lane is a line of boats; in one loop every boat moves up to where the next one was
F=48;rho=1.42;LN=[(-.70,0),(.10,0),(.78,0),(-.28,0),(.44,1),(-.50,1),(.98,1),(-.92,1),(.27,2),(-.10,2),(.62,2),(-1.12,2)];rr=np.random.default_rng(4);LP=[np.zeros((F,H,W),np.float32) for _ in range(3)];mid=lambda y:830+ (y-HY)*-.02+.09*(y-HY)*math.sin((y-HY)/120.+.4)
for li,(u,gk) in enumerate(LN):
    q0=rr.random();ju=[rr.uniform(-.05,.05) for _ in range(40)]
    for f in range(F):
        for i in range(17):
            q=i+q0+f/F;d=3.2*rho**q
            if d>H-HY+150:break
            y=HY+5+d;k=d/250.;x=mid(y)+u*(26+d*.80)+5*k*math.sin(TAU*f/F+li)
            hl=int(62*k+5);b=(slice(max(0,int(y-46*k-5)),min(H,int(y+150*k+6))),slice(max(0,int(x-hl)),min(W,int(x+hl))))
            if b[0].stop<=b[0].start or b[1].stop<=b[1].start:continue
            fk=1+.10*math.sin(TAU*(3*f/F)+li*2+i*0)+.06*math.sin(TAU*(7*f/F)+li);dx,dy_=X[b]-x,Y[b]-y;kk=max(k,.10);w1=max(1.05,3.4*kk);h1=max(1.3,8.5*kk);a=1.15*fk*np.exp(-(dx/w1)**2-((dy_+9*kk)/h1)**2)
            a=a+.17*fk*np.exp(-np.hypot(dx,dy_+7*kk)/(15*kk+1))+.20*np.exp(-(dx/(12*kk+.7))**6-((dy_-(7.5-4.5*(dx/(12*kk+.7))**2)*kk)/(2.6*kk+.45))**2)   # halo, and the leaf boat it lights
            rp=np.sin((dy_)/(3.1*kk+.6)+TAU*(4*f/F)+li)*.5+.5;sw=dx-3.0*kk*np.sin(dy_/(6*kk+.8)-TAU*(3*f/F));a=a+(dy_>8*kk)*.50*fk*np.exp(-(sw/(4.6*kk+.7))**2)*np.exp(-dy_/(46*kk+1.5))*(.30+.70*rp)
            fade=min(1,q*.13)**1.4;v=LP[gk][f][b];v+=a*fade
ok=WATER|((Y>HY-16)&(SKY<.9)&(Y<HY+20))|(REED>.02)&(Y>HY+30);ok&=(Y>HY-14);blk=(1-REED*.85)
for a in LP:a*=blk[None];a[:,~ok]=0;a-=.030*(1-np.exp(-a/.030));np.minimum(a,1.6,out=a)
mx=np.max([a.max(0) for a in LP],0);lm=mx>.006;A=np.concatenate([a[:,lm].T for a in LP],1);print('lamps',lm.mean(),time.time()-T0,flush=True)
np.savez('out/lamps.npz',N=N,G=G_,V=V);o=N+G_*.35+V;v=sum(a[0] for a in LP);show(o+np.stack([1.9*v**1.15,.80*v**1.45,.22*v**2.2],-1),'lamps')
p=Pack(dict(N=N,G=G_,V=V),[(N+G_*.4+V,1.),(G_,.5),(V,.6),(N*1.5,.5)]);ss=(SD*(SKY>.6)>.006)&~lm;SD*=SKY;p.stars(ss,SD,SP,1);w_=(AMP>.05)&~lm&~ss;p.wave(w_,AMP,PHI,9000,0,2.,1);p.wave(~w_&~lm&~ss,AMP*0,PHI*0,14500,0);p.loop(lm,A,33000,2,'boats',1.7,w=.52,base=1.,dims=22);p.save('lamps')
