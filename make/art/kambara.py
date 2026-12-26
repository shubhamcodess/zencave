"""Our own evening snow, after Utagawa Hiroshige's Kambara (about 1833). Three travellers, a white village, and snow that keeps falling."""
from kit import *
r=np.random.default_rng(8);R=lambda a,b:float(r.uniform(a,b))
# E: the grey light of evening. L: lamplight behind paper windows
E=np.zeros((H,W,3),np.float32);L=np.zeros((H,W,3),np.float32);DEP=np.zeros((H,W),np.float32)
snowc,shade,slate,inkb,trunk=[hexl(h) for h in('#d3dbe4','#5f7590','#53657c','#1b2535','#2b2a2f')]
def lay(m,e,l=None):
    global E,L
    k=m[...,None];E=E*(1-k)+e*k;L=L*(1-k)+(0 if l is None else l*k)
grain=(noise(520,3.4,1,3)-.5)+(noise(200,1.6,2,2)-.5)*.6   # the wood block's grain
t=cl(Y/640);sky=mixc(hexl('#26344a'),hexl('#8c9fb3'),t**1.15)+(sm(1-Y/170,0,1)**1.4)[...,None]*(hexl('#0b1220')-hexl('#26344a'))*.9
E=sky*(1+.16*grain)[...,None]*.80
P=E.astype(np.float32).copy();strokes(P,np.zeros((H,W)),np.zeros((H,W)),E,np.zeros((H,W)),5200,130,12,71,Y<680,.05,keep=.5,bris=.5);E=P;cloud=noise(420,60,3,4);E*=(1+.10*(cloud-.5)*sm(Y,60,300))[...,None]
def mound(ys,seed,a=.0,lit=(-.6,-1.),k=1.,tint=None,tx=1.):
    """a slope under deep snow: smooth, with soft hollows"""
    n=noise(260,90,seed,4,.45)*46+noise(60,26,seed+1,3)*7*tx;h=n;gy,gx=np.gradient(G(h,3));s=cl(.60+(-gx*lit[0]*1.4-gy*lit[1]*1.4)*.9)
    top=ys[None];d=np.maximum(Y-top,0);c=mixc(shade,snowc,s*.75+.28*np.exp(-d/26));c=mixc(c,shade*.75,.45*sm(d,60,420)*(1-s));m=sm(Y,top-1.2,top+1.2);c=c*k;P=c.astype(np.float32).copy();hg=np.zeros((H,W));an=np.arctan(np.gradient(G(ys,6)))[None]*.9+.5*(noise(220,80,seed+2)-.5)
    lo=int(max(0,ys.min()-6));band=(m>.5)&(Y<lo+420);strokes(P,hg,np.zeros((H,W)),c,an,int(band.sum()/210),56,8.,seed+3,band,.06,keep=.75,bris=.6);strokes(P,hg,np.zeros((H,W)),c,an,int(band.sum()/110),34,4.,seed+4,band,.07,keep=.6,bris=.6);return m,P
xs=np.arange(W,dtype=np.float32);nz=lambda s,g=300:(noise(g,900,s,4)[300]-.5)
def pines(ys,n,h0,h1,seed,fog,dark):
    rr=np.random.default_rng(seed);seg=[];cap=[]
    for x in np.sort(rr.random(n)*W):
        b=ys[int(min(W-1,x))]+rr.uniform(-2,9);h=rr.uniform(h0,h1);m=int(max(5,h/5))
        for j in range(m):
            f=(j+rr.uniform(-.35,.35))/m;f=max(.01,f);y=b-h+f*h*.96;w=h*.17*f**.75*rr.uniform(.55,1.35)
            for sd in(-1,1):seg.append(([(x,y),(x+sd*w*.6,y+h*.045),(x+sd*w,y+h*.085)],max(1.,h*.034)));rr.random()<.72 and cap.append(([(x+sd*w*.05,y-h*.006),(x+sd*w*.62,y+h*.034),(x+sd*w*.98,y+h*.072)],max(.7,h*.020)))
    a,b=lines(seg,1),lines(cap,1);c=mixc(np.broadcast_to(dark,(H,W,3)),snowc*.74,b*.85);return np.maximum(a,b),mixc(c,sky*.80,np.full((H,W),fog,np.float32))
# hills, far to near
y1=430+70*np.cos((xs-520)/330)*-1+60*nz(10);m,c=mound(y1,11);lay(m,mixc(c,sky*.92,np.full((H,W),.55,np.float32)))
m,c=pines(y1+2,170,18,40,12,.55,inkb*2);lay(m*.8,c)
y2=520-150*sm(xs,900,1600)+46*np.sin(xs/210+1)+50*nz(13);m,c=mound(y2,14);lay(m,mixc(c,sky*.95,np.full((H,W),.30,np.float32)));m,c=pines(y2+3,120,34,74,15,.32,inkb*1.6);lay(m*.92,c)
y3=600-60*np.exp(-((xs-250)/260)**2)+34*np.sin(xs/170)+30*nz(16);m,c=mound(y3,17);lay(m,mixc(c,sky,np.full((H,W),.14,np.float32)));m,c=pines(y3+4,46,70,128,18,.14,inkb*1.2);lay(m*.96,c)
fog=(.55*np.exp(-((Y-600)/70)**2)*(.4+noise(300,60,19,3)))[...,None];E=E*(1-fog)+sky*1.02*fog
def rows(n,x0,x1,w,h,y):return 0
def house(x,y,w,h,rf,depth,win,seed,near=0.):
    """x,y foot of the long front; a heavy thatched roof under a thick quilt of snow"""
    rr=np.random.default_rng(seed);fr=poly([(x,y),(x+w,y),(x+w,y-h),(x,y-h)]);pl=noise(9,120,seed,3);wall=mixc(hexl('#2c2a2e'),hexl('#6a5f55'),pl)*.8;wall=wall*(1-.62*sm(y-h+h*.45-Y,-h*.30,h*.30))[...,None];lay(fr,wall)
    posts=lines([([(x+w*k,y),(x+w*k,y-h)],max(1.5,w*.012)) for k in(.01,.25,.5,.75,.99)]+[([(x,y-h*.42),(x+w,y-h*.42)],max(1.2,h*.03))]);lay(posts*fr,np.broadcast_to(hexl('#151518'),(H,W,3)))
    for a,b in win:
        q=poly([(x+w*a,y-h*.12),(x+w*b,y-h*.12),(x+w*b,y-h*.66),(x+w*a,y-h*.66)]);n=max(2,int((b-a)*w/(h*.16)));bars=lines([([(x+w*(a+(b-a)*i/n),y-h*.12),(x+w*(a+(b-a)*i/n),y-h*.66)],max(1,h*.012)) for i in range(n+1)]+[([(x+w*a,y-h*(.12+.18*i)),(x+w*b,y-h*(.12+.18*i))],max(1,h*.012)) for i in range(4)])
        g=np.exp(-((X-x-w*(a+b)/2)/(w*(b-a)*.5))**2-((Y-y+h*.36)/(h*.34))**2);lay(q,np.broadcast_to(hexl('#7d8088')*.62,(H,W,3)),(1-.72*bars)[...,None]*c3(1.,.56,.20)*(.38+.55*g)[...,None]);WIN.append((x+w*(a+b)/2,y-h*.3,w*(b-a),h))
    e=w*.09;X0,X1=x-e,x+w+e;yl=y-h*.86;tl,tr=x+w*.13,x+w*.87;yt=y-h-rf
    und=poly([(X0,yl+h*.10),(X1,yl+h*.10),(X1-e*.4,yl-h*.06),(X0+e*.4,yl-h*.06)]);lay(und,np.broadcast_to(hexl('#1c1a1b'),(H,W,3))*(.7+.8*noise(5,30,seed+3,2))[...,None])
    pts=[(X0-3,yl)]+bez((X0-3,yl),(X0+w*.06,yl-rf*.42),(tl,yt+rf*.18),(tl+w*.03,yt),n=16)+[(tl+w*.03+(tr-tl-w*.06)*i/12,yt-rf*.045*math.sin(i/12*math.pi)+R(-1.4,1.4)*rf*.012) for i in range(13)]+bez((tr-w*.03,yt),(tr,yt+rf*.18),(X1-w*.06,yl-rf*.42),(X1+3,yl),n=16)+[(X1+3-(X1-X0+6)*i/18,yl+h*.045*(1+.7*math.sin(i*1.7+seed))) for i in range(19)]
    m=poly(pts,3,.5);dd=np.zeros((H,W),np.float32);u=(X-x-w/2)/(w/2);v=(Y-yt)/(yl-yt+1);s=cl(.78-.34*u*(1)-.10*v+.30*(noise(40,18,seed+5,3)-.5)-.30*sm(v,.82,1.04));c=mixc(shade*.82,snowc,s);lay(m,c)
WIN=[]
# the village, going up the slope on the left and closing the view on the right
gl_=lambda x:690-120*sm(-x,-700,0)+40*math.sin(x/200.)*0
house(1010,640,190,46,58,0,((.55,.72),),21);house(620,648,170,42,52,0,((.2,.36),),22);house(820,662,210,52,66,0,((.12,.27),(.62,.84)),23)
y4=690+10*np.sin(xs/140)-26*sm(xs,1150,1600)+18*nz(24);m,c=mound(y4,25);lay(m,c)
house(1215,722,330,84,116,0,((.10,.26),(.55,.73)),26);house(330,728,300,78,108,0,((.52,.70),),27)
y5=764-26*np.exp(-((xs-1500)/240)**2)+14*np.sin(xs/190+2)+16*nz(28);m,c=mound(y5,29);lay(m,c)
# trees heavy with snow
def tree(x,y,h,seed,w0):
    rr=np.random.default_rng(seed);seg=[];cap=[]
    def br(x,y,a,l,w,n):
        X_,Y_=x+l*math.cos(a),y+l*math.sin(a);mx,my=(x+X_)/2+rr.normal()*l*.09,(y+Y_)/2+rr.normal()*l*.06;p=bez((x,y),(mx,my),(X_,Y_),n=7);seg.append((p,w));
        if abs(math.cos(a))>.18 and w<w0*.8:cap.append(([(q[0],q[1]-w*.62-1.1) for q in p],max(1.6,w*.75+1.4)))
        if n:
            for s_ in ((-1,1) if rr.random()<.75 else (-1,.15,1)):br(X_,Y_,a+s_*rr.uniform(.26,.62)+(-.10 if a<-1.57 else .10)*0,l*rr.uniform(.66,.84),w*.64,n-1)
    br(x,y,-1.57+rr.uniform(-.1,.1),h*.27,w0,6);a,b=lines(seg,1),lines(cap,1);lay(a,mixc(trunk*1.0,trunk*2.4,noise(6,30,seed,3)));lay(b,np.broadcast_to(snowc,(H,W,3))*(.80+.2*noise(20,20,seed+1))[...,None])
tree(230,792,420,31,17);tree(1448,770,470,33,19);tree(700,742,180,35,7)
house(-170,858,430,118,168,0,((.60,.78),),36,1)
y6=846-64*sm(-xs,-420,0)+16*np.sin(xs/230+.6)-60*sm(xs,1050,1600)+12*nz(37);m,c=mound(y6,38,tx=1.3);lay(m,c)
for x,q in((1330,26),(1392,20),(1290,15),(560,14)): # a fence and stones asleep under snow
    pass
fen=[];fc=[]
for i in range(15):
    x=1130+i*35;y=y6[min(W-1,x)]+6;fen.append(([(x,y+6),(x+2,y-34-4*math.sin(i*2))],5));fc.append(([(x-4,y-37-4*math.sin(i*2)),(x+7,y-37-4*math.sin(i*2))],7))
fen+=[([(1120,y6[1120]-10),(1599,y6[1599]-8)],3.4),([(1120,y6[1120]-24),(1599,y6[1599]-22)],3.4)];lay(lines(fen,1),np.broadcast_to(trunk*1.5,(H,W,3)));lay(lines(fc+[([(1120,y6[1120]-26.5),(1599,y6[1599]-24.5)],2.6)],1),np.broadcast_to(snowc*.95,(H,W,3)))
y7=930-34*sm(xs,900,1600)-26*sm(-xs,-500,0)+10*np.sin(xs/160)+10*nz(39)
# the three travellers
def person(x,y,h,kind,lean,seed):
    p=lambda u,v:(x+u*h+lean*v*h,y-v*h);dk=np.broadcast_to(hexl('#1d2330'),(H,W,3))
    legs=lines([(bez(p(-.05,.40),p(-.10,.20),p(-.15,.0)),h*.052),(bez(p(.05,.40),p(.12,.22),p(.10,.02)),h*.052),([p(-.15,0),p(-.22,-.005)],h*.045),([p(.10,.02),p(.03,.0)],h*.045)]);lay(legs,dk*1.3)
    if kind=='straw':
        m=poly([p(-.10,.80),p(.10,.80),p(.20,.55),p(.25,.30),p(.12,.26),p(0,.29),p(-.13,.25),p(-.25,.31),p(-.21,.56)],3,.6);k=noise(3,26,seed,2);lay(m,mixc(hexl('#2b2419'),hexl('#8d7a53'),cl(k*.75+.35*sm(X-x,h*.22,-h*.2)))*.62);s=lines([(bez(p(-.21,.56),p(-.17,.72),p(-.08,.81)),h*.045),(bez(p(-.08,.81),p(.04,.86),p(.12,.77)),h*.05)]);lay(s,np.broadcast_to(snowc*.95,(H,W,3)))
        hat=poly(bez(p(-.19,.83),p(-.04,1.03),p(.02,1.03),p(.19,.83))+bez(p(.19,.83),p(0,.79),p(-.19,.83)),3,.5);lay(hat,mixc(snowc*.70,snowc,sm(p(0,.96)[1]-Y,-h*.12,h*.02)))
        st=lines([([p(.24,.70),p(.30,.0)],h*.018)]);lay(st,dk)
    else:
        col=hexl('#1d2f50' if kind=='umb' else '#4a2a36');m=poly([p(-.10,.78),p(.09,.78),p(.17,.52),p(.15,.30),p(-.16,.30),p(-.18,.54)],3,.6);lay(m,mixc(col*.30,col*1.05,cl(noise(9,40,seed,3)*.7+.45*sm(X-x,h*.18,-h*.16))));hd=sm(1-np.hypot(X-p(0,.86)[0],Y-p(0,.86)[1])/(h*.068),0,.12);lay(hd,np.broadcast_to(hexl('#6d574b')*.45,(H,W,3)))
        if kind=='umb':
            lay(lines([([p(.05,.62),p(-.03,1.02)],h*.016)]),dk);ub=poly([p(-.44,.84)]+bez(p(-.44,.84),p(-.32,1.12),p(.20,1.17),p(.38,.87),n=26)+[p(.38-.82*i/9,.855-.03*abs(math.sin(i*math.pi*.999))) for i in range(10)],3,.5);u=(X-p(-.03,1)[0])/(h*.41);rib=.5+.5*np.cos(np.arcsin(cl(u,-.99,.99))*9);lay(ub,mixc(hexl('#3a3c40'),hexl('#8b8576'),.35+.4*rib)*.85)
            sn=poly(bez(p(-.41,.90),p(-.28,1.16),p(.16,1.21),p(.35,.93),n=26)+bez(p(.35,.93),p(.16,1.07),p(-.22,1.03),p(-.41,.90),n=26),3,.8);lay(sn,np.broadcast_to(snowc*.97,(H,W,3)))
        else:
            hat=poly(bez(p(-.17,.90),p(-.05,1.06),p(.03,1.06),p(.17,.90))+bez(p(.17,.90),p(0,.86),p(-.17,.90)),3,.5);lay(hat,np.broadcast_to(snowc*.95,(H,W,3)));bn=poly([p(-.26,.80),p(-.10,.80),p(-.08,.52),p(-.25,.50)],2,.8);lay(bn,np.broadcast_to(hexl('#3f4b45'),(H,W,3)));lay(lines([([p(-.26,.815),p(-.10,.815)],h*.04)]),np.broadcast_to(snowc*.95,(H,W,3)))
m,c=mound(y7,40,tx=1.5);lay(m,c)
for x,y,h,k,ln,sd in((648,936,124,'umb',-.12,51),(872,944,118,'straw',-.16,52),(985,936,114,'pack',-.13,53)):
    sh=np.exp(-((X-x+6)/(h*.42))**2-((Y-y-2)/(h*.05))**2)*.45;E*=(1-sh)[...,None];person(x,y,h,k,ln,sd)
fp=[]  # their footprints
for i in range(26):
    for x0,s_ in((690,1),(905,1),(1035,1)):x=x0+i*23+R(-3,3);y=y7[min(W-1,int(x))]+10+(i%2)*7+i*.2;fp.append((x,y)) if x<1590 else None
fm=np.zeros((H,W),np.float32)
for x,y in fp:a,b=int(max(0,y-9)),int(max(0,x-14));fm[a:a+18,b:b+28]=np.maximum(fm[a:a+18,b:b+28],np.exp(-((X[a:a+18,b:b+28]-x)/6.5)**2-((Y[a:a+18,b:b+28]-y)/2.6)**2))
E=E*(1-.42*fm)[...,None]
y8=985-30*sm(xs,1000,1600)+8*np.sin(xs/120);m,c=mound(y8,41,tx=2);lay(m,c*1.04)
# light from the windows on the snow in front
SN=sm(E.mean(-1),.10,.42)
for x,y,w,h in WIN:
    d=np.exp(-((X-x)/(w*.9+h*.5))**2-((Y-y-h*.72)/(h*.50))**2)*.20+np.exp(-np.hypot(X-x,Y-y)/(h*1.5))*.055;L+=(d*(.25+SN))[...,None]*c3(1.,.50,.17)
E=kuw(E,3,.25);
E=E*(1+.045*grain)[...,None]
E=edge(E);L=edge(L);np.savez('out/kambara.npz',E=E.astype(np.float32),L=L.astype(np.float32));show(E*.62+L,'kambara')
m,A,rk=lanes(((92,1.7,1.7,112,.34,3.),(66,2.7,2.7,176,.52,6.),(26,4.2,4.2,268,.60,10.)),64,81)
p=Pack(dict(E=E,L=L),[(E*.6+L,1.),(E*.5,.5),(E*.12+L*1.3,.8)]);rest=~m;p.wave(rest,m*0.,m*0.,16000,0);p.loop(m,A,44000,2,'snow',1.,w=.55,base=1.,dims=12,extra=np.round(rk*4)/4*.25,m=rk);p.save('kambara')
