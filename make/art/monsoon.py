"""The monsoon window: our own. A wooden window stands open on a courtyard in the rain, with a small oil lamp on the sill. E is the grey rain light, L the lamp."""
from kit import *
r=np.random.default_rng(77);R=lambda a,b:float(r.uniform(a,b));xs=np.arange(W,dtype=np.float32)
six=lambda e,l=None:np.concatenate([e,np.zeros_like(e) if l is None else l],-1);full=lambda c:np.broadcast_to(np.asarray(c,np.float32),(H,W,3))
x0,x1,y0,y1=300,1300,92,770          # the opening
# ---- the garden: wet hills, wall, trees, all dissolving in rain
E=mixc(hexl('#7f929b'),hexl('#a7b4b4'),cl((Y-90)/330))*.72*(.90+.20*noise(320,120,1,4))[...,None];P=six(E).astype(np.float32);hg=np.zeros((H,W));ph=np.zeros((H,W))
def lay(m,c):
    global P
    P=P*(1-m[...,None])+c*m[...,None]
AIR=hexl('#96a5a8')*.66
for i,(yy,a,s,k) in enumerate(((300,60,3,.62),(352,50,5,.44))):
    top=yy-a*(noise(260,900,s,3)[300]-.5)*2-26*(noise(34,900,s+40,4)[300]-.5);lay(sm(Y,top[None]-1.5,top[None]+1.5),six(mixc(mixc(hexl('#22372f'),hexl('#4b6a52'),noise(26,18,s+9,4))*.62,AIR,np.full((H,W),k,np.float32))))
def fronds(pts,seed,dark,light,k):
    """palms"""
    for x,y,h in pts:
        rr=np.random.default_rng(seed+int(x));sg=[(bez((x,y),(x+rr.normal()*h*.05,y-h*.5),(x+rr.normal()*h*.10,y-h),n=14),max(2,h*.030))];tx,ty=sg[0][0][-1];lf=[]
        for i in range(13):
            a=-2.9+2.7*i/12+rr.normal()*.10;L=h*rr.uniform(.34,.46);q=bez((tx,ty),(tx+math.cos(a)*L*.55,ty+math.sin(a)*L*.62-L*.10),(tx+math.cos(a)*L*1.0,ty+math.sin(a)*L*.35+L*.36),n=22)
            for j in range(2,22):
                ux,uy=q[j][0]-q[j-1][0],q[j][1]-q[j-1][1];l=math.hypot(ux,uy)+1e-6;w=L*.25*math.sin(math.pi*(j/22)**.8)+3
                for sd in(-1,1):lf.append(([q[j],(q[j][0]+(-uy/l*sd*.75+ux/l*.55)*w,q[j][1]+(ux/l*sd*.75+uy/l*.55)*w+w*.32)],max(1.1,h*.007)))
            lf.append((q,max(1.3,h*.008)))
        m1=lines(sg,1);m2=lines(lf,1);c=mixc(dark,light,noise(9,7,seed+int(x),3));lay(m1,six(mixc(hexl('#3a3a36')*.5*np.ones((H,W,1)),AIR,np.full((H,W),k,np.float32))));lay(m2,six(mixc(c*.62,AIR,np.full((H,W),k,np.float32))))
fronds([(470,520,300),(600,520,230),(1190,520,330),(1080,520,220)],3,hexl('#1f3a2d'),hexl('#557a52'),.30)
# old tiled house across the yard
def tiles(px,sd,k):
    m=poly(px);tx=noise(30,8,sd,3);u=(X+Y*.12)/13.;v=Y/11.;t=.5+.5*np.sin(u*TAU);w=sm(v-np.floor(v),.62,1.);c=mixc(hexl('#4b2a22'),hexl('#9c5a40'),cl(t*.62+tx*.45-w*.42))*.62;c=mixc(c,hexl('#4c5a3e')*.5,.55*sm(noise(60,24,sd+1,4),.55,.75));lay(m,six(mixc(c,AIR,np.full((H,W),k,np.float32))))
wallc=mixc(hexl('#8d8371'),hexl('#b9ad95'),noise(90,120,14,4))*.50;wallc=wallc*(1-.45*sm(noise(16,240,15,3),.52,.78))[...,None];lay(poly([(690,372),(1010,372),(1010,560),(690,560)]),six(mixc(wallc,AIR,np.full((H,W),.12,np.float32))));lay(poly([(800,428),(866,428),(866,560),(800,560)]),six(full(hexl('#1c2422')*.5)));dw=poly([(930,430),(980,430),(980,494),(930,494)]);lay(dw,six(full(hexl('#2a2c28')*.5),full(c3(.42,.19,.05))));lay(lines([([(955,430),(955,494)],3),([(930,462),(980,462)],3)]),six(full(hexl('#1a1512')*.4)))
tiles([(652,384),(1048,384),(990,300),(712,300)],16,.12);lay(lines([([(652,386),(1048,386)],5)]),six(full(hexl('#2c211c')*.5)))
# the yard: wet stone, running with light
g=sm(Y,545,556);sk=noise(150,14,21,4);wet=cl(.30+.62*sk+.35*np.exp(-((X-870)/170)**2)+.25*(Y-560)/200);c=mixc(hexl('#2a3432'),hexl('#93a2a2'),wet**1.5)*.60;q=(Y-548)/222;persp=1/(q*1.2+.16);jx=np.abs(((X-800)*persp/62.)%1-.5);jy=np.abs((9*np.log(np.maximum(q,.001)*6+1))%1-.5);c*=(1-.36*sm(jx,.47,.5)*sm(q,.02,.2))[...,None]*(1-.40*sm(jy,.44,.5))[...,None];lay(g,six(c,(np.exp(-((X-955)/26)**2)*np.exp(-(Y-556)/90)*.30*(.4+sk))[...,None]*c3(1.,.5,.15)))
for _ in():pass
def leafy(cx,cy,rx,ry,n,seed,dk,lt,size,k=0.):
    rr=np.random.default_rng(seed);A=Image.new('L',(W*2,H*2),0);B=Image.new('L',(W*2,H*2),0);a,b=ImageDraw.Draw(A),ImageDraw.Draw(B)
    for i in range(n):
        u,v=rr.normal()*.42,rr.normal()*.42;x,y=cx+u*rx,cy+v*ry;l=size*rr.uniform(.6,1.4);t=rr.uniform(-.5,1.2)*(1 if rr.random()<.5 else -1)+ (3.14 if rr.random()<.5 else 0);p=[(x,y),(x+math.cos(t)*l*.5-math.sin(t)*l*.24,y+math.sin(t)*l*.5+math.cos(t)*l*.24+l*.05),(x+math.cos(t)*l,y+math.sin(t)*l+l*.2),(x+math.cos(t)*l*.5+math.sin(t)*l*.24,y+math.sin(t)*l*.5-math.cos(t)*l*.24+l*.05)];s=int(np.clip(110-110*v+rr.normal()*36,12,255));a.polygon([(q*2,w*2) for q,w in p],fill=255);b.polygon([(q*2,w*2) for q,w in p],fill=s)
    a=np.asarray(A.resize((W,H),Image.BOX),np.float32)/255;b=np.asarray(B.resize((W,H),Image.BOX),np.float32)/255;v=np.where(a>.02,b/np.maximum(a,.02),0);lay(a,six(mixc(mixc(dk,lt,v)*.62,AIR,np.full((H,W),k,np.float32)),(v**2*np.exp(-np.hypot(X-1010,Y-700)/260)*.10)[...,None]*c3(1.,.55,.18)))
leafy(470,540,150,70,900,41,hexl('#12261f'),hexl('#5c8357'),20,.12);leafy(1180,536,190,74,1100,42,hexl('#12261f'),hexl('#5c8357'),20,.12);leafy(700,556,60,22,260,43,hexl('#17301f'),hexl('#6d9058'),13,.1)
fog=(.34*sm(Y,250,470)*(1-sm(Y,540,640))*(.5+noise(260,60,63,3)))[...,None];P[...,:3]=P[...,:3]*(1-fog)+AIR*fog
# rain blurs what is far away
P=P.astype(np.float32);T=P.copy();ins=(X>x0-6)&(X<x1+6)&(Y>y0-6)&(Y<y1+6);strokes(P,hg,ph,T,1.35+.5*(noise(80,80,61)-.5),9000,24,3.4,62,ins,.09,keep=.34,bris=.5)
# banana leaves, close and shining
def banana(x,y,L,a,w,seed,lt=1.):
    rr=np.random.default_rng(seed);dx,dy=math.cos(a),math.sin(a);mid=bez((x,y),(x+dx*L*.55,y+dy*L*.62),(x+dx*L*1.02,y+dy*L*.70+L*.24),n=60);up,lo=[],[]
    for i,(px,py) in enumerate(mid):
        j=min(58,i);tx,ty=mid[j+1][0]-mid[j][0],mid[j+1][1]-mid[j][1];l=math.hypot(tx,ty);t=i/59;ww=w*math.sin(math.pi*min(1,.06+t*.94)**.72)**.75*(1-.0*t);up.append((px-ty/l*-ww,py+tx/l*-ww));lo.append((px-ty/l*ww*.92,py+tx/l*ww*.92))
    m=poly(up+lo[::-1],2);mp=np.array(mid);b=(slice(max(0,int(mp[:,1].min()-w*1.3)),min(H,int(mp[:,1].max()+w*1.3))),slice(max(0,int(mp[:,0].min()-w*1.3)),min(W,int(mp[:,0].max()+w*1.3))));tr=cKDTree(mp);d,ix=tr.query(np.stack([X[b].ravel(),Y[b].ravel()],1));d=d.reshape(X[b].shape);ix=ix.reshape(d.shape);tx=np.gradient(mp[:,0])[ix];ty=np.gradient(mp[:,1])[ix];sd=np.sign((X[b]-mp[ix,0])*-ty+(Y[b]-mp[ix,1])*tx)
    s=ix/59*L;rib=.5+.5*np.cos((s-d*.55)/7.2*1.);v=np.zeros((H,W),np.float32);v[b]=cl(.36+.24*(-sd)+.22*(rib-.5)+.26*np.exp(-d/ (w*.22))+.35*(noise(40,30,seed+1,3)[b]-.5)+.30*np.exp(-((d-w*.5)/(w*.2))**2)*(sd<0));c=mixc(mixc(hexl('#0f2a1c'),hexl('#3b7043'),sm(v,.1,.55)),hexl('#b9d6a0'),sm(v,.55,1.0)*.85)*.60*lt
    cut=np.zeros((H,W),np.float32)
    seg=[]
    for i in range(7):
        t=rr.uniform(.2,.92);j=int(t*59);tx_,ty_=mid[min(59,j+1)][0]-mid[j-1][0],mid[min(59,j+1)][1]-mid[j-1][1];l=math.hypot(tx_,ty_);q=rr.choice((-1,1));e=up[j] if q<0 else lo[j];seg.append(([(mid[j][0]+(e[0]-mid[j][0])*.35+tx_/l*2,mid[j][1]+(e[1]-mid[j][1])*.35),(e[0]+tx_/l*w*.32,e[1]+ty_/l*w*.32)],rr.uniform(2,5)))
    m=m*(1-.92*lines(seg,1));sh=G(m,9)*.35;P[...,:3]*=(1-sh*(1-m))[...,None];gl=np.exp(-np.hypot(X-1010,Y-705)/230);lay(m,six(c,(gl*(.25+v)**1.6*.34)[...,None]*c3(1.,.62,.20)));lay(lines([(mid,max(2.4,w*.075))]),six(mixc(hexl('#7fa564')*.42,hexl('#dbe8b8')*.6,np.full((H,W),.5,np.float32)),(gl*.16)[...,None]*c3(1.,.6,.2)))
for q in((330,900,640,-1.30,84,51,.55),(470,900,560,-.98,80,53,.66),(300,900,520,-1.02,92,52,.92),(1285,900,560,-1.95,84,54,.58),(1330,900,600,-2.18,86,55,.80),(1250,900,430,-1.72,70,56,1.),(388,900,400,-.72,78,57,1.08)):banana(*q)
# ---- the window: thick wall, teak frame, shutters folded back
OUT=1-sm(X,x0-1,x0+1)*(1-sm(X,x1-1,x1+1))*sm(Y,y0-1,y0+1)*(1-sm(Y,y1-1,y1+1));LX,LY=1010,742
lamp=lambda s,h=1.:np.exp(-np.hypot(X-LX,(Y-LY+44)*h)/s);pl=noise(180,150,71,5,.55);fine=noise(9,9,72,3);w_=mixc(hexl('#4b4038'),hexl('#7d6a56'),pl);w_=mixc(w_,hexl('#3a3d3a'),.6*sm(noise(120,260,73,4),.52,.72));win=np.exp(-np.maximum(0,np.maximum(x0-X,X-x1))/150)*sm(Y,0,700)
lay(OUT,six(w_*(.052+.085*win*(.5+.6*fine))[...,None]*1.25,w_*(lamp(300)*.95*(.6+.7*fine))[...,None]*c3(1.,.56,.22)))
def wood(m,ang,seed,k=1.,lit=1.,base=('#2a1a12','#7a4a2c')):
    u=X*math.cos(ang)+Y*math.sin(ang);v=-X*math.sin(ang)+Y*math.cos(ang);w=noise(420,7,seed,4,.6,x=u%2200,y=v%1300)*.75+.25*noise(900,2.4,seed+1,2,x=u%2200,y=v%1300);c=mixc(hexl(base[0]),hexl(base[1]),sm(w,.25,.78));lay(m,six(c*(.16*k),c*(lamp(250)*1.55*lit+.012)[...,None]*c3(1.,.62,.28)));return m
def bar(a,b,c,d,ang,seed,k=1.,lit=1.):
    m=poly([(a,b),(c,b),(c,d),(a,d)]);sh=G(m,8);P[...]=P*(1-.45*sh*(1-m))[...,None];wood(m,ang,seed,k,lit);e=lines([([(a,d),(a,b),(c,b)],2.2)]);P[...,:3]+=(e*.05)[...,None]*hexl('#aab6b8');e2=lines([([(c,b),(c,d),(a,d)],2.6)]);P[...]=P*(1-.55*e2)[...,None]
def shutter(xa,xb,seed,flip):
    s=1 if flip else -1;ya,yb=y0-26,y1+10;q=lambda x:(26 if (x==xb)==(not flip) else 0);p=[(xa,ya+(-18 if not flip else 6)),(xb,ya+(6 if not flip else -18)),(xb,yb-(6 if not flip else -20)),(xa,yb+(20 if not flip else -6))];m=poly(p);P[...]=P*(1-.5*G(m,12)*(1-m))[...,None];wood(m,1.571,seed,.85,.9)
    for i in range(17):
        y=ya+40+i*((yb-ya-90)/17);wa,wb=xa+20,xb-20;sl=poly([(wa,y),(wb,y),(wb,y+30),(wa,y+30)]);t=cl((Y-y)/30);w=noise(300,5,seed+3+i,3);c=mixc(hexl('#2a1a12'),hexl('#80502f'),w)*(1.15-.95*t)[...,None];lay(sl,six(c*.15,c*(lamp(260)*1.3+.01)[...,None]*c3(1.,.62,.28)))
    e=lines([(p+[p[0]],2.6)]);P[...]=P*(1-.6*e)[...,None]
shutter(56,262,81,False);shutter(1338,1544,82,True)
bar(x0-44,y0-44,x0+4,y1+6,1.571,91);bar(x1-4,y0-44,x1+44,y1+6,1.571,92);bar(x0-62,y0-62,x1+62,y0+6,.0,93,.8,.6);bar(x0+2,y0+178,x1-2,y0+194,0.,94,.75);bar(792,y0+4,808,y0+180,1.571,95,.75)
# sill
sl=poly([(196,y1),(1404,y1),(1480,882),(120,882)]);P=P*(1-.5*G(sl,10)*(1-sl))[...,None];wood(sl,.0,96,1.5,1.2);wt=(sl*sm(noise(130,16,97,4),.50,.66)*np.exp(-(Y-y1)/46));P[...,:3]=P[...,:3]*(1-.5*wt[...,None])+(wt*.30)[...,None]*hexl('#9fb0b2');wood(poly([(120,882),(1480,882),(1480,930),(120,930)]),0.,98,.55,.5);P=P*(1-.7*lines([([(120,882),(1480,882)],3)]))[...,None]
low=sm(Y,929,931);lay(low*OUT,P*np.exp(-(Y-930)/60)[...,None]*.8)
# ---- things on the sill: the lamp, a cup of tea, a book
def shadow(cx,cy,rx,ry,k=.6):P[...]=P*(1-k*np.exp(-((X-cx)/rx)**2-((Y-cy)/ry)**2))[...,None]
def round_(cx,yt,yb,rt,rb,col,seed,spec=.3,belly=0.):
    t=cl((Y-yt)/(yb-yt));rr_=rt+(rb-rt)*t**1.2+belly*np.sin(np.pi*t);u=(X-cx)/rr_;cv=np.sqrt(np.maximum(0,1-u*u))*rr_*.15;m=sm(1-np.abs(u),0,.05)*sm(Y,yt-1+cv*0,yt+1)*(1-sm(Y,yb-1+cv-6,yb+1+cv-6));nx=cl(u,-1,1);l1=np.maximum(0,.25-.75*nx*np.sign(cx-LX+.01))+.15;sky=np.maximum(0,.55-.3*nx)*.4;c=hexl(col)*(.8+.4*noise(20,6,seed))[...,None];lay(m,six(c*(sky*.55)[...,None],c*(l1*np.exp(-abs(cx-LX)/420)*.85+spec*np.exp(-((nx+.35*np.sign(cx-LX+.01))/.16)**2)*.5)[...,None]*c3(1.,.60,.25)))
shadow(LX,838,96,13);shadow(662,842,74,12,.55)
brass='#c08a3a';round_(LX,818,840,30,56,brass,101,.6);round_(LX,776,820,12,13,brass,102,.7,6);round_(LX,752,780,58,18,brass,103,.8);rim=np.exp(-(((X-LX)/60)**2+((Y-753)/9)**2-1)**2/.06);oil=sm(1-np.hypot((X-LX)/57,(Y-753)/8.5),0,.1);lay(oil,six(full(hexl('#3a2a14')*.2),full(c3(.55,.27,.06))));P[...,3:]+=(rim*.35)[...,None]*c3(1.,.6,.2);wk=lines([(bez((LX+34,753),(LX+48,748),(LX+52,738),n=8),5)]);lay(wk,six(full(hexl('#241a14')*.2),full(c3(.35,.12,.03))))
round_(662,786,838,40,27,'#a9563a',104,.25);lay(sm(1-np.hypot((X-662)/40,(Y-787)/8.5),0,.1),six(full(hexl('#5c3320')*.22),full(c3(.16,.065,.018))));pass
# the glow round the flame, kept for the page to move
FX,FY=LX+53,722
P=edge(P*(1+.35*(impasto(hg,.05)-1))[...,None]);E,L=P[...,:3].astype(np.float32),P[...,3:].astype(np.float32);halo=np.exp(-np.hypot(X-FX,Y-FY)/46)*.42+np.exp(-np.hypot(X-FX,Y-FY)/150)*.085;L+=halo[...,None]*c3(1.,.50,.14)
# ---- flame: 40 moments of one small flame
F=40;fy,fx=slice(640,752),slice(FX-34,FX+34);u,v=(X[fy,fx]-FX),(746-Y[fy,fx]);fl=[]
for f in range(F):
    a=TAU*f/F;hh=66+5*math.sin(a*2)+3*math.sin(a*5+1);t=cl(v/hh,0,1.2);sw=(2.6*math.sin(a+1)+1.6*math.sin(a*3))*t**1.6;w=12.5*np.sqrt(np.maximum(t+.05,0))*np.maximum(1-t,0)**.62*1.45+.01;q=np.abs(u-sw)/w;b=np.clip(1.25-q,0,1)*(t<1)*(v>0);co=np.clip(1-np.hypot((u-sw*.6)/7,(v-hh*.36)/(hh*.30)),0,1);fl.append(np.clip(b*.62+co*.6,0,1))
fl=G(np.stack(fl).astype(np.float32),(0,.8,.8));isf=np.zeros((H,W),bool);isf[fy,fx]=fl.max(0)>.02
np.savez('out/monsoon.npz',E=E,L=L,fl=fl,isf=isf);o=E+L*.9;o[fy,fx]+=fl[0][...,None]**1.5*c3(2.2,1.3,.45);show(o,'monsoon')
# ---- rain. Outside only, behind the frame; plus drops from the lintel and rings on the stone
glass=(X>x0+5)&(X<x1-5)&(Y>y0+7)&(Y<y1-1)&~((Y>y0+177)&(Y<y0+195))&~((X>791)&(X<809)&(Y<y0+181));solid=E.mean(-1)+L.mean(-1)
m,A,rk=lanes(((230,.85,15,170,.30,.1),(120,1.15,26,250,.46,.1),(30,1.6,9,226,.75,.1)),48,121,glass&~isf)
g2=(Y>566)&(Y<y1)&(X>x0+4)&(X<x1-4);rr=np.random.default_rng(9);RG=np.zeros((48,H,W),np.float32)
for i in range(120):
    cx=rr.uniform(x0+20,x1-20);cy=568+200*rr.random()**.8;k=(cy-540)/220;t0=rr.integers(0,48);b=(slice(int(cy-14*k-3),min(y1,int(cy+14*k+4))),slice(int(cx-36*k-3),int(cx+36*k+4)))
    if (E[int(cy),int(cx)].mean()<.03):continue
    d=np.hypot((X[b]-cx)/2.7,Y[b]-cy)
    for f in range(15):R0=(f+1)*k*.86;v=np.exp(-((d-R0)/(.55+.5*k))**2)*(1-f/15)*.55;RG[(t0+f)%48][b]=np.maximum(RG[(t0+f)%48][b],v)
ms=G(L.mean(-1),2)<.35
rg=(RG.max(0)>.03)&g2&~isf;both=m|rg;B=np.zeros((both.sum(),48),np.float32);ii=np.zeros((H,W),int);ii[both]=np.arange(both.sum());B[ii[m]]=A;B[ii[rg]]=np.maximum(B[ii[rg]],RG[:,rg].T);rk=np.where(m,rk,.15)
p=Pack(dict(E=E,L=L),[(E+L*.9,1.),(E,.5),(L,.8)]);rest=~both&~isf;p.wave(rest,rest*0.,rest*0.,21000,0);p.loop(both,B,36000,2,'rain',1.,w=.6,base=1.,dims=14,extra=np.round(rk*4)/4*.25,m=rk);p.loop(isf,fl[:,isf[fy,fx]].T,1500,4,'flame',1.,w=1.,base=.3);p.save('monsoon')
