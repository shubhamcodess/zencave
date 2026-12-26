"""Tea hills at first light: our own. Rows of tea bend round soft hills while the night's mist drains out of the valleys. D is the blue before dawn, S the sun."""
from kit import *
r=np.random.default_rng(31);R=lambda a,b:float(r.uniform(a,b));xs=np.arange(W,dtype=np.float32)
SX,SY=1085,300
D=mixc(hexl('#2b3f63'),hexl('#7d8fae'),cl(Y/430)**1.1)*.80;gl=np.exp(-np.hypot((X-SX)/1.5,Y-SY)/170);band=np.exp(-((Y-330)/95)**2)
S=mixc(hexl('#3a5f94')*.5,hexl('#f0b27a'),cl(Y/400)**1.6)*.42+(band*(.35+.65*np.exp(-((X-SX)/620)**2)))[...,None]*c3(.62,.30,.13)*.8+gl[...,None]*c3(1.,.60,.26)*.85
cl_=sm(noise(430,38,1,5,.55),.50,.74)*sm(Y,40,170)*(1-sm(Y,330,400));und=np.exp(-((X-SX)/520)**2);D=mixc(D,hexl('#5e6f93')*.8,cl_*.5);S=S+(cl_*(.25+.95*und))[...,None]*c3(.85,.36,.20)*.55
P=np.concatenate([D,S],-1).astype(np.float32);hg=np.zeros((H,W));ph=np.zeros((H,W));strokes(P,hg,ph,P.copy(),.05*np.sin(X/200)+.10*(noise(300,80,2)-.5),6500,100,10,3,Y<470,.05,keep=.6,bris=.5)
d=np.hypot(X-SX,Y-SY);sun=sm(34-d,-1.2,1.2)[...,None];P[...,3:]=P[...,3:]*(1-sun)+c3(1.9,1.35,.72)*sun;P[...,3:]+=0
FOG=np.zeros((H,W),np.float32);FP=X*TAU/520+noise(300,90,4,3)*9;KIND=np.zeros((H,W),np.int8);TP=np.zeros((H,W),np.float32)
def lay(m,c,fog=None,kind=0):
    global P,FOG,KIND
    P=P*(1-m[...,None])+c*m[...,None]
    if fog is not None:FOG=FOG*(1-m)+fog*m
    KIND=np.where(m>.5,kind,KIND)
six=lambda d,s:np.concatenate([d,s],-1)
# far ranges, one behind another, each washed by more air
for i,(y0,amp,sd,k) in enumerate(((372,74,11,.80),(408,66,12,.62),(446,58,13,.44))):
    top=y0-amp*(noise(430,900,sd,4,.5)[300]-.5)*2-9*(noise(40,900,sd+20,3)[300]-.5);m=sm(Y,top[None]-1,top[None]+1);dd=np.maximum(Y-top[None],0);tx=noise(70,24,sd+30,4);b=P*1.0;base=six(mixc(hexl('#1d2f42'),hexl('#33495a'),tx)*.55,mixc(hexl('#2c3f3c'),hexl('#6a6f52'),tx)*.26+(np.exp(-dd/22)*.10*np.exp(-((X-SX)/700)**2))[...,None]*c3(1,.62,.35));air=six(np.broadcast_to(hexl('#7d8fae')*.62,(H,W,3)),np.broadcast_to(c3(.42,.215,.125),(H,W,3))*(.35+.65*np.exp(-((X-SX)/760)**2))[...,None]);kk=np.clip(k+.25*sm(dd,10,90),0,.96);lay(m,base*(1-kk[...,None])+air*kk[...,None],.35+.5*sm(dd,20,90))
def hill(cx,ty,rx,ry,sp0,sp1,seed,shade,fogk,lit=1.):
    """one round hill. Its tea stands in hedges that follow the shape of the ground; every hedge is a chain of clipped bushes"""
    global P,FOG,KIND,TP
    rr=np.random.default_rng(seed);u=cl((xs-cx)/rx,-1,1);top=ty+ry*(1-np.sqrt(1-u*u))+9*np.sin(xs/140+seed)+16*(noise(260,900,seed,2)[300]-.5);inside=np.abs((xs-cx)/rx)<.995
    m=sm(Y,top[None]-1,top[None]+1)*inside[None];m=np.where(Y>top[None]-sp0*.6,m,0);dd=np.maximum(Y-top[None],0);lane=six(mixc(hexl('#0b1718'),hexl('#1c2f2a'),noise(30,8,seed+1))*.40*shade,mixc(c3(.006,.008,.003),hexl('#5a4a2c')*.22,noise(30,8,seed+2))*lit);lay(m,lane,.05*fogk+0*Y,1)
    leaf=noise(5+sp1*.05,4+sp1*.03,seed+3,3,.65);off=-sp0*.55;k=0;tone=noise(190,120,seed+5,2)
    M=np.zeros((H,W),np.float32);V=np.zeros((H,W),np.float32);RW=np.zeros((H,W),np.float32)
    while off<ry*1.02:
        t=max(0,off/ry);sp=sp0+(sp1-sp0)*t**.85;y0=top+off*(1+.10*np.sin(xs/210+seed*2))+sp*.30*(noise(150,900,seed+60+k,2)[300]-.5)*2;h=sp*.98;x=cx-rx+rr.uniform(0,sp)
        gap=cx+rx*(.13 if cx<SX else -.17)+34*math.sin(off/60+seed)+off*.12*(-1 if cx<SX else 1);gw=3+sp*.33
        while x<cx+rx:
            w=sp*rr.uniform(.62,.95);xi=int(x)
            if 0<=xi<W and inside[xi] and abs(x-gap)>gw:
                hh=h*rr.uniform(.86,1.10);yb=y0[xi]+h;bx=(slice(max(0,int(yb-hh*1.1)),min(H,int(yb)+1)),slice(max(0,int(x-w*1.05)),min(W,int(x+w*1.05)+1)))
                if bx[0].stop>bx[0].start and bx[1].stop>bx[1].start:
                    dx=(X[bx]-x)/w;dy=(yb-Y[bx])/hh;e=np.abs(dx)**2.6+np.maximum(dy-.32,0)**2/.46;n=(leaf[bx]-.5);a=sm(1.02+n*.34-e,0,.10+1.2/w)*(dy>=0)
                    v=cl(.10+.80*cl(dy)**1.5+.13*dx*np.sign(SX-x)+n*.62*(.35+cl(dy))+rr.normal()*.035);V[bx]=V[bx]*(1-a)+v*a;M[bx]=np.maximum(M[bx],a);RW[bx]=np.where(a>.5,k*1.35+x/74,RW[bx])
            x+=w*1.22
        off+=sp;k+=1
    V+=.10*(tone-.5);dc=mixc(mixc(hexl('#0a1a19'),hexl('#22463a'),sm(V,.05,.50)),hexl('#5f8a6c'),sm(V,.50,1.0)*.85)*.62*shade
    fr=np.exp(-dd/(ry*.8));sc=mixc(mixc(c3(.006,.012,.004),hexl('#3f6f2a')*.55,sm(V,.10,.52)),hexl('#c9c765')*.80,sm(V,.52,.92));sc=mixc(sc,hexl('#ffe6a0')*1.05,.55*sm(V,.84,1.08)*fr)*lit*(.40+.70*fr)[...,None]
    TP=np.where(M>.4,RW,TP);lay(M*inside[None],six(dc,sc),.05*fogk+0*Y,1);m=np.maximum(m,M);FOG=FOG*(1-m)+np.maximum(FOG,fogk*(sm(dd,ry*.30,ry*.95)+.05))*m
def trees(pts,k=1.):
    """silver oaks: tall and thin, with light coming through the leaves"""
    global P
    for x,y,h in pts:
        rr=np.random.default_rng(int(x*7+y));Q=3;x0,y0=int(x-h*.42),int(y-h*1.14);ww,hh=int(h*.84),int(h*1.18);A=Image.new('L',(ww*Q,hh*Q),0);B=Image.new('L',(ww*Q,hh*Q),0);da,db=ImageDraw.Draw(A),ImageDraw.Draw(B);T=lambda a,b:((a-x0)*Q,(b-y0)*Q)
        bend=rr.normal()*h*.05;tk=lambda t:(x+bend*t*t,y-h*t);w=max(1.2,h*.020)
        for i in range(24):
            t=i/24;p,q=tk(t),tk((i+1)/24);da.line([T(*p),T(*q)],fill=255,width=max(1,int(w*(1.15-t)*Q)));db.line([T(*p),T(*q)],fill=52,width=max(1,int(w*(1.15-t)*Q)))
        for i in range(17):
            t=.30+.70*(i/17)**.9;p=tk(t);sd=(-1)**i;L=h*rr.uniform(.10,.24)*(1.25-t*.75);e=(p[0]+sd*L,p[1]-L*rr.uniform(.15,.55));da.line([T(*p),T(*e)],fill=255,width=max(1,int(w*.4*Q)));db.line([T(*p),T(*e)],fill=60,width=max(1,int(w*.4*Q)))
            for j in range(int(60+h*1.1)):
                f=rr.uniform(.25,1.12);cx_=p[0]+(e[0]-p[0])*f+rr.normal()*L*.24;cy=p[1]+(e[1]-p[1])*f+rr.normal()*L*.17;s_=max(.7,h*.0058)*rr.uniform(.6,1.4);sh=cl(.34+.20*(cx_-p[0])/L*np.sign(SX-x)-.9*(cy-(p[1]+(e[1]-p[1])*f))/L+rr.normal()*.16);a_=T(cx_-s_*1.5,cy-s_);b_=T(cx_+s_*1.5,cy+s_);da.ellipse([a_,b_],fill=255);db.ellipse([a_,b_],fill=int(30+sh*225))
        a=np.asarray(A.resize((ww,hh),Image.BOX),np.float32)/255;b=np.asarray(B.resize((ww,hh),Image.BOX),np.float32)/255;v=np.where(a>.02,b/np.maximum(a,.02),0);m=np.zeros((H,W),np.float32);l=np.zeros((H,W),np.float32);r0,r1,c0,c1=max(0,y0),min(H,y0+hh),max(0,x0),min(W,x0+ww)
        m[r0:r1,c0:c1]=a[r0-y0:r1-y0,c0-x0:c1-x0];l[r0:r1,c0:c1]=v[r0-y0:r1-y0,c0-x0:c1-x0];lay(m,six(mixc(hexl('#0b1719'),hexl('#3a5a50'),l)*.50,mixc(mixc(c3(.012,.018,.008),hexl('#4d6a2c')*.5,sm(l,.15,.55)),hexl('#e6cf86')*.62,sm(l,.60,1.05)*.8)*k),.07+0*Y,0)
def hut(x,y,k):
    w,h=70*k,30*k;lay(poly([(x,y),(x+w,y),(x+w,y-h),(x,y-h)]),six(np.broadcast_to(hexl('#7f8792')*.35,(H,W,3)),np.broadcast_to(hexl('#d8c3a2')*.34,(H,W,3))));lay(poly([(x-8*k,y-h+3*k),(x+w+8*k,y-h+3*k),(x+w-10*k,y-h-20*k),(x+10*k,y-h-20*k)]),six(np.broadcast_to(hexl('#4a3c3e')*.4,(H,W,3)),mixc(hexl('#6b3a28')*.5,hexl('#c86a42')*.62,sm(X,x-10,x+w))));lay(poly([(x+w*.42,y),(x+w*.58,y),(x+w*.58,y-h*.7),(x+w*.42,y-h*.7)]),six(np.broadcast_to(hexl('#1a1c22')*.3,(H,W,3)),np.broadcast_to(hexl('#2a1c14')*.2,(H,W,3))))
    q=poly([(x+w*.14,y-h*.30),(x+w*.28,y-h*.30),(x+w*.28,y-h*.66),(x+w*.14,y-h*.66)]);lay(q,six(np.broadcast_to(c3(.55,.27,.075),(H,W,3)),np.broadcast_to(c3(.10,.07,.03),(H,W,3))))
hill(300,452,600,190,8,24,41,.95,.62,.95);hill(1340,440,660,210,8,26,42,.95,.70,.95);trees([(210,468,96),(252,474,74),(1180,464,84),(1488,468,108),(1532,478,80)],.75)
hill(820,528,640,220,12,34,43,.88,.86,.95);trees([(640,556,118),(684,556,92),(1040,566,126),(1086,582,96)],.9)
hill(90,572,640,330,17,52,44,.82,.95,.86);hill(1520,580,640,330,17,52,45,.82,.88,.86);trees([(236,600,196),(296,622,150),(1350,626,186),(1412,606,160)],1.)
hut(796,584,1.05)
hill(840,704,800,420,27,74,46,.76,1.05,.40)
hill(40,812,660,420,40,92,47,.68,.90,.12);hill(1590,824,720,420,40,92,48,.68,.80,.12);trees([(1530,868,300)],.9)
# leaves are touched in with short strokes along the rows
T=P.copy().astype(np.float32);P=P.astype(np.float32);k=KIND==1;gy,gx=np.gradient(G(TP,1));an=.15*np.sin(X/120)+.5*(noise(26,18,61)-.5)
strokes(P,hg,ph,T*1.04,an,15000,8,2.2,62,k&(Y>600),.14,keep=.42,bris=.3)
fogst=noise(520,60,64,4);FOG=cl(FOG*(.55+.9*fogst));ray=np.maximum(0,np.sin(np.arctan2(Y-SY,X-SX)*17+1.3))**3*np.exp(-d/620)*(Y>SY)*.055;P[...,3:]+=ray[...,None]*c3(1.,.60,.28)
P=edge(P);D,S=P[...,:3].astype(np.float32),P[...,3:].astype(np.float32);f=(FOG*.72)[...,None];show((D+S*.7)*(1-f)+f*(c3(.055,.085,.135)+c3(.50,.36,.26)*.7),'tea')
p=Pack(dict(D=D,S=S),[(D+S*.8,1.),(S,.6),(D*.6,.5)]);t_=KIND==1
i,n=p.vq(np.concatenate([p.feat[t_],FOG[t_][:,None]*.8,(.42*np.cos(TP[t_]))[:,None],(.42*np.sin(TP[t_]))[:,None]],1),38000,1);a=np.bincount(i,np.cos(TP[t_]),n);b=np.bincount(i,np.sin(TP[t_]),n);p.add(t_,i,n,1,p.mean(i,n,FOG[t_][:,None])[:,0],np.arctan2(b,a)%TAU)
p.wave(~t_,FOG,FP,20000,0,.8,2);p.save('tea')
