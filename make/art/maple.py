"""The maple and the raked garden: our own. White gravel combed round a few old stones, a mossy bank, and a red maple letting go of its leaves.
D is the even light of the sky, S the sun coming low through the tree."""
from kit import *
r=np.random.default_rng(77);R=lambda a,b:float(r.uniform(a,b));full=lambda c:np.broadcast_to(np.asarray(c,np.float32),(H,W,3));xs=np.arange(W,dtype=np.float32)
HZ=330;GB=452                                                    # eye level, and where gravel meets the wall
D=np.zeros((H,W,3),np.float32);S=np.zeros((H,W,3),np.float32);M_=np.zeros((H,W),np.float32);PH=np.zeros((H,W),np.float32)
def lay(m,d,s,wav=None):
    global D,S,M_
    k=m[...,None];D=D*(1-k)+d*k;S=S*(1-k)+s*k;M_=M_*(1-m)+(0 if wav is None else wav*m)
n1=noise(420,150,1,5)
D[:]=mixc(hexl('#a9bfca'),hexl('#e4e0cf'),cl(Y/420))*.62;S[:]=(np.exp(-np.hypot((X-330)/520,(Y-150)/300)**2)*.55)[...,None]*c3(1.,.80,.50)
# ---- trees behind the wall: soft, one behind the other
def crowns(n,y0,y1,rad,cols,sun,seed,air,x0=0,x1=W,leaf=5.):
    rr=np.random.default_rng(seed);A=Image.new('RGB',(W,H),0);B=Image.new('L',(W,H),0);C=Image.new('L',(W,H),0);a,b,cc=[ImageDraw.Draw(q) for q in(A,B,C)]
    for i in range(n):
        x,yb=rr.uniform(x0,x1),rr.uniform(y0,y1);R0=rad*rr.uniform(.7,1.3);c=np.array([int(cols[rr.integers(len(cols))][q:q+2],16) for q in(1,3,5)],float)
        for j in range(int(R0*R0/ (leaf*leaf)*2.2)):
            t=rr.random()*TAU;q=rr.random()**.5*(1+.15*math.sin(3*t+i)+.1*math.sin(5*t));px,py=x+q*R0*math.cos(t),yb+q*R0*.72*math.sin(t);l=rr.uniform(.6,1.4)*leaf;up=-q*math.sin(t);sh=.55+.35*up+rr.normal()*.12
            e=[px-l,py-l*.62,px+l,py+l*.62];a.ellipse(e,fill=tuple(int(np.clip(v*np.clip(sh,.2,1.15),0,255)) for v in c));b.ellipse(e,fill=255);cc.ellipse(e,fill=int(np.clip(70+170*up*1.+rr.normal()*40,0,255)))
    m=G(np.asarray(B,np.float32)/255,.8);c=dec(np.asarray(A.filter(__import__('PIL.ImageFilter',fromlist=['x']).GaussianBlur(.7)),np.float32)/255);u=np.asarray(C,np.float32)/255;back=hexl('#c9cfc4')*.62
    lay(m,c*.62*(1-air)+back*air*.8,(c*(u**1.4*sun)[...,None])*c3(1.6,1.15,.6)+(air*.12)*c3(1.,.75,.45)*np.exp(-((X-330)/620)**2)[...,None],.25*u)
crowns(34,210,330,120,['#6f8478','#7d8f78','#8a8a6a','#5c7468'],.35,3,.52,leaf=7);crowns(20,250,350,92,['#3f5a4a','#4a6448','#2f4a42'],.35,4,.26,leaf=6)
crowns(9,250,340,90,['#c98a34','#d8a040','#b8742c'],.62,5,.22,260,900,6);crowns(7,290,360,74,['#a8482a','#c0602c','#8a3a28'],.55,6,.16,0,1600,5.5);crowns(16,330,390,52,['#2c4638','#38543c','#20382f'],.40,7,.08,leaf=4.5)
P=np.concatenate([D,S],-1).astype(np.float32);z0=np.zeros((H,W));strokes(P,z0.copy(),z0.copy(),P.copy(),.5*(noise(120,90,8)-.5)*6,9000,16,4,9,Y<430,.06,keep=.45,bris=.4);D,S=P[...,:3].copy(),P[...,3:].copy()
# ---- the old wall: plaster over earth, a coping of tiles
wt,wb=332,GB+4
tx=noise(160,60,11,5);st=noise(24,120,12,4);plaster=mixc(hexl('#a89c86'),hexl('#e0d8c6'),tx*.8+.2*noise(9,9,13,2));plaster=mixc(plaster,hexl('#7a6a54'),.55*sm(st,.52,.74)*sm(Y,wt+30,wb)+.35*sm(Y,wb-26,wb))
wm=sm(Y,wt-1,wt+1)*(1-sm(Y,wb-1,wb+1));shd=noise(70,34,14,4);lay(wm,plaster*.42*(.55+.45*sm(Y,wt+10,wt+36))[...,None],plaster*(.10+.30*sm(shd,.52,.64))[...,None]*c3(1.,.76,.46)*(sm(Y,wt+22,wt+34))[...,None],.55*sm(shd,.44,.6))
for x in range(-20,W+80,212):m=poly([(x,wt+18),(x+15,wt+18),(x+15,wb),(x,wb)]);lay(m,hexl('#4a3a2c')*.42*(.6+.6*noise(4,90,15,2))[...,None],full(c3(.05,.028,.012)))
u=(X%19)/19;row=lambda y0,h,k:(sm(Y,y0-.8,y0+.8)*(1-sm(Y,y0+h-.8,y0+h+.8)),k)
for y0,h,k in((302,17,.8),(317,16,1.)):
    m,k=row(y0,h,k);c=np.sqrt(cl(1-((u-.5)/.42)**2));t=mixc(hexl('#23292e'),hexl('#6a747a'),c)*(.40*k);lay(m,t*(.6+.6*noise(40,8,16,3))[...,None],(c**3*(.35+.65*cl(1-(Y-y0)/h)))[...,None]*c3(.20,.15,.09)*(noise(130,40,17,3)*1.4)[...,None])
m,_=row(296,8,1);lay(m,hexl('#2a3034')*.44*(1.2-.7*cl((Y-296)/8))[...,None],full(c3(.16,.12,.07))*cl(1-(Y-296)/4)[...,None]);m,_=row(332,9,1);lay(m,full(hexl('#141517')*.35),full(c3(.004,.003,.002)))
for x in np.arange(9.5,W,19):m=np.exp(-(((X[318:340]-x)**2+(Y[318:340]-330)**2)/22.)**2);q=np.zeros((H,W),np.float32);q[318:340]=m;D=D*(1-q[...,None])+(hexl('#4a5258')*.40)*q[...,None];S=S*(1-q[...,None])+c3(.05,.04,.02)*q[...,None]
# ---- gravel. gx,gz are places on the ground
dd=np.maximum(Y-HZ,20.);gz=560/dd;gx=(X-800)/dd;scr=lambda wx,wz:(800+wx*560/wz,HZ+560/wz)           # wz .84 (near) .. 4.6 (wall)
ISL=[(-1.02,2.60,.60,.34),(.42,1.92,.36,.22),(-.40,1.33,.17,.11),(1.62,2.55,1.02,.62)]                # x, z, half width, half depth of the islands
wob=(noise(260,90,21,3)-.5)
df=np.full((H,W),9.,np.float32)
for x,z,a,b in ISL:q=np.hypot((gx-x)/a,(gz-z)/b);df=np.minimum(df,(q-1)*min(a,b)*(1.25))
ring=.135;near=df<ring*3.02;f_z=1/.052;phase=np.where(near,df/.045,gz/.045+wob*.35)
gyp,gxp=np.gradient(phase);fr=np.hypot(gyp,gxp);vis=cl(1.25-fr*2.1);sl=np.cos(phase*TAU);dirv=(gyp*.75-gxp*.55)/np.maximum(fr,1e-4);sp=noise(2.2,1.6,22,2)-.5;sp2=noise(5.,3.,23,2)-.5
base=mixc(hexl('#b9b4a8'),hexl('#e6e1d4'),noise(300,60,24,4));g=(1+.30*sl*dirv*vis+(sp*.9+sp2*.4)*np.minimum(1,dd/260)*.55)
gm=sm(Y,GB-1,GB+2);dap=noise(90,34,25,4);under=np.exp(-(((gx-1.0)/1.25)**2+((gz-1.9)/1.1)**2));leafsh=sm(dap+.10*(noise(24,9,26,3)-.5),.47,.58);sun=(1-under*.92*(1-leafsh))*(.55+.45*sm(noise(420,110,27,3),.36,.60))
lay(gm,base*.46*g[...,None],base*(sun*.62*(1+.75*sl*dirv*vis+sp*.8))[...,None]*c3(1.,.76,.46),.85*under*sm(np.abs(np.gradient(leafsh)[1])+np.abs(np.gradient(leafsh)[0]),.004,.05)+.12*under)
P=np.concatenate([D,S],-1).astype(np.float32);strokes(P,z0.copy(),z0.copy(),P.copy(),.02+0*X,7000,34,4,28,Y>GB+6,.03,keep=.22,bris=.7);D,S=P[...,:3].copy(),P[...,3:].copy()
def shadow(x,z,a,b,k=.8):
    q=np.hypot((gx-x-.10*a-.05)/(a*1.12),(gz-z+.16*b+.05)/(b*1.25));m=(1-sm(q,.80,1.16))*k*gm;global D,S;S*=(1-m)[...,None];D*=(1-.42*m)[...,None]
# ---- moss, then stones standing in it
MOS=np.zeros((H,W),np.float32)
def moss(x,z,a,b,h,seed):
    global MOS
    shadow(x,z,a,b,.75);cx,by=scr(x,z);px=a*560/z;q=(gx-x)/a;e=noise(40,14,seed,4)-.5
    for i,(t,k) in enumerate(((0,1),)):
        _,yb=scr(0,max(.5,z-b));_,yt=scr(0,z+b);mid=(yb+yt)/2;ry=(yb-yt)/2;vv=(Y-mid)/ry;top=mid-(ry+h)*np.sqrt(cl(1-q*q));bot=mid+ry*np.sqrt(cl(1-q*q));m=sm(Y,top-1+e*9,top+1.5+e*9)*(1-sm(Y,bot-1+e*5,bot+1.5+e*5))*(np.abs(q)<1);m=G(m,.6)
        hgt=noise(22,12,seed+1,4)*.6+noise(6,4,seed+2,3)*.4;gy_,gx_=np.gradient(G(hgt,1.2));sh=cl(.55-gy_*5.-gx_*3.5);v=cl((Y-top)/(bot-top+1));c=mixc(hexl('#22371d'),hexl('#7f9a3c'),cl(sh*.75+.35*(1-v)-.12));lt=sm(noise(60,26,seed+3,3),.44,.60)*cl(1.15-v*1.1)
        lay(m,c*.40*(1-.45*v**2)[...,None],c*(sh*lt*1.15)[...,None]*c3(1.25,.95,.40),.35*lt);MOS=np.maximum(MOS*(1-m),m)
def stone(x,z,w,h,seed,col='#6d6f6b',lean=0.,flat=.55):
    """an old stone: a lump with split faces, lichen on the top, moss climbing its foot"""
    rr=np.random.default_rng(seed);cx,by=scr(x,z);k=560/z;w*=k;h*=k;b=(slice(max(0,int(by-h*1.25)),min(H,int(by+h*.2))),slice(max(0,int(cx-w*.8)),min(W,int(cx+w*.8))));shadow(x,z,w/k*.55,w/k*.34,.9)
    x_,y_=(X[b]-cx-lean*(by-Y[b]))/(w*.5),(by-Y[b])/h;nx_=noise(60,60,seed,4)[b]-.5;ny_=noise(34,34,seed+1,4)[b]-.5;px=x_+nx_*.55+ny_*.18;rim=np.full(px.shape,9.);n=np.zeros(px.shape+(3,));fac=[]
    for i in range(9):
        a=math.pi*(i+.5+rr.uniform(-.3,.3))/9;fac.append((math.cos(a),math.sin(a),rr.uniform(.78,1.)))
    d=np.max([px*c+(y_*2-.55+ny_*.3)*s_*.72+(1-t) for c,s_,t in fac],0);m=(1-sm(d,.96,1.0))*(y_>-.06);m=G(m,.6)
    # faces towards us: a few planes, whichever sticks out furthest
    pl=[(rr.uniform(-.9,.9),rr.uniform(-.5,.9),rr.uniform(.0,.35)) for _ in range(7)];hh=np.min([1-.55*(a*px+c*(y_*2-.9))**1*1.-e for a,c,e in pl],0)+.10*noise(16,16,seed+2,4)[b];gy_,gx_=np.gradient(G(hh,1.)*min(w,h)*.6);nn=np.stack([-gx_,-gy_,np.full_like(gx_,.55)],-1);nn/=np.linalg.norm(nn,axis=-1,keepdims=True);rnd=cl(d)**4;lit=cl(nn@np.array((-.62,-.62,.30)))*(1-.2*rnd)+.45*rnd*cl(-px*.4+.4)*(y_>.45)
    t=noise(12,12,seed+3,4)[b];li=sm(noise(14,10,seed+4,4)[b],.55,.68)*sm(y_,.35,.9);c=mixc(hexl(col)*.38,hexl(col)*1.05,t);c=mixc(c,hexl('#b9bda6'),li*.55);ms=sm(.30-y_+.5*(noise(20,20,seed+5,3)[b]-.5),0,.16);c=mixc(c,mixc(hexl('#24361c'),hexl('#6f8a38'),t),ms);ao=cl(.35+y_*1.6);bnd=1-.16*sm(noise(90,7,seed+6,3)[b],.55,.62)
    dm=np.zeros((H,W),np.float32);dm[b]=m;dd_=np.zeros((H,W,3),np.float32);ss=dd_.copy();sk=.45+.55*cl(-nn[...,1]*.9+.35);dd_[b]=c*(.40*sk*ao*bnd)[...,None];ss[b]=c*(lit*.95*ao*sm(noise(50,36,seed+7,3)[b],.34,.52))[...,None]*c3(1.15,.86,.52);lay(dm,dd_,ss,.12)
moss(1.62,2.55,1.02,.62,26,40);moss(-1.02,2.60,.60,.34,18,50)
stone(-1.28,2.62,.44,.50,61,'#74746e',-.05);stone(-.88,2.56,.36,.26,62,'#686b68',.1);stone(-1.02,2.42,.20,.13,63,'#7d7a70')
stone(1.02,2.62,.40,.34,64,'#6f706a',.06);stone(2.20,2.75,.55,.50,68,'#6a6c69',-.05)
moss(.42,1.92,.36,.22,14,55);stone(.36,1.95,.36,.40,65,'#777770',.08);stone(.60,1.86,.26,.15,66,'#66696a');stone(-.40,1.33,.30,.15,67,'#73736e',0.)
# ---- the lantern, on the bank at the left
def lantern(x,z,h):
    cx,by=scr(x,z);k=h*560/z;q=lambda a,b_:(cx+a*k,by-b_*k);t=noise(8,8,71,4);t2=noise(26,40,72,3)
    def part(pts,l,seed=0,dark=0.):
        m=poly(pts,3,.4);x0,x1=min(p[0] for p in pts),max(p[0] for p in pts);u=cl((X-x0)/(x1-x0+1));c=mixc(hexl('#4a4c4a'),hexl('#9a9a90'),t*.7+.3*t2);c=mixc(c,hexl('#6a7a48'),.4*sm(t2,.52,.7));side=.35+.65*cl(1.15-u*1.1);lay(m,c*(.42*(.55+.45*side)*(1-dark))[...,None],c*(l*side**2*.8)[...,None]*c3(1.1,.84,.5)*(1-dark));return m
    part([q(-.17,0),q(.17,0),q(.15,.07),q(-.15,.07)],.5);part([q(-.075,.07),q(.075,.07),q(.06,.42),q(-.06,.42)],.7);part([q(-.14,.42),q(.14,.42),q(.17,.49),q(-.17,.49)],.8);part([q(-.115,.49),q(.115,.49),q(.105,.70),q(-.105,.70)],.7)
    m=poly([q(-.055,.525),q(.055,.525),q(.055,.665),q(-.055,.665)],3,.4);lay(m,hexl('#1a1712')*.4*(1+0*Y[...,None]),(m*(.55+.45*cl((by-.52*k-Y)/(.12*k))))[...,None]*c3(1.,.52,.16)*.62)
    for a in(-.018,.018):part([q(a-.005,.525),q(a+.005,.525),q(a+.005,.665),q(a-.005,.665)],.1,dark=.6)
    part(bez(q(-.29,.735),q(-.20,.74),q(-.09,.80),q(-.055,.885),n=9)+bez(q(.055,.885),q(.09,.80),q(.20,.74),q(.29,.735),n=9)+[q(.25,.69),q(-.25,.69)],1.);part(bez(q(-.05,.88),q(-.085,.94),q(-.02,.96),q(0,1.03),n=8)+bez(q(0,1.03),q(.02,.96),q(.085,.94),q(.05,.88),n=8),1.)
shadow(-.60,2.70,.10,.07,.9);lantern(-.60,2.72,.86)
# ---- the maple
rr=np.random.default_rng(91);BR=[];TIP=[]
def limb(x,y,a,l,w,n,sweep=0.):
    p=[(x,y)];m=9
    for i in range(m):a+=rr.normal()*.10+sweep/m;x+=l/m*math.cos(a);y+=l/m*math.sin(a);p.append((x,y))
    BR.append((p,w,n))
    if n<=2:
        for q in p[2:]:TIP.append((q[0],q[1],n))
    if n:
        k=3 if rr.random()<.6 else 2
        for j in range(k):
            q=p[int(m*(1 if j==0 else rr.uniform(.45,.95)))];s_=(-1 if j%2 else 1)*rr.uniform(.25,.75);b=a+s_;b=b*.86+(math.pi if math.cos(b)<0 else 0)*.14 if n<5 else b;limb(q[0],q[1],b,l*rr.uniform(.62,.84),w*(.70 if j==0 else .52),n-1,rr.uniform(-.25,.25))
tx0,ty0=scr(1.50,2.42);limb(tx0,ty0,-1.95,165,58,6,.10);limb(tx0-40,ty0-128,-2.75,210,32,5,.10);limb(tx0-30,ty0-135,-.70,180,30,5,.05);limb(tx0-60,ty0-190,-2.45,190,24,5,-.1)
print('limbs',len(BR),len(TIP),round(time.time()-T0),flush=True)
def leafpts(x,y,s,a,sq):
    """a maple leaf, seven fingers"""
    o=[]
    for i,(b,l) in enumerate(((-2.5,.42),(-1.75,.72),(-.95,.94),(0,1.08),(.95,.94),(1.75,.72),(2.5,.42))):
        for db,q in((-.28,.40),(0,1.),(.28,.40)) if 0<i<6 else ((0,1.),):t=b+db;u,v=l*q*s*math.sin(t),-l*q*s*math.cos(t)*sq;o.append((x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)))
    return o
REDS=['#7c1712','#a01f14','#c23018','#d8481c','#e8702a','#f0a03c','#b8261a','#8c1a1c'];Q=2
def leaves(pts,s0,s1,seed,shade,glowk,cover):
    """a layer of leaves: colour in even light, and how much sun comes through each"""
    rg=np.random.default_rng(seed);A=Image.new('RGB',(W*Q,H*Q),0);B=Image.new('L',(W*Q,H*Q),0);C=Image.new('L',(W*Q,H*Q),0);a,b,c=[ImageDraw.Draw(q) for q in(A,B,C)];gl=noise(110,70,seed,3)
    for q_ in pts:
        x,y=q_[:2];hi=q_[2] if len(q_)>2 else 1.
        if not(-20<x<W+20 and -20<y<H+20):continue
        s=rg.uniform(s0,s1);g_=gl[int(np.clip(y,0,H-1)),int(np.clip(x,0,W-1))];warm=np.clip(rg.normal()*.9+ (g_-.45)*9+2.4+(x<900)*.6,0,5.99);col=np.array([int(REDS[int(warm)][q:q+2],16) for q in(1,3,5)],float)*rg.uniform(.75,1.1)*shade*(.55+.5*hi);p=[(u*Q,v*Q) for u,v in leafpts(x,y,s,rg.normal()*.5+math.pi*.9+rg.uniform(-.5,.5),rg.uniform(.45,1.))]
        a.polygon(p,fill=tuple(int(min(255,v)) for v in col));b.polygon(p,fill=255);c.polygon(p,fill=int(np.clip(((g_-.36)*650*rg.uniform(.3,1.2)+20)*hi**1.5,0,255)))
    f=lambda i:np.asarray(i.resize((W,H),Image.BOX),np.float32)/255;m=f(B);k=np.maximum(m,.02)[...,None];col=dec(cl(f(A)/k));t=cl(f(C)/k[...,0]);lay(m,col*.50,col*(t*glowk)[...,None]*c3(1.55,1.05,.55),(.30+.5*t))
def pads(tips,n,sp,seed,sy=.42):
    rg=np.random.default_rng(seed);o=[]
    for x,y,lv in tips:
        for _ in range(n):o.append((x+rg.normal()*sp,y+rg.normal()*sp*sy-4))
    o.sort(key=lambda q:q[1]+rg.normal()*30);return o
def layers(tips,gap,rx,ry,n,seed):
    """a maple holds its leaves in flat shelves, light on top and dark beneath"""
    rg=np.random.default_rng(seed);T_=list(tips);rg.shuffle(T_);C=[]
    for t in T_:
        if all(abs(t[0]-c[0])/gap+abs(t[1]-c[1])/(gap*.42)>1 for c in C):C.append(t)
    o=[]
    for x,y,_ in sorted(C,key=lambda c:c[1]+rg.normal()*40):
        a,b=rx*rg.uniform(.7,1.25),ry*rg.uniform(.7,1.3);tl=rg.normal()*.10
        q=[]
        for _ in range(int(n*a/rx)):
            u=np.clip(rg.normal()*.46,-1.15,1.15);v=rg.random();dy=(1-min(1,u*u))*(v*1.25-.25)+rg.normal()*.10;q.append((x+u*a,y-dy*b+u*a*tl+abs(u)**2*b*.35,float(np.clip(.18+.95*v,0,1.15))))
        q.sort(key=lambda k:k[2]);o+=q
    return o
def wood(level):
    global D,S
    for p,w,n in BR:
        if not level(n):continue
        w1=w*.72;L=len(p);left,right=[],[]
        for i,(x,y) in enumerate(p):x0,y0=p[max(0,i-1)];x1,y1=p[min(L-1,i+1)];l=math.hypot(x1-x0,y1-y0)+1e-6;ww=(w+(w1-w)*i/(L-1))*.5+.35;nx,ny=-(y1-y0)/l,(x1-x0)/l;left.append((x+nx*ww,y+ny*ww));right.append((x-nx*ww,y-ny*ww))
        q=left+right[::-1]
        x0,x1,y0,y1=[int(f(v)) for f,v in((min,[a for a,_ in q]),(max,[a for a,_ in q]),(min,[a for _,a in q]),(max,[a for _,a in q]))]
        if x1<0 or x0>W or y1<0 or y0>H:continue
        m=poly(q,3)
        if w>9:
            i2=lines([([( (a[0]*.75+b[0]*.25),(a[1]*.75+b[1]*.25)) for a,b in zip(*( (left,right) if left[0][0]<right[0][0] else (right,left)))],max(1.5,w*.20))]);i2=G(i2,w*.06)*m
        else:i2=0*m
        k=m[...,None];D=D*(1-k)+(BK*k);S=S*(1-k)+(i2*.40*DAP)[...,None]*c3(.62,.44,.24)
bark=noise(5,26,95,4);DAP=sm(noise(40,34,96,3),.40,.58);BK=mixc(hexl('#1c1716'),hexl('#5a4c44'),bark)*.36+.0;BK=mixc(BK,hexl('#5f7040')*.34,.5*sm(noise(30,40,97,3),.55,.7))
big=[t for t in TIP];rg=np.random.default_rng(5);sel=lambda f,k:[t for t in big if f(t) and rg.random()<k]
top=[t for t in big if t[1]<ty0-150];leaves(layers(top,62,92,34,130,101),4.5,7.5,102,.60,.55,1);wood(lambda n:n<=2);leaves(layers(top,92,96,34,150,103),5.5,9,104,.82,.85,1);wood(lambda n:n>2);leaves(layers(top,128,92,33,150,105),7,11.5,106,1.0,1.2,1);print('leaves',round(time.time()-T0),flush=True)
# a bough close to us, across the top left
BR.clear();TIP.clear();rr=np.random.default_rng(17);limb(-30,64,.10,190,13,4,.05);limb(-20,-20,.55,150,9,3,-.1);TIP[:]=[t for t in TIP if t[1]<250];BR[:]=[b for b in BR if b[0][-1][1]<255];wood(lambda n:True);leaves(layers(TIP,70,74,30,46,107),11,18,108,.95,1.3,1)
# fallen leaves on gravel, moss and wall top
def fallen(n,cx,cz,sx,sz,seed):
    o=[]
    for _ in range(n):
        x,z=cx+rg.normal()*sx,cz+rg.normal()*sz
        if .86<z<4.4:o.append((*scr(x,z),z))
    rgg=np.random.default_rng(seed);A=Image.new('RGB',(W*Q,H*Q),0);B=Image.new('L',(W*Q,H*Q),0);a,b=ImageDraw.Draw(A),ImageDraw.Draw(B)
    for x,y,z in sorted(o,key=lambda q:q[1]):
        s=11.5/z*rgg.uniform(.8,1.25);col=np.array([int(REDS[int(rgg.integers(0,6))][q:q+2],16) for q in(1,3,5)],float)*rgg.uniform(.75,1.1);p=[(u*Q,(y+(v-y)*.42)*Q) for u,v in leafpts(x,y,s,rgg.random()*TAU,1.)];sh=[(u+1.6*Q/z,v+2.2*Q/z) for u,v in p];b.polygon(sh,fill=150);a.polygon(sh,fill=(30,18,16));b.polygon(p,fill=255);a.polygon(p,fill=tuple(int(min(255,v)) for v in col))
    f=lambda i:np.asarray(i.resize((W,H),Image.BOX),np.float32)/255;m=f(B);c=dec(cl(f(A)/np.maximum(m,.02)[...,None]));lay(m,c*.46,c*(.22+.62*sm(dap,.42,.6))[...,None]*c3(1.35,.95,.55),.25*under)
fallen(420,1.35,2.35,.62,.42,111);fallen(150,.5,1.75,.75,.42,112);fallen(46,-.35,1.55,.75,.45,113);print('fallen',round(time.time()-T0),flush=True)
# shafts of sun, barely there
ang=(X*.50+Y*.86);sh=sm(noise(1400,60,121,3,x=X*.86-Y*.5,y=ang),.50,.72)*np.exp(-((X-620)/420)**2)*sm(Y,60,260)*(1-sm(Y,560,820));S+=(sh*.045)[...,None]*c3(1.,.78,.48);M_=np.maximum(M_,sh*.18)
P=edge(np.concatenate([D,S],-1).astype(np.float32));K_=kuw(P,2,.55);P=np.where((Y<GB)[...,None],K_,P);D,S=np.maximum(P[...,:3],0),np.maximum(P[...,3:],0);PH=(noise(70,46,122,4)*16+X*.010).astype(np.float32)
# ---- leaves that are always on their way down. Each lane is one wandering path; in one loop every leaf moves on to where the next one was
F=64;rl=np.random.default_rng(131);NL=15;STEP=8;own=np.full((H,W),-1,np.int32);LV=np.zeros((F,H,W),np.float32);RK=np.zeros((H,W),np.float32);HU=np.zeros((H,W),np.float32)
for li in range(NL):
    x0=(li+rl.random())/NL*(W-60)+120;sz=rl.uniform(6.5,12.5);dy0=rl.uniform(170,215);pz=rl.random(6)*TAU;q0=rl.random();rk,hu=((li*7)%NL+.5)/NL,rl.random();tmp=np.zeros((F,H,W),np.float32)
    path=lambda t:(x0-52*t+58*math.sin(TAU*t*.62+pz[0])+22*math.sin(TAU*t*1.45+pz[1]),-60+dy0*t+30*math.sin(TAU*t*1.1+pz[2]))
    for f in range(F):
        for i in range(STEP):
            t=i+q0+f/F;x,y=path(t)
            if not(-30<x<W+30 and -30<y<H+30):continue
            al=TAU*(t*.55)+pz[3]+.9*math.sin(TAU*t*.62+pz[0]);fl=.24+.76*abs(math.cos(TAU*t*.9+pz[4]));b=(slice(max(0,int(y-18)),min(H,int(y+19))),slice(max(0,int(x-18)),min(W,int(x+19))));dx,dy_=X[b]-x,Y[b]-y
            if dx.size==0:continue
            u=(dx*math.cos(al)+dy_*math.sin(al))/sz;v=(-dx*math.sin(al)+dy_*math.cos(al))/(sz*fl);th=np.arctan2(u,-v);rad=np.hypot(u,v);edge_=.40+.62*np.abs(np.cos(th*2.5+0*u))**1.6*(.55+.45*(np.cos(th)*.5+.5));tmp[f][b]=np.maximum(tmp[f][b],1-sm(rad,edge_-.16,edge_+.10))
    m=tmp.max(0)>.03;free=m&(own<0);own[free]=li;LV[:,free]=tmp[:,free];RK[free]=rk;HU[free]=hu*TAU
lm=own>=0;A=LV[:,lm].T;print('falling',lm.mean(),round(time.time()-T0),flush=True)
o=D*.85+S*.95;v=(LV[5])[...,None];show(o*(1-v)+v*c3(.40,.055,.018),'maple')
if len(sys.argv)<2:
    p=Pack(dict(D=D,S=S),[(D+S*.9,1.),(S,.6),(D*1.2,.5)]);w_=(M_>.05)&~lm;p.wave(w_,M_,PH,25500,1,1.4,1);re=~lm&~w_;p.wave(re,M_*0,PH*0,20500,0);p.loop(lm,A,18500,2,'fall',1.,w=.62,base=1.15,dims=26,extra=RK*3,m=RK,ph=HU);p.save('maple')
