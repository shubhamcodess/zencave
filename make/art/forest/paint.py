import numpy as np, math, random
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, uniform_filter as U, map_coordinates, zoom
W,H=1600,1000; S=2; FX,FY=812,700
R=random.Random(7); N=np.random.default_rng(7)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def noise(sx,sy,seed,oct=4,gain=.5):
    r=np.random.default_rng(seed);out=np.zeros((H,W),np.float32);a=1;t=0
    for o in range(oct):
        gx,gy=max(1.2,sx/2**o),max(1.2,sy/2**o)
        g=r.random((int(H/gy)+4,int(W/gx)+4)).astype(np.float32)
        out+=a*map_coordinates(g,[Y/gy+1,X/gx+1],order=3 if o<2 else 1,mode='nearest');t+=a;a*=gain
    return np.clip(out/t,0,1)
cl=lambda v,a=0.,b=1.:np.clip(v,a,b)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
c3=lambda *c:np.array(c,np.float32)
def new():
    im=[Image.new('L',(W*S,H*S),0) for _ in range(2)];return im,[ImageDraw.Draw(i) for i in im]
def down(im): return [np.asarray(i.resize((W,H),Image.BOX),np.float32)/255 for i in im]
def fin(im):
    m,s=down(im);return m,np.where(m>.01,s/np.maximum(m,.01),0)
COV=np.zeros((H,W),np.float32)
def over(m,A2,F2):
    global A,F,COV
    COV=COV*(1-m)+m
    m=m[...,None];A=A*(1-m)+A2*m;F=F*(1-m)+F2*m
WARM=c3(1.,.42,.13)
def fall(r,p=1.): 
    d=np.hypot(X-FX,(Y-FY+25)*1.15);return (1/(1+(d/r)**2))**p
# ---- sky
v=Y/620
A=(c3(.0035,.0085,.024)*(1-cl(v))[...,None]+c3(.020,.056,.085)*cl(v)[...,None]**1.4)
band=np.exp(-(((X-800)*.62+(Y-190)*1.0)/190)**2)
n1=noise(260,150,1,6,.55);n2=noise(120,90,2,6,.6)
mw=band*sm(n1,.35,.75)*(1-.25*sm(n2,.5,.8))*(1-sm(Y,330,560))
A=A+mw[...,None]*c3(.017,.024,.042)+(band*sm(n2,.3,.8)*(1-sm(Y,300,560)))[...,None]*c3(.004,.005,.011)
A=A+np.exp(-((X-800)/420)**2-((Y-590)/170)**2)[...,None]*c3(.022,.046,.052)
F=np.zeros((H,W,3),np.float32)
skyA=A.copy()
occ=np.zeros((H,W),np.float32) # what hides the stars
# ---- conifers
def branch(d,x0,y0,L,side,droop,base,ln,step=3.2):
    n=max(3,int(L/step));px,py=x0,y0;v0=base
    for i in range(1,n+1):
        s=i/n;x=x0+side*L*s;y=y0-L*.10*math.sin(s*2.2)+L*droop*s*s
        w=max(1,int((1-s)*L*.02+1));c=int(min(255,v0*.55+30*s))
        d[0].line((px,py,x,y),fill=255,width=w);d[1].line((px,py,x,y),fill=c,width=w)
        k=ln*(1.05-.65*s)
        for q in range(3):
            a=R.uniform(-.1,1.25) if q else R.uniform(-.7,.2)
            l=k*R.uniform(.5,1.15)*(1 if q else .5);ex=x+side*math.cos(a)*l*.75;ey=y+math.sin(a)*l
            c=int(max(8,min(255,v0*(.75 if q else 1.15)+R.uniform(-22,34)+45*s)))
            ww=2 if l>9 else 1
            d[0].line((x,y,ex,ey),fill=255,width=ww);d[1].line((x,y,ex,ey),fill=c,width=ww)
        px,py=x,y
def fir(d,x,base,h,wide=.2):
    x*=S;base*=S;h*=S;lean=R.uniform(-.012,.012)*h
    tw=h*.013
    d[0].polygon([(x-tw,base),(x+tw,base),(x+lean,base-h)],fill=255);d[1].polygon([(x-tw,base),(x+tw,base),(x+lean,base-h)],fill=60)
    f=.012
    while f<.95:
        yy=base-h+f*h;xx=x+lean*(1-f);L0=h*wide*(f**.78)*(1-.35*max(0,f-.8)/.2)
        for side in(-1,1,R.choice((-1,1))):
            L=L0*R.uniform(.55,1.18)
            if L<2:continue
            branch(d,xx,yy+R.uniform(-.006,.006)*h,L,side,R.uniform(.22,.5),R.uniform(70,170),max(4,h*.027*R.uniform(.8,1.25)),max(3.,h*.0036))
        f+=.007+.009*R.random()+3/h
def layer(trees,col,fire,rad,fogc,foga,fogy,fogh,seed,wide=.225):
    global A,F,occ
    im,d=new()
    for x,b,h in trees:fir(d,x,b,h,wide)
    m,s=fin(im);occ=np.maximum(occ,m)
    tx=.45+1.0*s
    A2=c3(*col)*tx[...,None]+c3(.010,.022,.030)*(s**3*cl(1-Y/700)*.35)[...,None]
    F2=(fire*fall(rad,1.15)*(s*1.45)**2)[...,None]*WARM*c3(.62,1.25,.55)
    over(m,A2,F2)
    fog=foga*np.exp(-((Y-fogy)/fogh)**2)*(.35+1.1*noise(420,70,seed,4))*(Y<fogy+fogh*2)
    fog=cl(fog)[...,None];A=A*(1-fog)+c3(*fogc)*fog;F=F*(1-fog*.7)+fog*fall(230)[...,None]*WARM*.05
hs=lambda x:.62+.62*min(1,abs(x-800)/640)
def row(n,b,h0,h1,gap=0,j=8):
    t=[]
    for i in range(n):
        x=(i+R.random())/n*(W+160)-80
        if abs(x-800)<gap*R.uniform(.8,1.15):continue
        t.append((x,b+R.uniform(-j,j),R.uniform(h0,h1)*hs(x)))
    return sorted(t,key=lambda q:q[1])
# misty hills
for k,(yy,amp,col) in enumerate([(430,70,(.0185,.050,.074)),(490,60,(.0165,.044,.064))]):
    r=np.random.default_rng(50+k).random(30);xs=np.linspace(0,W,30);prof=yy-amp*np.interp(np.arange(W),np.linspace(0,W,1600),G(np.interp(np.arange(W),xs,r),45))*1.6-30*np.cos((np.arange(W)-800)/330)
    prof+=G(N.random(W),1.2)*9
    m=cl(Y-prof[None]);occ=np.maximum(occ,m);over(m,np.broadcast_to(c3(*col),A.shape)*(.8+.5*noise(60,40,60+k))[...,None],0*F)
    fog=(.55*sm(Y,yy,yy+140))[...,None];A=A*(1-fog)+c3(.034,.078,.100)*fog
layer(row(120,598,85,150),(.0175,.041,.056),.012,150,(.036,.080,.100),.55,592,62,11)
layer(row(74,608,150,250,60),(.0105,.026,.037),.03,170,(.031,.070,.088),.55,600,58,12)
layer(row(46,622,250,390,215),(.0055,.0145,.0215),.085,190,(.026,.060,.074),.42,612,50,13)
layer(row(26,640,430,600,400,12),(.0026,.0072,.0110),.20,215,(.020,.046,.056),.26,628,46,14,.19)
# ---- ground
gy=612+10*np.sin(X/210)+14*(noise(180,400,21)-.5)
gm=sm(Y,gy-3,gy+5)
per=cl((Y-600)/400,0.02,1)
gd=np.hypot((X-FX),(Y-FY-6)*2.7)
glow=1/(1+(gd/112)**2)**1.35
tx=noise(34,9,22,5,.6)
dirt=cl(np.exp(-(gd/170)**2)*1.25*(.6+.8*noise(50,16,23)))
gA=c3(.0050,.0125,.0125)*(.5+1.1*tx)[...,None]*(1+.9*np.exp(-((Y-630)/40)**2))[...,None]
over(gm,gA,(glow*(.35+1.1*tx)*.42)[...,None]*WARM*c3(1,.95,.7))
im,d=new()
M=64000
ys=np.sort(612+N.random(M)**.85*330);xs=N.random(M)*W
for x,y in zip(xs,ys):
    p=(y-598)/400;dd=math.hypot(x-FX,(y-FY-6)*2.7)
    k=.35+.65*min(1,max(0,(dd-60)/170))
    l=(5+58*p)*R.uniform(.35,1.1)*k;b=R.uniform(-.45,.45)*l
    if dd<95 and R.random()<.8:continue
    c=int(R.uniform(25,150)+70*R.random()**4);x*=S;y*=S;l*=S*.8;b*=S
    w=max(1,int(4.2*p*k+.6));p0=(x,y);p1=(x+b*.35,y-l*.6);p2=(x+b,y-l)
    for dr,cc,c2 in((d[0],255,255),(d[1],int(c*.55),min(255,c+20))):
        dr.line((p0,p1),fill=cc,width=w);dr.line((p1,p2),fill=c2,width=max(1,w-1))
m,s=fin(im);m*=sm(Y,604,616)
gg=.12+1.7*s
over(m*(1-.35*dirt),c3(.0052,.0150,.0140)*gg[...,None]*(1+1.0*np.exp(-((Y-628)/34)**2))[...,None],(glow*gg**1.25*.62)[...,None]*WARM*c3(.95,1.12,.5))
# soft drifting ground mist, still part
fg=(.30*np.exp(-((Y-618)/34)**2)*noise(380,50,31,4))[...,None];A=A*(1-fg)+c3(.030,.064,.076)*fg
# ---- tents
def poly(pts):
    i=Image.new('L',(W*S,H*S),0);ImageDraw.Draw(i).polygon([(x*S,y*S) for x,y in pts],fill=255);return np.asarray(i.resize((W,H),Image.BOX),np.float32)/255
def curve(a,b,sag,n=16):
    return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+sag*4*t*(1-t)) for t in np.linspace(0,1,n)]
def lines(segs,w):
    i=Image.new('L',(W*S,H*S),0);dr=ImageDraw.Draw(i)
    for s in segs:dr.line([(x*S,y*S) for x,y in s],fill=255,width=w,joint='curve')
    return np.asarray(i.resize((W,H),Image.BOX),np.float32)/255
def tent(ox,oy,k,flip,cloth,lan):
    global A,F
    q=lambda x,y:(ox+flip*x*k,oy+y*k)
    a,l,r,ab,bb=q(0,-140),q(-78,8),q(80,0),q(-168,-128),q(-262,-22)
    # contact shadow
    sh=G(poly([q(-290,-14),q(-80,24),q(95,14),q(60,-14)]),7);A*=(1-.6*sh)[...,None];F*=(1-.75*sh)[...,None]
    side=poly(curve(a,ab,5*k)+curve(ab,bb,7*k)+curve(bb,l,-5*k)+curve(l,a,6*k))
    front=poly(curve(a,r,6*k)+curve(r,l,-2*k)+curve(l,a,6*k))
    top=q(0,-118);door=poly(curve(top,q(34,3),3*k)+[q(34,3),q(-26,6)]+curve(q(-26,6),top,3*k))
    lx,ly=q(-60,-40);px,py=q(4,-34)
    fold=noise(26,120,int(ox),4);wv=noise(5,5,int(ox)+1,2)
    g=np.exp(-((X-lx)/(120*k))**2-((Y-ly)/(72*k))**2)
    cl3=c3(*cloth)
    shade=(.62+.75*fold)*(.93+.14*wv)
    # panel seams across the side
    seams=lines([[tuple(np.array(a)*(1-t)+np.array(ab)*t),tuple(np.array(l)*(1-t)+np.array(bb)*t)] for t in(.33,.67)],2)
    sA=(cl3*.020+c3(1.,.50,.17)*cl3*(.40*g**1.2+.012)[...,None]*lan)*shade[...,None]*(1-.45*seams)[...,None]
    sF=(fall(200)*.10*shade)[...,None]*WARM*cl3
    over(side,sA,sF)
    g2=np.exp(-((X-px)/(62*k))**2-((Y-py)/(66*k))**2)
    fA=(cl3*.018+c3(1.,.50,.17)*cl3*(.42*g2+.03)[...,None]*lan)*shade[...,None]
    fF=(fall(260)*.95*(.55+.6*fold))[...,None]*WARM*cl3
    over(front,fA,fF)
    dg=np.exp(-((X-px)/(44*k))**2-((Y-py-18*k)/(60*k))**2)
    over(door,c3(1.,.56,.21)*(.10+1.35*dg*lan)[...,None]*(.8+.35*fold)[...,None],(fall(260)*.12)[...,None]*WARM)
    # rolled flaps, blanket edge, ridge and hems
    for pts,z in(([top,q(34,3),q(46,2),q(9,-108)],1.),([top,q(-26,6),q(-38,6),q(-8,-108)],.8)):
        f=poly(pts);over(f,cl3*c3(1,.62,.3)*(.05+.10*g2)[...,None],(fall(260)*1.1*z)[...,None]*WARM*cl3)
    bl=poly([q(-25,6),q(33,3),q(31,-5),q(16,-9),q(-8,-6),q(-22,-3)]);over(bl,c3(.10,.045,.03)*(.6+.8*fold)[...,None],(fall(260)*.35)[...,None]*WARM)
    e=lines([curve(a,ab,5*k),curve(a,r,6*k),curve(l,a,6*k)],3);over(e*.75,cl3*c3(1.,.66,.36)*.085,(fall(260)*.9)[...,None]*WARM*cl3)
    e=lines([curve(bb,l,-5*k),curve(l,r,2*k)],3);over(e*.6,0*A+.002,0*F)
    ro=lines([[a,q(26,-146),q(150,6)],[ab,q(-330,-6)],[tuple((np.array(ab)+np.array(bb))/2),q(-300,2)]],1);over(ro*.55,np.broadcast_to(c3(.03,.045,.05),A.shape),(fall(260)*.5)[...,None]*WARM)
    # light it throws
    sp=np.exp(-((X-ox-flip*18*k)/(70*k))**2-((Y-oy-26*k)/(17*k))**2)*sm(Y,oy-2,oy+10)
    lum=(A.mean(-1)*60+.4)
    A+=(sp*.050*lan*cl(lum,0,1.6))[...,None]*c3(1.,.5,.17)
    hz=np.exp(-((X-ox+flip*50*k)**2+((Y-oy+60*k)*1.25)**2)/(150*k)**2);A+=(hz*.016*lan)[...,None]*c3(1.,.52,.22)
tent(566,704,1.02,1,(.86,.74,.55),1.)
tent(1068,692,.92,-1,(.62,.72,.60),.82)
# ---- fire bed
def ell(cx,cy,rx,ry,seed):
    a=np.linspace(0,2*math.pi,18,endpoint=False);r=np.random.default_rng(seed).uniform(.86,1.1,18)
    return poly([(cx+rx*r[i]*math.cos(t),cy+ry*r[i]*math.sin(t)) for i,t in enumerate(a)])
bed=np.exp(-((X-FX)/50)**4-((Y-FY-6)/13)**4)
over(bed*.9,c3(.006,.004,.004)*(1+tx)[...,None],(sm(noise(7,4,41,3),.45,.75)*1.5*bed)[...,None]*c3(1,.22,.04))
def stone(ang,seed):
    cx=FX+64*math.cos(ang);cy=FY+8+19*math.sin(ang);rx=R.uniform(9,14);ry=rx*.68;m=ell(cx,cy-3,rx,ry,seed)
    nx=(X-cx)/rx;ny=(Y-cy+3)/ry;inw=cl(-(nx*math.cos(ang)+ny*math.sin(ang)*.9)*.75+.25*(-ny)+.28)
    t=.6+.8*noise(9,7,seed,3)
    s=np.exp(-((X-cx)/(rx*1.2))**2-((Y-cy-5)/5)**2);global A,F;A*=(1-.5*s)[...,None];F*=(1-.5*s)[...,None]
    over(m,c3(.012,.020,.024)*(t*cl(.8-ny*.5))[...,None],(inw**1.3*t*.95)[...,None]*WARM*c3(1,.92,.8))
for i in range(8):stone(math.pi+ (i+.5)*math.pi/8,100+i)
def log(p,q2,w,seed,hot):
    a=np.array(p,float);b=np.array(q2,float);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]]);
    m=poly([a+n*w,b+n*w*.85,b-n*w*.85,a-n*w]);al=(X-a[0])*u[0]+(Y-a[1])*u[1];ac=((X-a[0])*n[0]+(Y-a[1])*n[1])/w
    bk=noise(18,5,seed,4);L=np.linalg.norm(b-a)
    if hot:
        f=(.25+1.6*sm(bk,.45,.7))*np.exp(-((X-FX)/24)**2)
        over(m,c3(.006,.005,.005)*(.5+bk)[...,None],f[...,None]*c3(1.1,.30,.05)+(.12*bk)[...,None]*WARM)
    else:
        top=cl(-ac*np.sign(n[1])*-1*.5+.5);face=cl(.5+ac*(1 if n[1]>0 else -1)*-.6)
        over(m,c3(.007,.012,.014)*(face*(.5+bk))[...,None],(fall(170)*1.0*face**1.2*(.35+1.1*bk))[...,None]*WARM*c3(1,.8,.6))
        e=ell(q2[0],q2[1],w*.55,w*.95,seed+1);rg=.6+.4*np.sin(np.hypot((X-q2[0])/.55,Y-q2[1])*1.4)
        over(e,c3(.02,.018,.014)*rg[...,None],(fall(190)*.75*rg)[...,None]*WARM)
def lshadow(cx,cy,rx,ry,k):
    global A,F;s=np.exp(-((X-cx)/rx)**2-((Y-cy)/ry)**2)*k;A*=(1-s*.6)[...,None];F*=(1-s)[...,None]
lshadow(735,764,75,9,.8);log((668,752),(782,757),13,201,False)
lshadow(935,745,60,8,.7);log((985,734),(888,742),11,205,False)
for p,q2 in(((FX-34,FY+9),(FX+20,FY-14)),((FX+36,FY+8),(FX-16,FY-16)),((FX-20,FY+13),(FX+26,FY+4)),((FX+4,FY+12),(FX-3,FY-24))):log(p,q2,5.2,R.randrange(300,400),True)
for i in range(8):stone((i+.5)*math.pi/8,120+i)
# air lit by the fire
r=np.hypot(X-FX,(Y-FY+34)*1.1)
F+=(.12*np.exp(-r/48)+.030*np.exp(-r/130)+.0055*np.exp(-r/300))[...,None]*WARM
# ---- pond
shore=774+22*(noise(150,900,61,3)[500]-.5)*2+10*(noise(28,900,62,3)[500]-.5)+95*np.abs((np.arange(W)-815)/800)**2.6
wm=sm(Y,shore[None]-1.2,shore[None]+1.2)
# ---- framing trunks and boughs (kept apart so the pond can go under them)
def trunk(cx,w0,w1,yb,side,seed,k):
    f=cl(Y/yb);c=cx+7*np.sin(Y/190+seed)+3*np.sin(Y/67+seed);hw=(w1+(w0-w1)*f)/2+w0*.55*cl((Y-yb+80)/80)**2.2+(noise(300,26,seed,3)-.5)*5
    u=(X-c)/hw;m=cl((1-np.abs(u))*hw)*(Y<yb+6*np.sin(X*.2))
    wx=noise(60,60,seed+3,3)*30
    b=np.zeros((H,W),np.float32)
    n=map_coordinates(noise(9,150,seed+1,4,.55),[Y,np.clip(X+wx,0,W-1)],order=1);cr=1-np.abs(n-.5)*2
    b=.35+1.2*sm(1-cr,.0,.45);b*=.75+.5*noise(14,9,seed+2,3)
    rim=cl(u*side)**1.7;lit=cl(u*side*.8+.12)
    y0=np.exp(-((Y-FY)/250)**2)
    A2=c3(.0016,.0040,.0060)*b[...,None]+(cl(.5-np.abs(u-side*.1))*.0035*b)[...,None]*c3(.6,1.,1.1)
    over(m,A2,(k*(rim*.7+lit*.35)*b**1.4*(.12+.88*y0))[...,None]*WARM)
    return m
def foreground():
    global A,F
    trunk(236,40,30,846,1,71,.085);trunk(1392,34,25,836,-1,72,.085)
    trunk(84,112,84,935,1,73,.075);trunk(1523,104,80,925,-1,74,.075)
    im,d=new()
    def bough(x,y,L,side,dr):
        n=38
        for i in range(n):
            s=(i+1)/n;bx=x+side*L*s;by=y+L*dr*s*s-L*.05*math.sin(s*3)
            for sd in(side,-side*.6,side*.5):
                branch(d,bx*S,by*S,L*S*.26*(1.05-.75*s)*R.uniform(.7,1.2),1 if sd>0 else -1,R.uniform(.5,1.0),R.uniform(60,150),27,2.6)
        pts=[((x+side*L*t)*S,(y+L*dr*t*t-L*.05*math.sin(t*3))*S) for t in np.linspace(0,1,30)]
        d[0].line(pts,fill=255,width=6);d[1].line(pts,fill=50,width=6)
    for a in((-30,20,430,1,.22),(-30,120,330,1,.34),(20,215,235,1,.4),(1630,5,450,-1,.20),(1630,105,350,-1,.33),(1600,220,250,-1,.42),(60,-30,470,1,.12),(1540,-30,440,-1,.13)):bough(*a)
    m,s=fin(im)
    over(m,c3(.0014,.0040,.0052)*(.3+1.5*s)[...,None],(fall(330,1.2)*.036*(s*1.5)**2)[...,None]*WARM*c3(1,1,.55))
    return m
def ferns():
    im,d=new()
    def frond(x,y,L,ang,curl):
        n=30;px,py=x,y;c0=R.uniform(50,140)
        for i in range(1,n+1):
            s=i/n;a=ang+curl*s*s;px2=px+math.cos(a)*L/n;py2=py-math.sin(a)*L/n
            for dr,c in((d[0],255),(d[1],int(c0*.6))):dr.line((px*S,py*S,px2*S,py2*S),fill=c,width=3)
            l=L*.25*math.sin(math.pi*min(1,s*.93+.09))**.8
            for sd in(1,-1):
                b=a+sd*1.05;e=(px2+math.cos(b)*l,py2-math.sin(b)*l);nx,ny=math.sin(b)*l*.085,math.cos(b)*l*.085
                pl=[(px2*S,py2*S),((px2+(e[0]-px2)*.4+nx)*S,(py2+(e[1]-py2)*.4+ny)*S),(e[0]*S,e[1]*S),((px2+(e[0]-px2)*.4-nx)*S,(py2+(e[1]-py2)*.4-ny)*S)]
                d[0].polygon(pl,fill=255);d[1].polygon(pl,fill=int(min(255,c0*(1.15 if sd>0 else .8)+R.uniform(-15,25)+35*s)))
            px,py=px2,py2
    for cx,cy,n,L in((60,1010,15,190),(250,1030,12,150),(400,1040,7,95),(1550,1010,15,190),(1370,1030,11,145),(1215,1040,6,90),(150,900,8,90),(1470,895,8,88)):
        for i in range(n):
            a=math.pi*(.08+.84*(i+R.random()*.8)/n);frond(cx+R.uniform(-22,22),cy,L*R.uniform(.65,1.1),a,(1 if a>math.pi/2 else -1)*R.uniform(.5,1.2))
    m,s=fin(im)
    over(m,c3(.0022,.0066,.0072)*(.25+1.7*s)[...,None],(fall(300,1.1)*.085*(s*1.5)**2)[...,None]*WARM*c3(.55,1.15,.5))
    return m
def kuw(r=3):
    global A,F
    L=np.log((A+F*.9).mean(-1)+.002);best=None;k=r+1
    lay=np.concatenate([A,F],-1);mv=np.stack([U(lay[...,i],k,mode='nearest') for i in range(6)],-1);m1=U(L,k,mode='nearest');va=U(L*L,k,mode='nearest')-m1*m1
    o=r//2+1;num=0;den=0
    for dy,dx in((-o,-o),(-o,o),(o,-o),(o,o)):
        v=np.roll(va,(dy,dx),(0,1));w=1/(v+1e-3)**4;num=num+np.roll(mv,(dy,dx),(0,1))*w[...,None];den=den+w[...,None]
    q=num/den;A=A*.30+q[...,:3]*.70;F=F*.30+q[...,3:]*.70
enc=lambda x:cl(1-np.exp(-3.0*np.maximum(x,0)))**(1/1.8)
if __name__=='__main__':
    kuw(3)
    A0,F0=A,F
    A=np.zeros_like(A0);F=np.zeros_like(F0);COV=np.zeros((H,W),np.float32)
    foreground();ferns()
    np.savez('layers.npz',A=A0.astype(np.float32),F=F0.astype(np.float32),fA=A.astype(np.float32),fF=F.astype(np.float32),cov=COV.astype(np.float32),occ=occ,wm=wm.astype(np.float32),shore=shore)
