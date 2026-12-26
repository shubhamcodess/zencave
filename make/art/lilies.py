"""Our own water lilies, after Claude Monet (1906 and later). The pond holds the sky; pads and flowers lie on it. M is the morning, A the evening."""
from kit import *
r=np.random.default_rng(12);R=lambda a,b:float(r.uniform(a,b));T_=lambda a,b:np.concatenate([a,b],-1)
# ---- what the water reflects: a bright gap of sky between dark willows
n1,n2,n3=noise(420,300,1,4),noise(170,240,2,4),noise(60,170,3,3);cx=840+150*np.sin(Y/330+.5);gap=np.exp(-((X-cx)/(330+150*Y/H))**2)*(.55+.75*n1)+.30*sm(Y,620,1000)*(.6+.6*n2);gap+=.34*np.exp(-((X-1420)/120)**2-((Y-700)/300)**2)
cloud=sm(n2+.35*n1,.52,.80)
hx=lambda *a:[hexl(h) for h in a]
wd,wg,bl,lav,pk,wh=hx('#17302f','#33584a','#4f7f9c','#93a9cf','#d9aebd','#e9e4e6')
M=mixc(wd,wg,sm(n3,.35,.75));M=mixc(M,hexl('#2a4a66'),.5*sm(n2,.5,.8));M=mixc(M,bl,sm(gap,.12,.42));M=mixc(M,lav,sm(gap,.40,.80));M=mixc(M,pk,.85*cloud*sm(gap,.42,.85));M=mixc(M,wh,.55*sm(cloud*gap,.62,1.05))
wd,wg,bl,lav,pk,wh=hx('#1a1a2c','#3b3a3c','#7a4a6c','#d0726a','#f0a35c','#ffe0a4')
A=mixc(wd,wg,sm(n3,.35,.75));A=mixc(A,hexl('#33254a'),.5*sm(n2,.5,.8));A=mixc(A,bl,sm(gap,.12,.42));A=mixc(A,lav,sm(gap,.40,.80));A=mixc(A,pk,.85*cloud*sm(gap,.42,.85));A=mixc(A,wh,.55*sm(cloud*gap,.62,1.05))
M*=.62;A*=.66
P=T_(M,A).astype(np.float32);hg=np.zeros((H,W));ph=np.zeros((H,W));T=P.copy();PHI=(Y/27+noise(260,120,5,3)*9+X/210)
up=1.57+.22*np.sin(X/70+Y/140)+.5*(noise(160,200,6)-.5);flat=.10*np.sin(X/130+Y/60)+.16*(noise(120,60,7)-.5)
strokes(P,hg,ph,T,up,6500,86,10,21,None,.13,lam=1e9,ph=PHI,bris=.6);strokes(P,hg,ph,T,up,11000,58,5.4,22,gap<.5,.18,lam=1e9,ph=PHI,bris=.6)
strokes(P,hg,ph,T,flat,9000,54,5.2,23,None,.13,lam=1e9,ph=PHI,bris=.5);strokes(P,hg,ph,T*1.10,flat,12000,34,3.0,24,None,.17,lam=1e9,ph=PHI,bris=.5)
AMP=np.full((H,W),.20,np.float32)
# ---- pads: rafts of them, small and flat far away, big and round near us
pads=[];rafts=[(250,165,300,34,26),(980,120,260,26,20),(1400,205,260,38,22),(560,300,210,34,16),(1120,360,300,46,20),(170,440,250,54,17),(1500,500,190,56,13),(700,560,280,56,15),(330,735,300,72,14),(1220,760,330,80,16),(840,905,280,60,9),(60,930,160,60,6),(1560,945,140,50,5)]
for cx_,cy,sx,sy,n in rafts:
    for i in range(n):
        x,y=cx_+r.normal()*sx*.42,cy+r.normal()*sy*.5
        if y<30 or y>1010:continue
        k=(.16+.84*(y/H)**1.15);pads.append((x,y,R(62,104)*k,R(0,TAU),R(0,1)))
pads.sort(key=lambda q:q[1]);FL=[]
def comp(m,c6,amp=None,ph0=None):
    global P,AMP,ph
    P=P*(1-m[...,None])+c6*m[...,None]
    if amp is not None:AMP=AMP*(1-m)+amp*m;ph=np.where(m>.5,ph0,ph)
def box(x,y,a,b):return slice(max(0,int(y-b)),min(H,int(y+b)+1)),slice(max(0,int(x-a)),min(W,int(x+a)+1))
g1,g2,g3=noise(22,10,31,3),noise(70,26,32,3),noise(7,5,33,2)
for i,(x,y,w,a0,q) in enumerate(pads):
    asp=.30+.16*(y/H);h=w*asp;s=box(x,y,w*1.25,h*1.5)
    if s[0].stop<=s[0].start or s[1].stop<=s[1].start:continue
    dx,dy=(X[s]-x)/w,(Y[s]-y)/h;rd=np.hypot(dx,dy)*(1+.05*np.sin(np.arctan2(dy,dx)*3+a0));th=np.arctan2(dy,dx);cut=np.abs(np.angle(np.exp(1j*(th-a0))));no=sm(cut-.20*(1-rd*.4),0,.10)
    sh=sm(1.10-np.hypot((X[s]-x-w*.03)/w,(Y[s]-y-h*.22)/h),0,.22)*.55;P[s]=P[s]*(1-sh[...,None]);e=1/w;m=sm(1-rd,0,2.6*e+.01)*no
    vein=.5+.5*np.cos((th-a0)*11);lt=cl(.50+.34*(-dy)*.7+.30*(g2[s]-.5)*2+.16*(g1[s]-.5)*2+.10*vein*rd+.10*(q-.5));red=sm(q,.72,.95)*.7
    m0,m1,m2=hx('#24483c','#5f9068','#bcd3a8');a0_,a1,a2=hx('#2b2c2e','#7a7046','#f0bc78');cM=mixc(mixc(m0,m1,sm(lt,.18,.62)),m2,sm(lt,.66,1.02)*.85);cA=mixc(mixc(a0_,a1,sm(lt,.18,.62)),a2,sm(lt,.62,1.0)*.9);cM=cM*(1-red)+hexl('#8a5a58')*red*(.6+.8*lt[...,None]);cA=cA*(1-red)+hexl('#9a4a44')*red*(.6+.8*lt[...,None])
    rim=np.exp(-((rd-.955)/.045)**2)*sm(-dy+.35,0,.8);cM=cM*.60+rim[...,None]*hexl('#dfe7d0')*.34;cA=cA*.60+rim[...,None]*hexl('#ffd9a0')*.42
    P[s]=P[s]*(1-m[...,None])+T_(cM,cA)*m[...,None];AMP[s]=AMP[s]*(1-m)+.035*m
    if q<.20 and y>70 or (q<.32 and 120<y<620):FL.append((x+w*R(-.25,.25),y-h*R(.1,.5),w*R(.40,.52),R(0,1)))
# paint over it with short flat strokes so pads and water belong together
pm=AMP<.12;T=P.copy();el=.10*np.sin(X/50)+.25*(noise(60,24,34)-.5)
strokes(P,hg,ph*0,T,el,15000,20,3.0,41,pm,.10,lam=1e9,ph=PHI,bris=.4,keep=.62);strokes(P,hg,ph*0,T*1.12,el,9000,13,1.9,42,pm,.16,lam=1e9,ph=PHI,bris=.4,keep=.7)
print('pads',len(pads),len(FL),time.time()-T0,flush=True)
# ---- flowers
B=P[...,:3].copy();RK=np.zeros((H,W),np.float32);BM=np.zeros((H,W),np.float32);FL.sort(key=lambda q:q[1])
ranks=r.permutation(len(FL))/max(1,len(FL)-1)
def petal(x,y,l,w,a,col,sd):
    c,s_=math.cos(a),math.sin(a);p=[(x+u*c-v*s_,y+u*s_+v*c) for u,v in bez((0,0),(l*.35,-w),(l*.85,-w*.75),(l,0),n=12)+bez((l,0),(l*.85,w*.75),(l*.35,w),(0,0),n=12)];return p
for i,(x,y,w,q) in enumerate(FL):
    k=box(x,y,w*1.5,w*1.7);rk=.04+.92*ranks[i];pk=q>.42;ca,cb=(hexl('#fff4ee'),hexl('#e59ab4')) if pk else (hexl('#fffdf2'),hexl('#cfd8e6'))
    if q>.88:ca,cb=hexl('#fff2b4'),hexl('#e8b85a')
    S=4;x0,y0=k[1].start,k[0].start;ww,hh=k[1].stop-x0,k[0].stop-y0
    if ww<3 or hh<3:continue
    wt=sm(AMP[k],.08,.16);ds=np.exp(-((X[k]-x-w*.1)/(w*.62))**2-((Y[k]-y-w*.10)/(w*.20))**2)*.5*(1-wt);B[k]*=(1-ds)[...,None];rf=np.exp(-((X[k]-x)/(w*.55))**2-((Y[k]-y-w*.62)/(w*.36))**2)*.40*wt;B[k]=B[k]*(1-rf[...,None])+(ca*.5+cb*.5)*.40*rf[...,None];tot=np.where(rf+ds>.05,rf+ds,0)
    for ring,(n,l,wd_,sq,br) in enumerate(((9,1.,.27,.42,.62),(8,.80,.25,.62,.84),(6,.55,.20,.86,1.05))):
        for j in range(n):
            a=(j+.5*(ring%2)+.2*math.sin(i+j))/n*TAU;dx,dy=math.cos(a)*w*l,math.sin(a)*w*l*sq*.62-w*(.10+.17*ring);L=math.hypot(dx,dy)
            pts=petal(x,y,L,w*wd_*(.65+.35*abs(math.sin(a))),math.atan2(dy,dx),0,0);im=Image.new('L',(ww*S,hh*S),0);ImageDraw.Draw(im).polygon([((u-x0)*S,(v-y0)*S) for u,v in pts],fill=255);m=np.asarray(im.resize((ww,hh),Image.BOX),np.float32)/255
            t=cl(((X[k]-x)*dx+(Y[k]-y)*dy)/(L*L));c=mixc(cb*.72,ca,sm(t,.15,.95))*(br*(.80+.24*(-math.sin(a))))*.86;B[k]=B[k]*(1-m[...,None])+c*m[...,None];tot=np.maximum(tot,m)
    g=np.exp(-((X[k]-x)/(w*.15))**2-((Y[k]-y+w*.26)/(w*.10))**2);B[k]=B[k]*(1-g[...,None]*.9)+hexl('#ffcf4a')*.95*g[...,None]*.9;u=tot>.04;RK[k][u]=rk;BM[k]=np.maximum(BM[k],tot)
im=(1+.55*(impasto(hg,.06)-1))[...,None];P=edge(P*im);M,A=P[...,:3].astype(np.float32),P[...,3:].astype(np.float32);B=edge(B*(.5+.5*im)).astype(np.float32)
fl=BM>.04;AMP=G(AMP,.6);show(np.where(fl[...,None],B,M),'lilies');show(np.where(fl[...,None],B*c3(1.1,.72,.52),A),'lilies_b')
B[~fl]=0;p=Pack(dict(M=M,A=A,B=B),[(M,1.),(A,.8),(B,.8)]);w_=(AMP>.10)&~fl;p.wave(w_,AMP,PHI,30000,0,1.6,1);p.wave(~w_&~fl,AMP*0,PHI*0,15000,0)
i,n=p.vq(np.concatenate([p.feat[fl],RK[fl][:,None]*1.5],1),9000,2);p.add(fl,i,n,3,m=p.mean(i,n,RK[fl][:,None])[:,0]);p.save('lilies')
