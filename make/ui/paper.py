"""The scroll: a sheet of rough old paper, the end that is still rolled up, the branch it hangs from, and the stones used on it."""
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
rng=np.random.default_rng(8);G=nd.gaussian_filter
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(W,H,gx,gy,seed,o=5):
    r=np.random.default_rng(seed);v=np.zeros((H,W));a=1.;s=0
    for i in range(o):
        w,h=max(2,int(W/gx)+3),max(2,int(H/gy)+3);g=r.random((h,w));yy=np.linspace(0,h-2.01,H);xx=np.linspace(0,w-2.01,W);v+=a*nd.map_coordinates(g,np.meshgrid(yy,xx,indexing='ij'),order=3,mode='nearest');s+=a;a*=.5;gx/=2;gy/=2
        if gx<1.5 and gy<1.5:break
    v/=s;return (v-v.min())/(v.max()-v.min())
c3=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(t) else t)
def fibres(W,H,n,seed,L=26):
    r=np.random.default_rng(seed);im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for i in range(n):
        x,y=r.random()*W,r.random()*H;a=r.random()*6.28;k=r.normal()*.12;p=[(x,y)]
        for j in range(int(L*r.uniform(.3,1))):a+=k;x+=math.cos(a)*2;y+=math.sin(a)*2;p.append((x,y))
        d.line(p,fill=int(r.uniform(40,150)))
    return np.asarray(im,np.float32)/255
def shade(h,k=1.):gx=nd.sobel(h,1);gy=nd.sobel(h,0);return 1+k*(-gx*.7-gy*.7)
def save(n,rgb,a,q=82):
    A=(np.clip(a,0,1)*255).astype(np.uint8);im=Image.fromarray(np.dstack([(np.clip(rgb,0,1)*255).astype(np.uint8),A]),'RGBA');im.save(f'../../look/{n}.webp',quality=q,alpha_quality=90,method=6);im.save(f'../shots/ui_{n}.png')
def tone(W,H,seed):
    """old paper: colour, stains, fibres"""
    base=mix(c3('#c4a26d'),c3('#d9bf8d'),noise(W,H,260,260,seed));base=mix(base,c3('#a37d4b'),sm(noise(W,H,150,190,seed+1),.58,.92)*.45);base=mix(base,c3('#e3cd9f'),sm(noise(W,H,210,160,seed+2),.6,.95)*.5)
    f=fibres(W,H,int(W*H/900),seed+3);g=fibres(W,H,int(W*H/1500),seed+4,14);base*=(1-.16*G(f,.5)+.10*G(g,.5))[...,None];base*=(1+(noise(W,H,5,5,seed+5,2)-.5)*.13+(np.random.default_rng(seed).random((H,W))-.5)*.05)[...,None]
    sp=np.zeros((H,W),np.float32);r=np.random.default_rng(seed+6)
    for i in range(int(W*H/26000)):
        x,y,s=r.random()*W,r.random()*H,r.uniform(1.2,4.5)*(3 if r.random()<.06 else 1);q=(slice(max(0,int(y-3*s)),int(y+3*s)),slice(max(0,int(x-3*s)),int(x+3*s)));yy,xx=np.mgrid[q[0].start:min(H,q[0].stop),q[1].start:min(W,q[1].stop)];sp[q]+=r.uniform(.15,.5)*np.exp(-((xx-x)**2+(yy-y)**2)/(s*s))
    return mix(base,c3('#6b431f'),np.clip(sp,0,.7))
def torn(W,H,seed,m=34,deep=26,top=True,bot=True):
    """how far each point is inside the torn edge, in pixels"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);r=np.random.default_rng(seed)
    e=lambda n,s:(noise(n,4,90,4,s,1)[1]-.5)*deep*1.1+(noise(n,4,28,4,s+1,2)[1]-.5)*deep*.75+(noise(n,4,7,4,s+2,2)[1]-.5)*deep*.36
    def bites(n,s,k):
        r=np.random.default_rng(s);o=np.zeros(n)
        for i in range(k):
            c=r.random()*n;w=r.uniform(9,30);d=r.uniform(.5,1.4)*deep;o+=d*np.clip(1-np.abs(np.arange(n)-c)/w,0,1)**.8
        return o
    L=m+e(H,seed)+bites(H,seed+9,max(2,H//330));R=m+e(H,seed+3)+bites(H,seed+10,max(2,H//330));d=np.minimum(X-L[:,None],W-1-X-R[:,None])
    if top:d=np.minimum(d,Y-(m*.6+e(W,seed+5))[None])
    if bot:d=np.minimum(d,H-1-Y-(m+e(W,seed+7)+bites(W,seed+11,3))[None])
    return d
def sheet(n,W,H,seed,**k):
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);p=tone(W,H,seed);d=torn(W,H,seed+40,**k)
    # creases from years of being rolled, and a few from being folded
    h=noise(W,H,220,40,seed+20,4)*7+noise(W,H,30,24,seed+21,3)*2.2;r=np.random.default_rng(seed+22);cr=np.zeros((H,W))
    y=60
    while y<H:
        a,b=r.uniform(-.025,.025),r.uniform(3,9);yy=Y-(y+a*(X-W/2)+b*np.sin(X/r.uniform(60,160)+r.random()*6));w=r.uniform(.6,1.);x0,x1=sorted(r.random(2)*W*1.5-W*.25);on=sm(X,x0-60,x0+60)*sm(-X,-x1-60,-x1+60)
        h+=-on*w*2.6*np.exp(-np.abs(yy)/2.2)+on*w*1.6*np.exp(-np.abs(yy-5)/6);cr+=on*w*np.exp(-np.abs(yy)/1.4);y+=r.uniform(70,190)
    for q in range(3):
        x=r.uniform(.15,.85)*W;s=r.uniform(-.16,.16);xx=X-(x+s*Y+6*np.sin(Y/90+q));on=sm(noise(W,H,900,260,seed+30+q,2),.45,.65);h+=-on*2.*np.exp(-np.abs(xx)/2.);cr+=on*.7*np.exp(-np.abs(xx)/1.3)
    p*=np.clip(shade(G(h,.8),.075),.72,1.22)[...,None];p=mix(p,c3('#7b5327'),np.clip(cr*.34,0,.6))
    # rings where something wet stood
    for(cx,cy,R0)in[(W*.80,H*.13,W*.17),(W*.16,H*.47,W*.12),(W*.70,H*.78,W*.21)]:
        an=np.arctan2(Y-cy,X-cx);dd=np.hypot(X-cx,Y-cy)-R0*(1+.05*np.sin(3*an+cx)+.03*np.sin(7*an));p=mix(p,c3('#8a5e2f'),.30*np.exp(-(dd/3.2)**2)*(.4+.6*noise(W,H,90,90,int(cx)))+.085*(dd<0))
    # dark, brittle, here and there burnt towards the edge
    t=noise(W,H,120,120,seed+50,3);w=26+70*t**1.6;p=mix(p,c3('#7d5126'),np.clip(1-d/(w*1.7),0,1)**1.7*.62);b=sm(noise(W,H,200,200,seed+51,3),.52,.78);p=mix(p,c3('#2b170b'),np.clip(1-d/(8+30*b),0,1)**1.5*(.45+.5*b))
    rim=np.exp(-(d-2.2)**2/3.)*(1-b);p=mix(p,c3('#ecd9ad'),rim*.55)
    # small holes
    for i in range(5):
        side=r.random()<.5;cx=(r.uniform(.05,.11) if side else r.uniform(.89,.95))*W;cy=r.uniform(.1,.95)*H;s=r.uniform(3,8);dd=np.hypot(X-cx,(Y-cy)*r.uniform(.7,1.3))+2*np.sin(np.arctan2(Y-cy,X-cx)*3+i)-s;d=np.minimum(d,np.where(dd<14,dd,1e9));p=mix(p,c3('#2b170b'),np.exp(-np.clip(dd,0,99)/4)*.7)
    save(n,p,sm(d,-.6,.9))
def roll(n,W,H,seed):
    """what is still rolled up: a loose cylinder of the same paper, seen from the front"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);p=tone(W,H,seed);mid=H*.5+4*np.sin(X/190.);R=H*.40*(1+.04*np.sin(X/130.+1)+.05*(noise(W,H,120,400,seed+1,2)-.5));u=(Y-mid)/R
    e=lambda s:(noise(H,4,26,4,s,2)[1]-.5)*26+(noise(H,4,6,4,s+1,2)[1]-.5)*9
    L=20+e(seed+2)+10*np.abs(np.linspace(-1,1,H))**2;Rr=20+e(seed+4)+10*np.abs(np.linspace(-1,1,H))**2;d=np.minimum(np.minimum(X-L[:,None],W-1-X-Rr[:,None]),(1-np.abs(u))*R)
    li=np.sqrt(np.clip(1-u*u,0,1));lg=.20+.95*np.clip(li*.8-u*.42,0,1.15);p=p*lg[...,None]
    for v,k in((-.35,.6),(.22,.8),(.62,.7)):w=u-(v+.05*np.sin(X/83.+v*9)+.05*(noise(W,H,60,400,seed+int(v*50)+70,2)-.5));p=mix(p,c3('#2b170b'),k*np.exp(-np.abs(w)/.03)*.75);p=p*(1+.16*np.exp(-np.abs(w+.05)/.03))[...,None]
    # the ends: rings of paper
    for s in(0,1):
        x=X if s==0 else W-1-X;en=np.exp(-np.clip(x-30,0,99)/12);p=mix(p,c3('#2b170b'),en*(.35+.35*(np.sin(np.abs(u)*20)>.1)))
    p=mix(p,c3('#2b170b'),np.clip(1-d/9,0,1)**1.4*.6);save(n,p,sm(d,-.6,.9))
def twig(n,W,H,seed):
    """the branch, tied on with twine"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);r=np.random.default_rng(seed);mid=H*.52+7*np.sin(X/210.+.6)+4*np.sin(X/77.)+3*(noise(W,H,40,900,3,2)-.5);R=15+3*np.sin(X/160.)+5*(noise(W,H,46,900,5,3)-.5)
    for kx in(W*.23,W*.61,W*.86):R+=5*np.exp(-((X-kx)/13)**2)
    u=(Y-mid)/R;bark=noise(W,H,34,3.2,7,4);p=mix(c3('#1c110a'),c3('#80593a'),bark**1.3);li=np.clip(np.sqrt(np.clip(1-u*u,0,1))*.75-u*.55,0,1.2);p=p*(.25+1.05*li)[...,None];end=np.minimum(X-(9+4*np.sin(Y*.9)),W-1-X-(9+4*np.sin(Y*.7+2)));d=np.minimum((1-np.abs(u))*R,end)
    for kx in(W*.23,W*.61):dd=np.hypot((X-kx)/1.5,(Y-mid))-3;p=mix(p,c3('#120a05'),np.exp(-np.clip(dd,0,40)/2.2)*.8)
    a=sm(d,-.6,.9)
    # a small side shoot
    im=Image.new('L',(W*2,H*2),0);dr=ImageDraw.Draw(im);x0=W*.86;y0=H*.52
    for i in range(30):t=i/29;x=x0+46*t;y=y0-34*t**.8;w=5.5*(1-t)+1.4;dr.ellipse([(x-w)*2,(y-w)*2,(x+w)*2,(y+w)*2],fill=255)
    s=np.asarray(im.resize((W,H),Image.BOX),np.float32)/255;q=mix(c3('#1c110a'),c3('#6f4b2f'),bark)*.7;p=mix(p,q,s*(1-a));a=np.maximum(a,s)
    # twine
    for cx in(W*.115,W*.885-34):
        for k in range(7):
            xc=cx+(k-3)*6.4+1.4*math.sin(k*3);v=(X-(xc+4*u))/3.1;m=sm(1-np.abs(v),0,.35)*sm(1.16-np.abs(u),0,.10);tw=.62+.38*np.sin((Y+X*.8)*1.05+k);p=mix(p,mix(c3('#5c4526'),c3('#c9ad78'),np.clip(tw*np.sqrt(np.clip(1-v*v,0,1))*(1-.35*u),0,1)),m);a=np.maximum(a,m)
        for j,(dx,l) in enumerate(((-9,25),(8,33))):
            xx=cx+dx+5*np.sin(Y/9.+j*2);v=(X-xx)/2.4;m=sm(1-np.abs(v),0,.4)*(Y>mid+R*.7)*sm(mid+R+l-Y,0,3);p=mix(p,mix(c3('#5c4526'),c3('#bfa36e'),.5+.5*np.sin((Y+X)*1.05)),m);a=np.maximum(a,m)
    save(n,p,a)
def pebble(n,W,H,seed,lo,hi,pw=2.6,band=0,flat=.55):
    """a river stone, lit from the upper left"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);x=(X-W/2+.5)/(W/2-3);y=(Y-H/2+.5)/(H/2-3);a=np.arctan2(y,x);k=1-(.05*np.sin(2*a+seed)+.045*np.sin(3*a+seed*2)+.012*np.sin(7*a))*(.30 if W>200 else 1);rr=(np.abs(x)**pw+np.abs(y)**pw)**(1/pw)/k*1.05
    z=np.sqrt(np.clip(1-rr**2.4,0,1))**flat;h=z*min(W,H)*.16+(noise(W,H,26,20,seed+1,4)-.5)*3.2;h=G(h,1.1);gx=nd.sobel(h,1)/8;gy=nd.sobel(h,0)/8;nz=1/np.sqrt(1+gx*gx+gy*gy);L=np.clip((-gx*-.45-gy*-.70)*-1*nz+.62*nz,0,1.6)
    L=np.clip(nz*(.62+.55*(gx+gy*1.3)),.10,1.5);c=mix(c3(lo),c3(hi),noise(W,H,60,34,seed+2,5));c*=(1+(np.random.default_rng(seed).random((H,W))-.5)*.16+(noise(W,H,3,3,seed+4,1)-.5)*.22)[...,None]
    if band:w=(y+.35*x+.10*np.sin(x*3))-.12;c=mix(c,c3('#cfc3ab'),np.exp(-(w/.055)**2)*.6*(.5+noise(W,H,20,20,9,2)))
    c=c*L[...,None]*1.25+(np.clip(L-1.02,0,1)*.35)[...,None];d=(1-rr)*min(W,H)/2;c*=(.45+.55*sm(d,0,7))[...,None];save(n,c,sm(d,-.4,1.),86)
def charcoal(n,W,H,seed):
    """one drag of burnt wood across rough paper"""
    Y,X=np.mgrid[0:H,0:W].astype(np.float64);mid=H/2+3.2*np.sin(X/120.+1)+1.6*np.sin(X/41.)+(noise(W,H,9,900,seed,2)-.5)*2;w=H*.20*(1+.35*np.sin(X/170.+2)+.6*(noise(W,H,30,900,seed+1,3)-.5));d=1-np.abs(Y-mid)/w;g=noise(W,H,3.2,2.6,seed+2,2);a=sm(d+.9*(g-.52),-.02,.34)*(.55+.45*noise(W,H,40,30,seed+3,3))*sm(X,2,16)*sm(W-X,2,16)
    dust=sm(noise(W,H,3,3,seed+5,1),.80,.95)*np.exp(-((Y-mid)/(H*.30))**2)*.35;save(n,np.broadcast_to(c3('#1d120b'),(H,W,3)),np.maximum(a,dust*sm(X,2,30)*sm(W-X,2,30)))
def rub(n,W,seed):
    """grain of the stone or paper, used to make drawn marks look rubbed on"""
    g=noise(W,W,4,4,seed,2);g=np.minimum(g,np.roll(g,W//2,1)*.5+.5);a=.42+.58*sm(g,.30,.52);save(n,np.ones((W,W,3)),a,70)
if __name__=='__main__':
    import sys
    sheet('paper',840,1720,11);roll('roll',860,104,31);twig('twig',900,132,5)
    pebble('pebble',84,68,3,'#6a625a','#b9ad9c',2.2,1);pebble('slab',360,124,7,'#4a423a','#7d7164',3.0,0,.38);charcoal('line',640,40,3);rub('rub',220,4)
