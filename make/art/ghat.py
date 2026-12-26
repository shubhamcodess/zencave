"""Evening at the ghats: our own picture of the river front at Varanasi, seen from a boat while the lamps go round.
Layout, buildings and boats are invented; photographs were only studied for how the place is built and lit.
N is the blue of the evening, G the last of the sunset, V every lamp, string of lights and floodlit wall."""
from kit import *
r=np.random.default_rng(108);R=lambda a,b:float(r.uniform(a,b));full=lambda c:np.broadcast_to(np.asarray(c,np.float32),(H,W,3))
VX,VY,A0=1590,560,1680                      # where the bank runs to, and how fast
kk=lambda s:1/(1+s)
pt=lambda s,h:(VX-A0*kk(s)+70*(1-kk(s))**3,VY-h*kk(s))
HB,HR=78,-176                               # foot of the walls, and the river's edge
_nz={};_n0=noise
def noise(sx,sy,seed,oct=4,gain=.5):
    k=(sx,sy,oct,seed%5 if seed>=200 else seed)
    if k not in _nz:_nz[k]=_n0(sx,sy,seed,oct,gain)
    return np.roll(_nz[k],((seed*37)%H,(seed*91)%W),(0,1)) if seed>=200 else _nz[k]
K_of=np.interp(np.arange(W),[pt(s,0)[0] for s in np.linspace(-.05,30,6000)],[kk(s) for s in np.linspace(-.05,30,6000)]).astype(np.float32)
Hh=(VY-Y)/K_of[None]                        # height above eye level on the bank, for every pixel
WL=VY-HR*K_of                               # water's edge in every column
P=np.zeros((H,W,9),np.float32);AMP=np.zeros((H,W),np.float32);PHI=np.zeros((H,W),np.float32);SKY=np.ones((H,W),np.float32)
def box(q,pad=2):
    a=np.array(q,float).reshape(-1,2);f=lambda v,n:int(min(n,max(0,v)));return(slice(f(a[:,1].min()-pad,H),f(a[:,1].max()+pad+1,H)),slice(f(a[:,0].min()-pad,W),f(a[:,0].max()+pad+1,W)))
def ras(ps,b=None,S=4):
    """many polygons (points, strength) as one soft mask inside box b"""
    b=b or box([p for q,_ in ps for p in q]);h,w=b[0].stop-b[0].start,b[1].stop-b[1].start
    if h<=0 or w<=0:return b,np.zeros((max(h,0),max(w,0)),np.float32)
    i=Image.new('L',(w*S,h*S),0);d=ImageDraw.Draw(i)
    for q,v in ps:d.polygon([((x-b[1].start)*S,(y-b[0].start)*S) for x,y in q],fill=int(255*v))
    return b,np.asarray(i.resize((w,h),Image.BOX),np.float32)/255
def lay(b,m,n,g,v=0.):
    k=m[...,None];c=np.concatenate([np.broadcast_to(np.asarray(q,np.float32),m.shape+(3,)) for q in(n,g,np.zeros(3) if v is None or np.isscalar(v) else v)],-1);P[b]=P[b]*(1-k)+c*k;SKY[b]*=1-m
def glow(x,y,rad,c,k,core=0.):
    q=int(rad*5+3);b=(slice(max(0,int(y)-q),min(H,int(y)+q+1)),slice(max(0,int(x)-q),min(W,int(x)+q+1)))
    if b[0].stop<=b[0].start or b[1].stop<=b[1].start:return
    d=np.hypot(X[b]-x,Y[b]-y);P[b][...,6:]+=(k*np.exp(-d/rad)*(1-sm(d,rad*3.4,rad*5)))[...,None]*np.asarray(c,np.float32)
    if core:P[b][...,6:]+=(core*np.exp(-(d/max(.8,rad*.16))**2))[...,None]*c3(1.,.80,.46)
Q=lambda s0,s1,h0,h1:[pt(s0,h0),pt(s1,h0),pt(s1,h1),pt(s0,h1)]
WARM,GOLD,AMBER,WHITE,ROSE,GREEN=c3(1.,.50,.17),c3(1.,.62,.24),c3(1.,.36,.08),c3(1.,.84,.62),c3(1.,.26,.30),c3(.46,.95,.50)
# ---- sky: the sun has gone down behind the city
t=cl(Y/VY);n1=noise(520,70,1,5);n2=noise(240,34,2,4)
N=mixc(hexl('#0a1a3a'),hexl('#2c6a8c'),t**1.05)*.74;band=sm(n1*.7+n2*.3,.50,.70)*sm(Y,40,220)*(1-sm(Y,470,560));N=mixc(N,hexl('#4b6c8c')*.60,band*.55)
sun=np.exp(-((X-420)/620)**2);g=np.exp(-((VY-60-Y)/170)**2)*(.30+.90*sun);G_=g[...,None]*c3(.66,.27,.075)+(np.exp(-((VY-250-Y)/170)**2)*(.3+.7*sun))[...,None]*c3(.11,.040,.055)+(band*(.25+sun))[...,None]*c3(.34,.12,.055)*(.15+t*t)[...,None]
P[...,:3],P[...,3:6]=N,G_;hg=np.zeros((H,W));ph=np.zeros((H,W));strokes(P,hg,ph,P.copy(),.10+.10*np.sin(X/210)+.25*(noise(300,80,3)-.5),6500,96,10,4,Y<VY+30,.07,keep=.72,bris=.5)
SD=np.zeros((H,W),np.float32);SP=np.zeros((H,W),np.int32)
for i in range(230):
    x,y=r.random()*W,r.random()**1.4*300;b=(.05+.30*r.random()**3)*(1-y/420);s=R(.62,.9);k=3;q=(slice(max(0,int(y)-k),int(y)+k+1),slice(max(0,int(x)-k),int(x)+k+1));v=b*np.exp(-((X[q]-x)**2+(Y[q]-y)**2)/(2*s*s));w=v>SD[q];SP[q]=np.where(w,i%24,SP[q]);SD[q]=np.maximum(SD[q],v)
# ---- spires: a tall body whose ribs curve in to a point
def spire(x,y,w,h,ribs=True):
    """outline of a north Indian temple tower standing at x,y"""
    L,Rr=[],[]
    for i in range(33):u=i/32;ww=w*.5*(1-u**2.1)**.8*(1+.045*(i%4<2)*(u<.93))+w*.035;L.append((x-ww,y-h*u));Rr.append((x+ww,y-h*u))
    top=[(x+w*.085,y-h),(x+w*.085,y-h*1.03),(x+w*.02,y-h*1.045),(x+w*.012,y-h*1.13),(x-w*.012,y-h*1.13),(x-w*.02,y-h*1.045),(x-w*.085,y-h*1.03),(x-w*.085,y-h)];return L[::-1][::-1]+top[::-1]+Rr[::-1]
def dome(x,y,w,h):return [(x-w*.5,y)]+[(x-w*.5*math.cos(a)*(1+.10*math.sin(a*2)*0),y-h*math.sin(a)**.8) for a in np.linspace(.05,math.pi/2,9)]+[(x,y-h*1.32)]+[(x+w*.5*math.cos(a),y-h*math.sin(a)**.8) for a in np.linspace(math.pi/2,.05,9)]+[(x+w*.5,y)]
def chhatri(x,y,w,h):
    """a little domed kiosk on four posts: solid parts, and the dark between the posts"""
    solid=[(dome(x,y-h*.52,w*1.02,h*.40),1),([(x-w*.62,y-h*.46),(x+w*.62,y-h*.46),(x+w*.55,y-h*.55),(x-w*.55,y-h*.55)],1),([(x-w*.5,y),(x+w*.5,y),(x+w*.5,y-h*.07),(x-w*.5,y-h*.07)],1)]
    for q in(-.44,-.15,.15,.44):solid.append(([(x+w*q-w*.045,y),(x+w*q+w*.045,y),(x+w*q+w*.045,y-h*.5),(x+w*q-w*.045,y-h*.5)],1))
    return solid
# ---- the city behind, one step back into the evening air
def behind(seed,h0,h1,air,n):
    rr=np.random.default_rng(seed);ps=[]
    s=-.04
    while s<9:
        w=rr.uniform(.05,.14)*(1+s*.55);h=rr.uniform(h0,h1);ps.append((Q(s,s+w*1.05,0,h),1))
        if rr.random()<.34:x,y=pt(s+w*.5,h);k=kk(s+w*.5);ps.append((spire(x,y+2,72*k,rr.uniform(90,170)*k),1))
        elif rr.random()<.3:x,y=pt(s+w*.4,h);k=kk(s+w*.4);ps+=chhatri(x,y,34*k,60*k)
        s+=w
    b,m=ras(ps,(slice(0,VY+40),slice(0,W)));tx=noise(26,18,seed,3)[b];lay(b,m,mixc(hexl('#1b2f4c'),hexl('#35577c'),tx)*(.42+air*.2),(c3(.24,.085,.055)*(.35+air)*(.35+.9*sun[b][...,None]))*(.7+.5*tx[...,None]))
    for i in range(n):
        s=rr.random()**1.6*7;h=rr.uniform(h0*.55,h0*.98);x,y=pt(s,h);k=kk(s)
        if 0<x<W:q=[(x-3.2*k-.5,y),(x+3.2*k+.5,y),(x+3.2*k+.5,y-9*k-.6),(x-3.2*k-.5,y-9*k-.6)];b2,m2=ras([(q,1)]);P[b2][...,6:]+=(m2*rr.uniform(.12,.5))[...,None]*(WARM if rr.random()<.75 else WHITE)
behind(5,330,430,.55,60);behind(6,270,360,.25,90)
# ---- the river front. Each house is drawn on the plane of the bank
def wall(s0,s1,h0,h1,nc,gc,seed,k=1.):
    b,m=ras([(Q(s0,s1,h0,h1),1)]);tx=.55*noise(44,30,seed,4)[b]+.45*noise(7,16,seed+1,3)[b];stain=sm(noise(18,150,seed+2,3)[b],.52,.74)
    n=mixc(hexl(nc)*.42,hexl(nc),tx)*(.40*k)*(1-.38*stain)[...,None];gg=mixc(hexl(gc)*.10,hexl(gc)*.30,tx)*k;lay(b,m,n,gg);return b,m
LAMPS=[];ALB={}
def flood(b,m,s0,s1,h0,h1,col,k,n,alb,fall=95.):
    """floodlights at the foot of a wall, throwing light up it"""
    hh=Hh[b]-h0;out=np.zeros(m.shape,np.float32)
    for i in range(n):
        s=s0+(s1-s0)*(i+.5)/n;x=pt(s,0)[0];kx=kk(s);u=(X[b]-x)/(kx*(26+.42*np.maximum(hh,0)));out+=np.exp(-u*u)*np.exp(-np.maximum(hh,0)/fall)*(1-.55*np.exp(-np.maximum(hh,0)/14))
    P[b][...,6:]+=(out*m*k*.62)[...,None]*col**1.25*alb
def openings(s0,s1,h,w,hh,n,lit,seed,arch=True,sill=True):
    """a row of n arched openings; some have a lamp inside"""
    rr=np.random.default_rng(seed);dk,fr,li=[],[],[]
    for i in range(n):
        s=s0+(s1-s0)*(i+.5)/n;ds=(s1-s0)/n*w*.5;f=lambda e,g=0:[pt(s-ds*(1+e),h-g),pt(s+ds*(1+e),h-g)]+([pt(s+ds*(1+e)*math.cos(a),h+hh*.62+hh*(.38+e*.3)*math.sin(a)) for a in np.linspace(0,math.pi,9)] if arch else [pt(s+ds*(1+e),h+hh),pt(s-ds*(1+e),h+hh)])
        fr.append((f(.34,2),1));dk.append((f(0),1))
        if rr.random()<lit:li.append((f(0),rr.uniform(.35,1.)))
    b=box([p for q,_ in fr for p in q]);_,mf=ras(fr,b);_,md=ras(dk,b);P[b]*=(1+.45*(mf-md).clip(0,1))[...,None];P[b]*=(1-.80*md)[...,None]
    if li:_,ml=ras(li,b);fy=.55+.45*cl(1-(Hh[b]-h)/hh);P[b][...,6:]+=(ml*fy*.62)[...,None]*WARM
def ledge(s0,s1,h,t,lit=.35):
    b,m=ras([(Q(s0,s1,h,h+t),1)]);P[b]*=(1+lit*m)[...,None];b,m=ras([(Q(s0,s1,h-t*1.1,h),1)]);P[b]*=(1-.42*m)[...,None]
def solid(ps,nc,gc,seed,vc=None,vk=0.,round_=None):
    b,m=ras(ps);tx=noise(16,16,seed,4)[b];lay(b,m,mixc(hexl(nc)*.45,hexl(nc),tx)*.42,mixc(hexl(gc)*.10,hexl(gc)*.30,tx),None if vc is None else (m*vk*(.55+.9*tx))[...,None]*vc);return b,m
def strings(s0,s1,h,sag,n,col,k=1.):
    for i in range(n):
        u=i/(n-1);x,y=pt(s0+(s1-s0)*u,h-sag*4*u*(1-u));q=kk(s0+(s1-s0)*u);BULB.append((x,y,max(.62,1.25*q),k,col))
BULB=[]
def haveli(s0,s1,ht,nc,gc,seed,fl=3,win=5,lit=.35,col=WARM,k=.5,alb=c3(1.,.92,.80),kiosk=2,strs=None):
    b,m=wall(s0,s1,HB-6,ht,nc,gc,seed);fh=(ht-HB-44)/fl
    flood(b,m,s0,s1,HB,ht,col,k,max(2,win//2),alb,(ht-HB)*.32)
    for f in range(fl):
        h=HB+40+f*fh;openings(s0+.01*(s1-s0),s1-.01*(s1-s0),h+fh*.12,.46 if f%2 else .52,fh*.58,win,lit,seed+f);ledge(s0,s1,h-3,4.5)
    ledge(s0-(s1-s0)*.012,s1+(s1-s0)*.012,ht-7,9,.45);kx=kk((s0+s1)/2)
    par=[(Q(s0+(s1-s0)*i/(win*3),s0+(s1-s0)*(i+.62)/(win*3),ht,ht+11),1) for i in range(win*3)];solid(par,nc,gc,seed+9)
    for i in range(kiosk):s=s0+(s1-s0)*((i+.5)/kiosk if kiosk>1 else .5);x,y=pt(s,ht+4);q=kk(s);solid(chhatri(x,y,44*q,74*q),nc,gc,seed+10+i,col,k*.16);glow(x,y-20*q,9*q,col,.35)
    if strs:strings(s0,s1,ht+2,0,int(strs*(pt(s1,0)[0]-pt(s0,0)[0])/7)+3,GOLD,.8)
def fort(s0,s1,ht,nc,gc,seed,tw=3,col=GOLD,k=.75,win=3):
    """a palace with round bastions, like a cliff"""
    b,m=wall(s0,s1,HB-10,ht,nc,gc,seed);flood(b,m,s0,s1,HB,ht,col,k*.72,tw*2,c3(1.,.88,.66),(ht-HB)*.30);[ledge(s0,s1,HB+(ht-HB)*q_,2.2,.10) for q_ in(.12,.24,.36,.48,.80)]
    openings(s0,s1,HB+(ht-HB)*.66,.40,(ht-HB)*.17,tw*win,.5,seed+3);openings(s0,s1,HB+(ht-HB)*.40,.30,(ht-HB)*.12,tw*win,.3,seed+4);ledge(s0,s1,HB+(ht-HB)*.60,6);ledge(s0,s1,ht-9,10,.5)
    for i in range(tw):
        s=s0+(s1-s0)*(i+.5)/tw;d=(s1-s0)/tw*.19;x0,x1=pt(s-d,0)[0],pt(s+d,0)[0];b,m=wall(s-d,s+d,HB-16,ht+20,nc,gc,seed+20+i,1.1);u=((X[b]-x0)/(x1-x0)*2-1).clip(-1,1);P[b]*=(1-m*(.10+.55*np.abs(u-.10)**2.2))[...,None]
        flood(b,m,s-d*.7,s+d*.7,HB-8,ht,col,k*1.15,1,c3(1.,.88,.66)*1.,(ht-HB)*.42);openings(s-d*.8,s+d*.8,HB+(ht-HB)*.70,.55,(ht-HB)*.16,2,.8,seed+30+i);ledge(s-d*1.06,s+d*1.06,ht+10,12,.5);x,y=pt(s,ht+20);q=kk(s);w=(x1-x0)*.86;solid(chhatri(x,y,w,w*1.25),nc,gc,seed+40+i,col,k*.30);glow(x,y-w*.35,w*.22,col,.55)
def temple(s0,s1,ht,nc,gc,seed,col=AMBER,k=.9,big=1.,side=2,strs=True):
    """a high plinth, a pillared hall and its towers, lit from below"""
    b,m=wall(s0,s1,HB-10,HB+84,nc,gc,seed);flood(b,m,s0,s1,HB,HB+84,col,k*.6,3,c3(1.,.9,.75),60);openings(s0,s1,HB+16,.60,56,5,.95,seed+1);ledge(s0-.01,s1+.01,HB+84,9,.5);cs=(s0+s1)/2;kx=kk(cs);wd=pt(s1,0)[0]-pt(s0,0)[0]
    L=[(cs,1.,ht-HB-88)]+[(cs+(j-(side-1)/2+(.5 if j>=side/2 else -.5)*(side%2==0)*1.)*(s1-s0)*.30,.55,(ht-HB-88)*.52) for j in range(side)]
    for s,f,h in L[1:]+L[:1]:
        x,y=pt(s,HB+90);q=kk(s);w=min(wd*.50,h*q*.46)*(1 if f==1. else .9)*big;hh=h*q;b,m=solid([(spire(x,y,w,hh),1)],nc,gc,seed+int(s*100)%50);u=(X[b]-x)/(w*.5+1);v=(y-Y[b])/hh
        rib=.5+.5*np.cos(u*9/(np.sqrt(np.maximum(1-np.clip(v,0,.99)**2.1,.03))**.8));band=.5+.5*np.cos(v*hh/max(3.,hh/22)*TAU*.5);sh=(1-.42*np.abs(u-.15).clip(0,1.3)**1.6)*(.66+.34*rib)*(.84+.16*band);P[b][...,:6]=P[b][...,:6]*(1-m*(1-sh))[...,None]
        P[b][...,6:]+=(m*sh**1.5*k*(.10+.95*np.exp(-v/.34)))[...,None]*col**1.15*c3(1.,.92,.8)*.85;fl=[(x,y-hh*1.12),(x,y-hh*1.30)];b,m=ras([([(x-.7,y-hh*1.1),(x+.7,y-hh*1.1),(x+.6,y-hh*1.32),(x-.6,y-hh*1.32)],1),([(x,y-hh*1.32),(x+w*.30,y-hh*1.27),(x,y-hh*1.20)],1)]);lay(b,m,hexl('#7a2a1c')*.35,c3(.10,.02,.01),(m*.35)[...,None]*c3(1.,.22,.05));BULB.append((x,y-hh*1.10,1.1,.8,GOLD))
        if strs and f==1.:
            for i in range(int(hh/8)):u=i/(hh/8);ww=w*.5*(1-u**2.1)**.8;BULB.append((x-ww,y-hh*u,max(.6,1.0*q),.55,GOLD));BULB.append((x+ww,y-hh*u,max(.6,1.0*q),.55,GOLD))
def tree(s,h,seed):
    """a peepal that has grown out of the steps, lit from underneath"""
    rr=np.random.default_rng(seed);x,y=pt(s,HB-4);k=kk(s);ps=[([(x-6*k,y),(x+6*k,y),(x+4*k,y-h*.5*k),(x-4*k,y-h*.5*k)],1)];lf=[];li=[]
    for i in range(520):
        a=rr.random()*TAU;q=rr.random()**.55*(1+.16*math.sin(3*a+seed));u,v=q*math.cos(a)*h*.52*k,-q*math.sin(a)*h*.36*k;z=rr.uniform(2.4,5.4)*k+.5;cx,cy=x+u,y-h*.72*k+v;e=[(cx-z*1.3,cy),(cx,cy-z*.8),(cx+z*1.3,cy),(cx,cy+z*.8)];lf.append((e,1))
        if rr.random()<.25+.5*max(0,math.sin(-a)):li.append((e,rr.uniform(.3,1)))
    solid(ps,'#241a16','#2a1712',seed);b,m=ras(lf);tx=noise(9,8,seed,2)[b];lay(b,m,mixc(hexl('#071410'),hexl('#1d3d38'),tx)*.45,mixc(c3(.008,.006,.003),c3(.06,.028,.012),tx));_,ml=ras(li,b);v=(Y[b]-(y-h*1.05*k))/(h*.75*k);P[b][...,6:]+=(ml*sm(v,.35,1.)*.26)[...,None]*c3(.85,.62,.18)
def front():
    L=[(8.6,9.6,190,'h'),(7.6,8.5,230,'h'),(6.8,7.5,260,'t'),(5.9,6.7,200,'h'),(5.1,5.85,270,'f'),(4.5,5.05,210,'h'),(4.05,4.45,330,'t'),(3.55,4.0,220,'h'),(3.02,3.5,255,'h')]
    pal=[('#8a7a62','#c08a5a'),('#7c5a4c','#b8623c'),('#8b8574','#c4a070'),('#6c7480','#a07a68'),('#93705a','#cc7c48')]
    for i,(a,b,h,t) in enumerate(L):
        nc,gc=pal[i%5]
        if t=='h':haveli(a,b,h,nc,gc,200+i*20,3,4,.45,[WARM,GOLD,WHITE,WARM][i%4],.55,kiosk=1,strs=1 if i%2 else None)
        elif t=='t':temple(a,b,h,'#9a5a44','#d06a3c',200+i*20,[AMBER,ROSE][i%2],.9,1.,2)
        else:fort(a,b,h,'#8a7258','#c4884e',200+i*20,2,GOLD,.8,2)
    haveli(2.62,3.0,300,'#8b8574','#c4a070',420,4,4,.5,WARM,.6,kiosk=2)
    temple(2.24,2.60,452,'#a0523c','#d8683a',440,AMBER,1.05,1.1,2)
    fort(1.74,2.22,318,'#94795a','#cc9054',460,3,GOLD,.85,2)
    haveli(1.46,1.72,258,'#5f7a80','#90807c',500,3,4,.6,WHITE,.42,kiosk=1,strs=1)
    haveli(1.20,1.45,346,'#8c5a4a','#c4643e',520,4,5,.42,WARM,.62,kiosk=2)
    temple(.985,1.19,500,'#a86a48','#dc7c40',560,GOLD,1.0,1.1,2)
    haveli(.80,.98,300,'#93896e','#cca874',600,3,5,.5,WARM,.62,kiosk=2,strs=1)
    fort(.535,.795,372,'#9a7650','#d08c4a',640,3,GOLD,.95,2)
    haveli(.40,.532,308,'#74808a','#a88a7c',700,3,5,.5,WHITE,.40,kiosk=1,strs=1)
    temple(.262,.398,476,'#a4543c','#d86838',740,AMBER,1.0,1.05,2)
    haveli(.125,.258,410,'#8f7458','#cc8850',800,4,5,.45,WARM,.70,kiosk=2)
    haveli(-.05,.122,322,'#7e6656','#b87450',860,3,6,.6,GOLD,.60,kiosk=2,strs=1)
front();tree(1.33,150,31);tree(.468,190,32);tree(3.0,150,33);print('front',round(time.time()-T0),flush=True)
# ---- the steps, all the way down to the river
sb=(slice(VY-90,790),slice(0,W));hs=Hh[sb];st=((hs>HR)&(hs<HB)).astype(np.float32);st=G(st,.6);u=(HB-hs)/(HB-HR);NS=13;q=np.maximum(u,0)**1.12*NS;f=q-np.floor(q);riser=sm(f,.52,.60)*(1-sm(f,.96,1.));tx=noise(90,7,71,4)[sb];tx2=noise(12,4,72,2)[sb]
stripe=np.where(np.floor(q)%3==1,1.,0.);nc=mixc(hexl('#3a4c66'),hexl('#6a7c90'),tx)*(.34*(1-.55*riser))[...,None]*(.8+.4*tx2)[...,None];nc=nc*(1-.25*stripe*riser)[...,None]
gc=mixc(c3(.05,.02,.012),c3(.17,.07,.035),tx)*(1-.45*riser)[...,None];shd=noise(150,60,73,3)[sb]
P[sb]=P[sb]*(1-st[...,None])+np.concatenate([nc,gc,np.zeros_like(nc)],-1)*st[...,None];SKY[sb]*=1-st
lit=np.exp(-((u-.60)/.34)**2)*(.35+.95*sm(shd,.36,.66));warm=lit*(.13+.17*(1-riser))*(.6+.8*tx);P[sb][...,6:]+=(st*warm)[...,None]*mixc(c3(1.,.40,.10),c3(1.,.62,.30),stripe*riser)
# ---- the platforms where the lamps go round, each with its pole and its umbrella of lights
PLAT=[.105,.225,.36,.515,.70,.93,1.22,1.62,2.2];PRI=[]
def people(n,s0,s1,h0,h1,seed,face=0.):
    """a crowd: heads and shoulders, warm on the side of the lamps"""
    rr=np.random.default_rng(seed);it=sorted([(rr.uniform(h0,h1),rr.uniform(s0,s1)) for _ in range(n)],reverse=True);cols=['#8c3a2c','#c08a3c','#3c5a80','#a0988a','#6a4470','#b8503a','#4a7060','#c8b090','#7a2c40','#54607a']
    for h,s in it:
        x,y=pt(s,h);k=kk(s);z=k*rr.uniform(12,15)
        if x<-10 or x>W:continue
        c=cols[rr.integers(10)];body=[(x-z*.52,y+z*.2),(x-z*.46,y-z*.62),(x-z*.16,y-z*.98),(x+z*.16,y-z*.98),(x+z*.46,y-z*.62),(x+z*.52,y+z*.2)];head=[(x+z*.27*math.cos(a),y-z*1.22+z*.31*math.sin(a)) for a in np.linspace(0,TAU,9)[:-1]]
        b=box(body+head);_,m=ras([(body,1)],b);_,mh=ras([(head,1)],b);l=rr.uniform(.25,1.)*(.5+.5*cl((h-HR)/120));rim=cl((y-z*.4-Y[b])/z+.55)
        lay(b,m,hexl(c)*.20,hexl(c)*.05,(m*l*.34*rim)[...,None]*hexl(c)*c3(1.6,1.,.6));lay(b,mh,hexl('#1c1716')*.35,c3(.03,.015,.01),(mh*l*.20)[...,None]*c3(1.,.46,.20)*(X[b]>x-z*.05)[...,None])
people(520,.0,4.2,18,HB-6,81);people(330,.0,3.4,-34,18,82)
def platform(s):
    k=kk(s);x,y=pt(s,-72);w,h=62*k,34*k;b,m=ras([([(x-w,y),(x+w,y),(x+w,y+h),(x-w,y+h)],1)]);tx=noise(20,9,int(s*999),3)[b];lay(b,m,mixc(hexl('#5a3a34'),hexl('#a07a68'),tx)*.34,mixc(c3(.05,.02,.01),c3(.14,.05,.03),tx),(m*(.20+.25*tx)*cl(1.2-(Y[b]-y)/h))[...,None]*c3(1.,.42,.14))
    b,m=ras([([(x-w*1.06,y-5*k),(x+w*1.06,y-5*k),(x+w*1.06,y+3*k),(x-w*1.06,y+3*k)],1)]);lay(b,m,hexl('#c8a080')*.36,c3(.12,.05,.03),(m*.85)[...,None]*c3(1.,.60,.26))
    # marigold garlands on the front
    ga=[]
    for i in range(9):
        for j in range(8):u=(i+j/8)/9;ga.append((x-w+2*w*u,y+4*k+h*.42*4*(j/8)*(1-j/8)))
    for gx,gy in ga:glow(gx,gy,1.5*k,c3(1.,.42,.05),.42)
    # priest: saffron and cream, arm up with the lamp
    px,py=x-w*.18,y-5*k;z=58*k;rb=[(px-z*.17,py),(px-z*.15,py-z*.40),(px-z*.17,py-z*.70),(px-z*.06,py-z*.80),(px+z*.09,py-z*.80),(px+z*.17,py-z*.66),(px+z*.13,py-z*.38),(px+z*.17,py)];hd=[(px+z*.02+z*.075*math.cos(a),py-z*.90+z*.09*math.sin(a)) for a in np.linspace(0,TAU,11)[:-1]];arm=[(px+z*.10,py-z*.76),(px+z*.33,py-z*.98),(px+z*.37,py-z*.94),(px+z*.14,py-z*.66)]
    b=box(rb+hd+arm);_,m=ras([(rb,1),(arm,1)],b);_,mh=ras([(hd,1)],b);v=(py-Y[b])/z;cc=np.where((v<.40)[...,None],hexl('#d8c8a0'),hexl('#e07a1c'));sd=(.45+.75*cl((X[b]-px)/z*2.4+.5));lay(b,m,cc*.16,cc*.05,(m*sd*.80)[...,None]*cc*c3(1.15,.9,.7));lay(b,mh,hexl('#20140e')*.3,c3(.02,.01,.006),(mh*.42*sd)[...,None]*c3(1.,.44,.18));sh=ras([([(px-z*.12,py-z*.78),(px-z*.04,py-z*.80),(px+z*.12,py-z*.40),(px+z*.04,py-z*.38)],1)],b)[1];lay(b,sh,hexl('#9a2414')*.2,c3(.02,.004,.002),(sh*.6*sd)[...,None]*c3(.9,.10,.03))
    PRI.append((px+z*.36,py-z*1.02,k))
    # small lamps along the platform
    for i in range(6):gx=x-w*.92+w*1.84*i/5;glow(gx,y-9*k,3.6*k,GOLD,.55,.9)
    # pole and umbrella
    ux,uy=x+w*.62,y-215*k;b,m=ras([([(ux-1.3*k-.3,y),(ux+1.3*k+.3,y),(ux+1.0*k+.3,uy),(ux-1.0*k-.3,uy)],1)]);lay(b,m,hexl('#4a3428')*.3,c3(.04,.02,.01),(m*(.10+.45*np.exp(-(Y[b]-uy)/(46*k))))[...,None]*c3(1.,.55,.2))
    R_=40*k;cv=[(ux-R_,uy+13*k)]+[(ux-R_*math.cos(a),uy+13*k-24*k*math.sin(a)) for a in np.linspace(0,math.pi,15)]+[(ux+R_,uy+13*k)];b,m=ras([(cv,1)]);hue=[c3(1.,.40,.10),c3(1.,.70,.24),c3(.95,.24,.16)][len(PRI)%3];rb_=.6+.4*np.cos((X[b]-ux)/R_*11);lay(b,m*.88,hexl('#6a3020')*.2,c3(.05,.02,.01),(m*.42*rb_)[...,None]*hue)
    for i in range(13):a=math.pi*i/12;BULB.append((ux-R_*math.cos(a),uy+13*k-24*k*math.sin(a),max(.62,1.3*k),1.,hue*.6+GOLD*.4))
    for i in range(8):BULB.append((ux-R_+2*R_*i/7,uy+14.5*k+4*k*(i%2),max(.6,1.15*k),.9,GOLD))
    glow(ux,uy+8*k,30*k,hue,.16)
for s in PLAT[::-1]:platform(s)
people(260,.0,2.6,-150,-116,83);people(70,.0,1.2,-168,-150,84)
for i in range(9): # strings of lights from pole to pole
    if i<8:strings(PLAT[i]+.02,PLAT[i+1]+.02,138,16,int(70*kk(PLAT[i])/2.2),GOLD,.55)
for i in range(150): # clay lamps set out on the lowest steps
    s=r.random()**1.5*3.6;x,y=pt(s,HR+r.integers(1,5)*8+3);k=kk(s);glow(x,y,2.6*k+.35,GOLD,.55,1.*min(1,k*1.7))
for x,y,z,k,c in BULB:
    b=(slice(max(0,int(y)-4),max(0,int(y)+5)),slice(max(0,int(x)-4),max(0,int(x)+5)))
    if y<0 or y>H-5 or x>W-5:continue
    d=(X[b]-x)**2+(Y[b]-y)**2;P[b][...,6:]+=(k*np.exp(-d/(z*z)))[...,None]*c+(k*.10*np.exp(-np.sqrt(d)/(z*2.6)))[...,None]*c
# far away: low trees, and the railway bridge with its lamps
fx=X>1290;b=(slice(0,H),slice(1260,W))
xs=np.arange(W,dtype=np.float32);tl=VY-9-15*np.exp(-((xs-1520)/90)**2)-7*(noise(26,900,91,3)[300]-.5)*2;m=sm(Y,tl[None]-1,tl[None]+1)*sm(X,1395,1430);lay((slice(0,H),slice(0,W)),m,hexl('#1c3048')*.45,c3(.10,.04,.03)*(1+0*Y[...,None]))
print('steps',round(time.time()-T0),flush=True)
# ---- smoke of the lamps and the incense, leaning down the river
smk=np.zeros((H,W),np.float32)
for i,(x,y,k) in enumerate(PRI):
    for j in range(26):
        u=j/25;cx=x+k*(18+150*u**1.3)+14*k*math.sin(u*7+i);cy=y-k*(14+190*u);sg=k*(9+44*u);q=int(sg*3+2);bb=(slice(max(0,int(cy)-q),max(0,int(cy)+q)),slice(max(0,int(cx)-q),min(W,int(cx)+q)));smk[bb]+=.13*(1-u)**.8*np.exp(-((X[bb]-cx)**2+(Y[bb]-cy)**2)/(2*sg*sg))
wn=noise(70,46,101,5);smk=smk*sm(wn,.28,.66)*1.5+.10*np.exp(-((Y-(VY-40*K_of[None]))/(90*K_of[None]+14))**2)*sm(noise(260,50,102,4),.35,.7);smk=np.minimum(smk,.62)*(Y<WL[None]+4)
SM=smk
# ---- the river takes all of it, stretched and shaken
HYW=WL[None];wat=Y>HYW;dy=np.maximum(Y-HYW,0);p_=dy/(H-HYW);base=P+np.concatenate([0*P[...,:3],0*P[...,:3],(SM*.16)[...,None]*c3(1.,.55,.28)],-1)
rip=(noise(120,8,111,4)-.5);src=HYW-dy*.86-3;wob=rip*(14+70*p_);bl=np.stack([G(base[...,i],(5,2.2)) for i in range(9)],-1);b2=np.stack([G(base[...,i],(26,4)) for i in range(9)],-1)
def smp(a,sy,sx):return np.stack([mc(a[...,i],[np.clip(sy,0,H-1),np.clip(sx,0,W-1)],order=1) for i in range(9)],-1)
ref=.55*smp(bl,src+wob*1.2,X+wob*.5)+.60*smp(b2,src,X+wob*.35);fre=.80-.34*p_
ref[...,6:]*=1.25;col=ref*fre[...,None]*np.r_[c3(.70,.88,.95),c3(.95,.85,.8),c3(1.,.92,.80)]+np.concatenate([full(hexl('#0c2c38')*.22),full(c3(.018,.008,.006)),full(c3(.010,.005,.002))],-1)
crest=sm(noise(46,5.5,112,3),.56,.74)*(.25+.75*p_);col=col*(1-.42*sm(noise(60,7,113,3),.52,.72)*(.3+.7*p_))[...,None]+crest[...,None]*np.concatenate([full(hexl('#3d6a88')*.22),full(c3(.13,.05,.03)),b2.max((0))[None,:,6:]*.05*np.ones((H,1,1),np.float32)],-1)
wm=sm(Y,HYW-.6,HYW+1.2);P=(P*(1-wm[...,None])+col*wm[...,None]).astype(np.float32);SKY*=1-wm
T=P.copy();fl_=.03+.05*np.sin(X/150)+.10*(noise(120,30,114)-.5);far_=wat&(p_<.28);strokes(P,hg,ph,T,fl_,9000,20,1.9,115,far_,.12,keep=.80,bris=.4);strokes(P,hg,ph,T,fl_,6500,52,4.6,116,wat&~far_,.14,keep=.86,bris=.5);strokes(P,hg,ph,T*1.15,fl_,8500,30,2.4,117,wat&~far_,.22,keep=.80,bris=.5)
AMP=.30*wm*(.55+.45*p_);PHI=(dy/(2.2+17*p_)+noise(150,34,118,3)*8+X*.010).astype(np.float32);WATER=wat.copy();print('water',round(time.time()-T0),flush=True)
# ---- boats: long wooden ones, sharp at both ends
BL=[]
def boat(x,y,L,tilt,seed,c1,c2,ppl=0,lamp=None,man=False,k=1.,rot=0.):
    """x,y middle of the near side at the water; L length. The far rim is lit by the bank, the near side is in its own shade"""
    global AMP,WATER
    rr=np.random.default_rng(seed);e=lambda u,v:(x+u*L*.5*(1-.10*v/.11*abs(u))+v*L*tilt,y-v*L-u*L*rot);big=L>250
    n0=lambda u:.046+.060*abs(u)**2.8;f0=lambda u:.112*(1-abs(u)**5)+.112*abs(u)**5
    us=np.linspace(-1,1,33);near=[e(u,n0(u)) for u in us];far=[e(u*.985,max(n0(u)+.001,.098+.022*abs(u)**3)) for u in us];keel=[e(u*(.93-.05*(1-abs(u))),-.010+.085*max(0,abs(u)-.72)**1.0) for u in us[::-1]]
    rf=[(a+rr.normal()*0,2*(y-(a-x)*2*rot)-b+L*.012) for a,b in near];b,m=ras([(rf,1)],None if not big else box(rf,14));m=G(m,(3.2*k,1.6));P[b]*=(1-.80*m*cl(.62+1.1*rip[b]))[...,None]
    ins=near+far[::-1];b,m=ras([(ins,1)]);lay(b,m,hexl('#1c1616')*.30,c3(.014,.007,.005),(m*.030)[...,None]*WARM);AMP[b]*=1-m;WATER[b]&=~(m>.4)
    # the lit inside of the far wall, then the thwarts
    fw=[e(u,.098+.022*abs(u)**3) for u in us[3:-3]]+[e(u,.074+.030*abs(u)**3) for u in us[3:-3][::-1]];b,m=ras([(fw,1)]);tx=noise(40,3,seed,3)[b];lay(b,m,hexl('#5a4434')*.20,c3(.03,.015,.01),(m*(.05+.10*tx))[...,None]*c3(1.,.46,.18))
    for u in np.linspace(-.72,.72,7):
        a0,a1=e(u,n0(u)+.004),e(u,.094);w=L*.011;b,m=ras([([(a0[0]-w,a0[1]),(a0[0]+w,a0[1]),(a1[0]+w*.8,a1[1]),(a1[0]-w*.8,a1[1])],1)]);lay(b,m,hexl('#6a5240')*.22,c3(.04,.02,.012),(m*.24*cl((a0[1]-Y[b])/(abs(a0[1]-a1[1])+1)))[...,None]*c3(1.,.48,.18))
    rim=lambda q,t:[(a,b_-t) for a,b_ in q]+[(a,b_+t) for a,b_ in q[::-1]]
    b,m=ras([(rim(far,L*.0034+.35),1)]);lay(b,m,hexl(c2)*.26,hexl(c2)*.05,(m*.52)[...,None]*c3(1.,.54,.22))
    def body(shapes,cc,up,side):
        """a dark shape against the light: a thin warm line where the light catches its top and one side"""
        global AMP,WATER
        b=box([p for q in shapes for p in q],5);_,m=ras([(q,1) for q in shapes],b);m=G(m,.45);th=max(1.,min(2.,L/300));e1=(m-np.roll(G(m,th*.6),int(round(th)),0)).clip(0,1);e2=(m-np.roll(G(m,th*.6),int(round(th))*(1 if side<0 else -1),1)).clip(0,1);fd=cl((up-Y[b])/12+.9)
        fold=noise(9,26,seed,3)[b];AMP[b]*=1-m;WATER[b]&=~(m>.4);lay(b,m,cc*(.10+.10*fold[...,None]),cc*.03,(m*(.015+.05*fold))[...,None]*cc);P[b][...,6:]+=((e1*.85+e2*.55)*fd)[...,None]*c3(1.,.44,.14)
    order=[(-.66+1.32*(i+.5)/max(ppl,1)+rr.uniform(-.045,.045),rr.uniform(.058,.088)) for i in range(ppl)]
    for u,v in sorted(order,key=lambda q:-q[1]):
        px,py=e(u,v);z=L*rr.uniform(.098,.120)*(1 if big else 1.15);d=rr.uniform(-.06,.06);kind=rr.random();q=lambda a,c:(px+(a+d*c)*z,py-c*z)
        bd=bez(q(-.47,-.25),q(-.50,.30),q(-.36,.60),q(-.10,.66),n=11)+bez(q(.10,.66),q(.36,.60),q(.50,.30),q(.47,-.25),n=11);r0=.150*z;hx,hy=q(.0,.86);hd=[(hx+r0*math.cos(a),hy+r0*1.22*math.sin(a)) for a in np.linspace(0,TAU,17)[:-1]];nk=[q(-.09,.60),q(.09,.60),q(.08,.80),q(-.08,.80)];sh=[bd,nk,hd]
        if kind<.36:sh=[bd,bez(q(-.32,.56),q(-.22,1.16),q(.22,1.16),q(.32,.56),n=13)]                     # shawl over the head
        elif kind<.52:sh.append([(hx+r0*1.18*math.cos(a),hy-r0*.45+r0*.95*math.sin(a)) for a in np.linspace(0,TAU,15)[:-1]]) # turban
        elif kind<.66:sh.append([(hx+r0*.62*math.cos(a)+r0*.2,hy-r0*.95+r0*.62*math.sin(a)) for a in np.linspace(0,TAU,13)[:-1]]) # hair tied up
        body(sh,hexl(['#7a3a30','#3a4a6c','#8a6a3c','#5a4050','#3c5a4c','#7c7468'][rr.integers(6)]),py,1)
    hull=near+keel;b,m=ras([(hull,1)]);tx=noise(70,4,seed,4)[b];uu=(X[b]-x)/(L*.5);rel=((y-uu*L*rot)-Y[b])/L;v=cl((rel+.012)/(.046+.060*np.abs(uu)**2.8+.012));AMP[b]*=1-m;WATER[b]&=~(m>.4);two=sm(v,.66,.70);pl=1-.35*(np.abs((v*5)%1-.5)>.44);cc=mixc(hexl(c1)*.45,hexl(c1),tx)*(1-two)[...,None]+mixc(hexl(c2)*.55,hexl(c2),tx)*two[...,None]
    lay(b,m,cc*(.15*(.35+.65*v)*pl)[...,None],cc*.035,(m*(.018+.05*v**3)*pl)[...,None]*cc);P[b]*=(1-.55*m*(1-sm(v,.0,.22)))[...,None]
    b,m=ras([(rim(near,L*.0038+.4),1)]);lay(b,m,hexl(c2)*.20,hexl(c2)*.05,(m*.15)[...,None]*c3(1.,.50,.20))
    if man: # the boatman on the stern, leaning on his oar
        px,py=e(.80,.105);z=L*.30;q=lambda a,c:(px+a*z,py-c*z);o0,o1=q(-.40,.80),q(.46,-.42);body([[(o0[0]-1,o0[1]),(o0[0]+1.4,o0[1]),(o1[0]+2.2,o1[1]),(o1[0]-1.4,o1[1])]],hexl('#5a4434'),1e4,-1)
        leg=lambda a,c:[q(a-.055,0),q(a-.05,.22),q(c-.075,.46),q(c+.075,.46),q(a+.06,.22),q(a+.05,0)];tor=bez(q(-.11,.40),q(-.12,.56),q(-.20,.70),q(-.08,.785),n=9)+bez(q(.02,.80),q(.13,.76),q(.12,.58),q(.10,.40),n=9);hd=[(q(-.035,.875)[0]+z*.050*math.cos(a),q(-.035,.875)[1]+z*.066*math.sin(a)) for a in np.linspace(0,TAU,17)[:-1]];nk=[q(-.07,.76),q(.01,.76),q(0,.85),q(-.06,.85)]
        ar=[q(-.10,.77),q(-.02,.73),q(-.17,.55),q(-.30,.63),q(-.315,.60),q(-.17,.50),q(-.20,.55)];ar2=[q(.08,.77),q(.13,.70),q(.09,.52),q(-.10,.44),q(-.12,.48),q(.03,.55)];wr=[q(-.13,.50),q(.12,.50),q(.16,.24),q(.02,.20),q(-.14,.25)]
        body([leg(-.07,-.03),leg(.10,.05),wr],hexl('#a09a8c')*.8,1e4,-1);body([tor,nk,hd,ar,ar2],hexl('#4a3428'),1e4,-1)
    if lamp is not None:
        for u in lamp:lx,ly=e(u,.140);ps=e(u,.10);b,m=ras([([(lx-1,ly),(lx+1,ly),(ps[0]+1.4,ps[1]),(ps[0]-1.4,ps[1])],1)]);lay(b,m,hexl('#3a2a20')*.2,c3(.02,.01,.006));glow(lx,ly,L*.045,GOLD,.42);BL.append((lx,ly,max(.8,L/330)))
pt2=lambda s,h:pt(s,h)
for i,(s,h,l) in enumerate([(3.3,-200,190),(2.7,-196,190),(2.25,-206,200),(1.86,-198,200),(1.52,-212,215),(1.24,-200,210),(1.02,-216,220),(.80,-204,215),(.60,-222,225)]):x,y=pt(s,h);k=kk(s);boat(x,y,l*k*1.05,.10,300+i,['#2c4a5c','#6a2c24','#34543c','#4a3a2c'][i%4],['#c8b088','#8cb0b0','#d08040'][i%3],[4,0,5,3,0,5,0,4,0][i],[.7] if i%3==0 else None,False,k)
# a second line further out, then three that are close to us
boat(1000,716,176,.10,340,'#274252','#c09a60',5,[-.8],True,.5,.03);boat(1235,664,100,.10,341,'#5c2a22','#c8b088',4,[.8],False,.3,-.03)
boat(205,800,360,.16,350,'#1f4d5e','#b89a62',0,None,False,1.,.035);boat(505,838,400,.16,351,'#6b2a20','#c8b48c',6,[-.86],False,1.,.03)
boat(1240,880,520,.18,352,'#1d4a5c','#c08a46',7,[-.90],True,1.3,-.035)
boat(150,960,470,.14,353,'#30503a','#b0a078',0,[.62],False,1.2,.05);print('boats',round(time.time()-T0),flush=True)
# marigolds and leaf lamps afloat
DI=[]
for i in range(15):y=R(770,985);x=R(620,1560) if i%4 else R(420,760);DI.append((x,y,.45+.75*(y-740)/260))
DI=[d for d in DI if WATER[int(d[1]),int(min(W-1,d[0]))] and WATER[int(min(H-1,d[1]+6)),int(min(W-1,d[0]+10))]]
for x,y,k in DI:
    b,m=ras([([(x+9*k*math.cos(a),y+3.1*k*math.sin(a)) for a in np.linspace(0,TAU,15)[:-1]],1)]);lay(b,m,hexl('#2c2418')*.25,c3(.03,.015,.01),(m*.42)[...,None]*c3(1.,.46,.10));AMP[b]*=1-m;BL.append((x,y-5*k,k*1.05));glow(x,y-3*k,9*k,GOLD,.30)
P=edge(P*(1+.35*(impasto(hg,.05)-1))[...,None]);f=~WATER&(SKY<.5);K9=kuw(P,3,.42);P=np.where(f[...,None],P*.45+K9*.55,P)
N,G_,V=[np.maximum(P[...,i:i+3],0).astype(np.float32) for i in(0,3,6)];V=V*(.62+.55*sm(V.mean(-1),.02,.35))[...,None];V=1.5*(1-np.exp(-V/1.5))
# ---- the lamps that go round. One loop: every priest swings a tier of flames in a slow circle, a little after the one before
F=48;LP=np.zeros((F,H,W),np.float32)
def flame(a,x,y,k,b,f,sd):
    q=int(30*k+6);bb=(slice(max(0,int(y)-q),min(H,int(y)+q)),slice(max(0,int(x)-q),min(W,int(x)+q)))
    if bb[0].stop<=bb[0].start or bb[1].stop<=bb[1].start:return
    fk=1+.12*math.sin(TAU*(5*f/F)+sd)+.08*math.sin(TAU*(11*f/F)+sd*2);dx,dy_=X[bb]-x-.8*k*math.sin(TAU*3*f/F+sd)*cl((y-Y[bb])/(9*k)),Y[bb]-y;w1,h1=max(1.,2.5*k),max(1.3,6.6*k*fk);a[bb]+=b*fk*(1.10*np.exp(-(dx/w1)**2-((dy_)/h1)**2)+.17*np.exp(-np.hypot(dx,dy_)/(8.5*k+1)))
for f in range(F):
    for i,(x,y,k) in enumerate(PRI):
        an=TAU*(f/F)-i*.30;cx,cy=x+15*k*math.cos(an),y-6*k+13*k*math.sin(an);sh=k
        for a,b,z in((0,0,1.),(-5.5,4.5,.8),(5.5,4.5,.8),(-10,9.5,.72),(0,9.5,.8),(10,9.5,.72)):flame(LP[f],cx+a*sh,cy+b*sh,k*.92*z+.12,.95,f,i*2+a)
        for tr in range(1,7):flame(LP[f],x+15*k*math.cos(an-tr*.10),y-6*k+13*k*math.sin(an-tr*.10)+4*k,k*1.2+.15,.10*(1-tr/7),f,i)
        # its light on the water: a broken column under it
        ix=int(np.clip(x,0,W-1));wy=WL[ix];yr=wy+(wy-cy)*.86;b=(slice(int(wy)+1,min(H,int(yr+90*k))),slice(max(0,int(x-26*k-3)),min(W,int(x+26*k+4))))
        if x<W:d=Y[b]-yr;sw=X[b]-cx-4*k*np.sin(Y[b]/(5*k+1)-TAU*2*f/F);LP[f][b]+=.34*np.exp(-(sw/(7*k+1.2))**2)*np.exp(-np.abs(d)/(58*k+4))*WATER[b]*(.35+.65*(np.sin(Y[b]/(2.6*k+.8)+TAU*3*f/F+i)*.5+.5))
    for i,(x,y,k) in enumerate(BL):
        flame(LP[f],x,y,k,.92,f,i*1.7);b=(slice(int(y+4*k),min(H,int(y+70*k+8))),slice(max(0,int(x-14*k-3)),min(W,int(x+14*k+4))));d=Y[b]-y;sw=X[b]-x-2.4*k*np.sin(d/(5*k+.8)-TAU*3*f/F+i);LP[f][b]+=.42*np.exp(-(sw/(3.6*k+.8))**2)*np.exp(-d/(30*k+2))*(.3+.7*(np.sin(d/(2.6*k+.6)+TAU*4*f/F+i)*.5+.5))*WATER[b]
LP-=.022*(1-np.exp(-LP/.022));np.clip(LP,0,1.7,out=LP);mx=LP.max(0);lm=mx>.006;A=LP[:,lm].T;print('flames',lm.mean(),round(time.time()-T0),flush=True)
np.savez('out/ghat.npz',N=N,G=G_,V=V,SM=SM,A0=LP[0],AMP=AMP);o=N+G_*.45+V*1.0;v=LP[7];o=o*(1-SM[...,None]*.5)+(SM*.30)[...,None]*c3(.55,.34,.24);show(o+np.stack([1.9*v**1.15,.95*v**1.35,.32*v**2.],-1),'ghat')
if len(sys.argv)<2:
    p=Pack(dict(N=N,G=G_,V=V),[(N+G_*.5+V,1.),(G_,.45),(V,.75),(N*1.5,.4)]);ss=(SD*(SKY>.6)>.006)&~lm;SD*=SKY;p.stars(ss,SD,SP,1);w_=(AMP>.05)&~lm&~ss;p.wave(w_,AMP,PHI,17500,0,2.4,1)
    sk=(SM>.03)&~lm&~ss&~w_;SPH=(noise(150,90,120,3)*9+X*.012-Y*.02).astype(np.float32);p.wave(sk,SM,SPH,13000,3,1.6,1);re=~w_&~lm&~ss&~sk;p.wave(re,AMP*0,PHI*0,19500,0);p.loop(lm,A,13500,2,'flames',1.8,w=.7,base=1.,dims=20);p.save('ghat')
