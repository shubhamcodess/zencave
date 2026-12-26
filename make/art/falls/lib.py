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
def kuw(r=3):
    global A,F
    L=np.log((A+F*.9).mean(-1)+.002);best=None;k=r+1
    lay=np.concatenate([A,F],-1);mv=np.stack([U(lay[...,i],k,mode='nearest') for i in range(6)],-1);m1=U(L,k,mode='nearest');va=U(L*L,k,mode='nearest')-m1*m1
    o=r//2+1;num=0;den=0
    for dy,dx in((-o,-o),(-o,o),(o,-o),(o,o)):
        v=np.roll(va,(dy,dx),(0,1));w=1/(v+1e-3)**4;num=num+np.roll(mv,(dy,dx),(0,1))*w[...,None];den=den+w[...,None]
    q=num/den;A=A*.30+q[...,:3]*.70;F=F*.30+q[...,3:]*.70
enc=lambda x:cl(1-np.exp(-3.0*np.maximum(x,0)))**(1/1.8)
