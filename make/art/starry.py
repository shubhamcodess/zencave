"""Our own Starry Night, after Vincent van Gogh (1889). Painted stroke by stroke along a wind field; the wind later moves through the strokes as colour."""
from kit import *
r=np.random.default_rng(3);R=lambda a,b:r.uniform(a,b)
MOON=(1395,168);SW=[(742,322,165,1.),(985,398,112,-1.)]
ST=[(150,118,46),(338,66,34),(470,205,40),(618,92,44),(858,88,38),(1072,150,46),(1236,70,36),(1182,322,34),(1532,360,38),(560,500,62),(60,330,34),(1298,452,26)]
# ---- the wind
vx=np.ones_like(X)*1.;vy=.50*np.sin(X/190+Y/260+.6)+.22*np.sin(X/83-Y/120)
for cx,cy,rad,s in SW:
    dx,dy=X-cx,Y-cy;d=np.hypot(dx,dy)+1e-3;k=4.2*np.exp(-(d/(rad*1.35))**2);vx+=(-dy/d*s-.33*dx/d)*k;vy+=(dx/d*s-.33*dy/d)*k
def halo(cx,cy,rad,s=1.,k0=7.):
    global vx,vy
    d=np.hypot(X-cx,Y-cy)+1e-3;k=k0*np.exp(-(d/(rad*1.15))**4);vx+=-(Y-cy)/d*k*s;vy+=(X-cx)/d*k*s
for x,y,q in ST:halo(x,y,q*1.5)
halo(*MOON,128,1.,9.)
hill=lambda x:648-70*sm(x,700,1500)+26*np.sin(x/150+.4)+13*np.sin(x/61)
hy=hill(X);k=sm(Y,hy-190,hy-10);vy=vy*(1-k*.6)+np.gradient(hill(np.arange(W)))[None]*k*2.2
ang=np.arctan2(vy,vx);ca,sa=np.cos(ang),np.sin(ang)
# streaks: noise smeared along the wind
def smear(sx,sy,seed,n=26,st=3.):
    a=noise(sx,sy,seed,3,.6);o=a.copy()
    for sg in(-1,1):
        x,y=X.copy(),Y.copy()
        for i in range(n):
            j=(np.clip(y,0,H-1).astype(int),np.clip(x,0,W-1).astype(int));x+=ca[j]*st*sg;y+=sa[j]*st*sg;o+=a[np.clip(y,0,H-1).astype(int),np.clip(x,0,W-1).astype(int)]
    o/=2*n+1;return (o-o.mean())/o.std()
s1,s2,s3=smear(16,16,1),smear(34,34,2),smear(7,7,3,18,2.)
deep,ultra,cob,sky,pale,mint=[hexl(h) for h in('#0d1c4a','#1a3478','#2c5fa6','#5f9cc4','#b4d2cf','#8fc0a8')]
v=.45*s1+.45*s2+.25*s3;sw=sum(np.exp(-(np.hypot(X-cx,Y-cy)/(q*1.25))**2) for cx,cy,q,_ in SW);v+=.9*sw-.35+.35*sm(Y,250,600)
N=mixc(deep,ultra,sm(v,-1.4,-.4));N=mixc(N,cob,sm(v,-.5,.45));N=mixc(N,sky,sm(v,.4,1.25));N=mixc(N,pale,sm(v,1.15,2.1)*.9);N=mixc(N,mint,.35*sm(s2,.6,1.6)*sm(Y,120,520))
N*=.52
S=np.zeros_like(N);gold,amber,cream,lime=[hexl(h) for h in('#f0b83c','#d98a28','#fdf3c4','#cfd98a')]
def star(x,y,q,b=1.):
    global S,N
    d=np.hypot(X-x,Y-y)/q;a=np.arctan2(Y-y,X-x);rg=.72+.28*np.cos(d*8.6+.9*np.sin(a*3+x));
    S+=(np.exp(-(d/.30)**2)*1.35*b)[...,None]*cream+(np.exp(-(d/.62)**2)*.62*b)[...,None]*gold*rg[...,None]+(np.exp(-(d/1.25)**2)*.24*b)[...,None]*lime*rg[...,None]+(np.exp(-d/1.3)*.05*b)[...,None]*sky
    N*=(1-.55*np.exp(-(d/.9)**2))[...,None]
for i,(x,y,q) in enumerate(ST):star(x,y,q,1.+.5*(i==9))
mx,my=MOON;d=np.hypot(X-mx,Y-my);a=np.arctan2(Y-my,X-mx);rg=.75+.25*np.cos(d/10.5+.8*np.sin(a*4))
S+=(np.exp(-(d/74)**2)*.70)[...,None]*gold*rg[...,None]+(np.exp(-(d/135)**2)*.30)[...,None]*lime*rg[...,None]+(np.exp(-d/190)*.09)[...,None]*sky;N*=(1-.6*np.exp(-(d/105)**2))[...,None]
T=np.concatenate([N,S],-1);out=T*.8;hg=np.full((H,W),.5);ph=np.zeros((H,W));skym=(Y<hy+14)
star_d=np.min([np.hypot(X-x,Y-y)/q for x,y,q in ST]+[d/105],0)
for n,L,w,sd,j in((5200,92,11,11,.10),(15000,66,6.2,12,.13),(17000,46,3.6,13,.17)):strokes(out,hg,ph,T,ang,n,L,w,sd,skym,j,lam=150,bris=.6)
near=skym&(star_d<1.9);strokes(out,hg,ph,T*1.06,ang,9000,26,3.6,14,near,.14,lam=110,bris=.4)
cres=(d<47)&(np.hypot(X-mx+21,Y-my+9)>40);cm=G(cres.astype(np.float32),1.);out[...,:3]*=(1-cm)[...,None];out[...,3:]=out[...,3:]*(1-cm)[...,None]+(cm*1.55)[...,None]*cream*(.85+.3*noise(9,9,40))[...,None]
print('sky',time.time()-T0,flush=True)
P=out;AMP=.42*np.ones((H,W),np.float32)*(1-.5*np.exp(-(d/50)**2));Vw=np.zeros((H,W,3),np.float32)
def lay(mask,T6,a,ns,seed,order=None,jit=.14,amp=.0,bris=.5):
    """paint a thing on top: flat first, then strokes"""
    global P,AMP
    m=mask[...,None];P=P*(1-m)+T6*m*.85;AMP=AMP*(1-mask)+amp*mask;Q=P.copy()
    for i,(n,L,w) in enumerate(ns):strokes(Q,hg,ph,T6,a,n,L,w,seed+i,mask>.5,jit,order=order,lam=150,bris=bris)
    P=P*(1-m)+Q*m
six=lambda n,s=None:np.concatenate([n,np.zeros_like(n) if s is None else s],-1)
moonside=.55+.45*sm(X,200,1500)
# ---- hills
far=sm(Y,hy-1,hy+2);n1=noise(120,40,51);ha=np.arctan2(np.gradient(hill(np.arange(W)))[None]*1.4+.30*np.sin(X/55+Y/30),1.)
c=mixc(hexl('#152a5c'),hexl('#3f74a4'),sm(n1+.25*np.sin(X/70+Y/16),.45,.95));lay(far,six(c*.44,(c*.10*moonside[...,None])*c3(1.2,1.1,.6)),ha,((3600,62,8),(6000,40,4)),60)
h2=lambda x:742-52*np.sin((x-250)/330)-20*np.sin(x/120+1)+18*sm(x,1100,1600);m2=sm(Y,h2(X)-1,h2(X)+2);n2=noise(80,26,52);c=mixc(hexl('#0f2248'),hexl('#2e6684'),sm(n2+.2*np.sin(X/46-Y/13),.45,.95));c=mixc(c,hexl('#4f7d5a'),.5*sm(noise(60,30,53),.55,.75))
lay(m2,six(c*.40,(c*.10*moonside[...,None])*c3(1.2,1.1,.6)),np.arctan2(np.gradient(h2(np.arange(W)))[None]*1.5+.25*np.sin(X/40+Y/20),1.),((3600,50,7),(7000,32,3.6)),63)
# ---- orchard and village
gy=lambda x:838+22*np.sin(x/240+2);m3=sm(Y,gy(X)-2,gy(X)+3);c=mixc(hexl('#12283a'),hexl('#3b6a56'),sm(noise(50,18,54),.35,.8));lay(m3,six(c*.36,c*.07),.12*np.sin(X/60)+.05,((3000,44,6),(6000,24,3.2)),66)
def bush(x,y,q,seed):
    m=np.zeros((H,W),np.float32)
    for i in range(6):a_=R(0,6.28);m=np.maximum(m,sm(1-np.hypot((X-x-q*.55*math.cos(a_))/q,(Y-y-q*.30*math.sin(a_))/(q*.72)),.30,.36))
    lt=sm((X-x)*.6-(Y-y)*1.1,-q*.6,q*.9);c=mixc(hexl('#0c1f33'),hexl('#4d8468'),lt*(.5+.5*noise(14,12,seed)));lay(m,six(c*.42,c*.12*lt[...,None]),np.arctan2(Y-y,X-x)+1.57+.6*np.sin(X/11),((int(q*7),q*.55,4.2),(int(q*12),q*.35,2.6)),seed)
for i,(x,y,q) in enumerate(((520,800,36),(585,815,44),(660,806,32),(735,818,38),(1180,806,40),(1255,796,46),(1330,800,40),(1410,790,48),(1490,796,42),(1570,786,48))):bush(x,y,q,70+i)
WIN=[]
def house(x,y,w,h,rf,tone,win,flip=1):
    """x,y: foot of the front, w,h its size, rf roof height"""
    b=w*.62*flip;L=[(x,y),(x+w,y),(x+w,y-h),(x+w/2,y-h-rf),(x,y-h)];fr=poly(L);sd=poly([(x+w if flip>0 else x,y),(x+w+b if flip>0 else x+b,y-h*.10),(x+w+b if flip>0 else x+b,y-h*1.02),(x+w if flip>0 else x,y-h)]);e=x+w if flip>0 else x
    rfm=poly([(e,y-h+2),(x+w/2,y-h-rf-1),(x+w/2+b,y-h*1.02-rf),(e+b,y-h*1.02+2)])
    c1=np.broadcast_to(hexl(tone),(H,W,3))*(.75+.5*noise(16,8,int(x)))[...,None]
    lay(sd,six(c1*.20,c1*.03),np.full((H,W),1.5),((int(w*6),14,3.2),),int(x)+1);lay(fr,six(c1*.34,c1*.09),np.full((H,W),1.5),((int(w*8),14,3.2),),int(x)+2)
    c2=mixc(hexl('#20324f'),hexl('#6d6f8a'),noise(10,20,int(x)+5));lay(rfm,six(c2*.34,c2*.12),np.full((H,W),math.atan2(h*.02+rf*.0,1)+.05),((int(w*7),18,3.),),int(x)+3)
    ed=lines([([(x,y-h),(x+w/2,y-h-rf),(x+w,y-h)],2.2)],2);global P;P[...,:3]=P[...,:3]*(1-.7*ed[...,None])+hexl('#0b1630')*.25*(.7*ed)[...,None]
    for(u,v_) in win:WIN.append((x+w*u,y-h*v_,w))
hs=[(610,846,46,30,22,'#7d92a8',((.3,.5),(.7,.5)),1),(692,852,40,34,20,'#8b8f94',((.5,.5),),1),(770,846,52,30,26,'#6f8aa6',((.3,.5),(.72,.5)),-1),(842,858,44,36,22,'#93928c',((.35,.5),),1),(1022,858,50,34,26,'#7b8ea2',((.3,.5),(.7,.5)),1),(1112,850,44,30,22,'#8a94a0',((.5,.5),),1),(1196,856,54,34,24,'#6d86a4',((.28,.5),(.7,.5)),-1),(1290,850,46,32,24,'#858c94',((.5,.5),),1),(660,884,58,38,26,'#7a8da4',((.28,.5),(.7,.5)),1),(1086,890,60,40,28,'#8d9196',((.3,.5),(.72,.5)),-1),(1240,892,56,38,26,'#768ba4',((.3,.52),(.7,.52)),1),(560,880,44,34,22,'#8a9098',((.5,.5),),1)]
for q in hs:house(*q)
# the church: a tall thin spire that breaks the line of the hills
house(905,868,62,44,30,'#8f99a4',((.5,.45),),1);tw=poly([(884,868),(912,868),(912,752),(884,752)]);c1=np.broadcast_to(hexl('#8894a4'),(H,W,3));lay(tw,six(c1*.34*sm(912-X,-4,30)[...,None]+c1*.05,c1*.10*sm(X,880,914)[...,None]),np.full((H,W),1.57),((420,18,3.4),),900)
sp=poly([(879,755),(917,755),(899,596),(897,596)]);c2=mixc(hexl('#16264a'),hexl('#5d7795'),sm(X,884,914));lay(sp,six(c2*.36,c2*.13),np.full((H,W),1.57),((420,30,3.),),903);WIN+=[(898,786,34),(898,832,34)]
for x,y,w in WIN:
    q=max(2.1,w*.062);m=poly([(x-q,y-q*1.5),(x+q,y-q*1.5),(x+q,y+q*1.5),(x-q,y+q*1.5)]);Vw+=(m*1.7)[...,None]*c3(1.,.60,.20);dd=np.hypot(X-x,(Y-y)*1.1);Vw+=((np.exp(-(dd/11)**2)*.22+np.exp(-dd/34)*.045)*(1-m))[...,None]*c3(1.,.46,.13)*(.4+P[...,:3].mean(-1)[...,None]*14).clip(0,1.6)
for i,(x,y,q) in enumerate(((480,912,58),(740,926,50),(850,938,46),(980,930,52),(1170,944,56),(1350,922,62),(1460,930,66),(1570,918,64),(610,948,54),(1040,966,50))):bush(x,y,q,110+i)
m=sm(Y,952+14*np.sin(X/90),962+14*np.sin(X/90));c=mixc(hexl('#081425'),hexl('#22483f'),noise(30,20,57));lay(m,six(c*.34,c*.05),-.9+.5*np.sin(X/37),((2600,30,4.6),(3200,20,2.6)),130)
# ---- the cypress, like a dark flame
def cyp(cx,top,foot,wd,seed):
    t=cl((Y-top)/(foot-top));c0=cx+wd*.18*np.sin(t*5.2+seed)+wd*.06*np.sin(t*14);w=wd*(t**.62)*(1-.35*t**4)*(1+.16*np.sin(t*21+seed)*np.sign(X-c0)+.12*np.sin(t*37+2*seed));e=(np.abs(X-c0)-w)/9+1.6*(noise(20,34,seed)-.5);m=sm(-e,-.35,.35)*(Y>top)
    u=(X-c0)/np.maximum(w,1);aa=-1.57+.55*u+.42*np.sin(Y/38+u*4+seed);k=.5+.5*np.sin(u*9+Y/29+2*noise(40,60,seed+1)*6);c=mixc(hexl('#070d16'),hexl('#1f3a32'),k*.9);c=mixc(c,hexl('#5a4a2a'),.45*sm(noise(18,46,seed+2),.58,.75));c=mixc(c,hexl('#23407a'),.35*sm(np.abs(u),.6,1.))
    lay(m,six(c*.46,c*.10*sm(u,-.2,1.)[...,None]),aa,((int(wd*22),66,7.5),(int(wd*46),44,4.4),(int(wd*50),28,2.4)),seed+200,jit=.22,amp=.0)
cyp(372,330,1040,46,5);cyp(262,58,1060,104,3)
print('all strokes',time.time()-T0,flush=True)
im=impasto(hg,.085)[...,None];N=(P[...,:3]*im).astype(np.float32);S=(P[...,3:]*im).astype(np.float32);V=(Vw*(1-0)).astype(np.float32)
AMP=G(AMP,.8);PH=ph.astype(np.float32)
np.savez('out/starry.npz',N=N,S=S,V=V,M=AMP.astype(np.float32),P=PH);show(N+S+V,'starry');show(N*.8+S*.2,'starry_b')
if len(sys.argv)<2:
    # small stars between the big ones are left to the eye; everything is one kind of slot: colour that swells and fades as the wind passes
    p=Pack(dict(N=N,S=S,V=V),[(N+S+V,1.),(S,.55),(V,.4)]);sk=AMP>.03;p.wave(sk,AMP,PH,34000,0,.9,1);p.wave(~sk,AMP*0,PH*0,12000,0);p.save('starry')
