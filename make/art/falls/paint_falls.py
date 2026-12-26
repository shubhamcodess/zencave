import sys;sys.path.insert(0,'../cave')
import numpy as np, math
import lib
from lib import *
from rock import *
from numba import njit, prange
R=lib.R
N=np.random.default_rng(17)
# Two lights are painted side by side: M under the moon, D at sunrise.
MOON,SUN=c3(.40,.58,.86),c3(1.,.58,.33)
S2=2
@njit(parallel=True,cache=True)
def cliff(H,W,S2):
    n=H*S2;m=W*S2;o=np.zeros((n,m,5),np.float32)
    for a in prange(n):
        for b in range(m):
            x=b/S2/130.;y=-(float(a)/S2/130.);xx=b/S2;yy=a/S2
            wx=(fb(x*.8,y*.8,1.,301,3)-.5)*1.4;wy=(fb(x*.8,y*.8,5.,302,3)-.5)*1.2
            but=ridge(x*.55+wx*.5,y*.13,2.,303,3)
            f1,e1,i1=facet(x*1.0+wx*.4,y*.62+wy*.3,2.5,304,.8);f2,e2,i2=facet(x*2.6+wx,y*1.5,3.5,305,.9);f3,e3,i3=facet(x*7.+wx*2,y*4.6,4.5,306,.9)
            t=(y+x*.10+(fb(x*1.2,y*1.2,3.,307,3)-.5)*.6)*2.3;q=math.floor(t);fr=t-q
            led=vn(q*7.7,1.,1.,308)*(1-sst(fr,.70,1.))+vn(q*7.7+7.7,1.,1.,308)*sst(fr,.70,1.)
            # the gorge: stone falls back towards the water
            d=abs(xx-800-14*math.sin(yy/90.));g=sst(d,40.,330.)
            hh=but*.55+f1*.55+f2*.20+f3*.05+led*(.10+.36*sst(fb(x*.9,y*.9,9.,311,3),.42,.62))+fb(x*11,y*11,1.,309,4)*.05+g*1.5
            o[a,b,0]=hh;o[a,b,1]=min(e1,e2*.8);o[a,b,2]=i2;o[a,b,3]=led;o[a,b,4]=fb(x*3.2,y*.35,7.,310,4)
    return o
C=cliff(H,W,S2);h=C[...,0]
gy,gx=np.gradient(h,1/(130*S2));nz=.85;nl=np.sqrt(gx*gx+gy*gy+nz*nz);nx,ny,nn=-gx/nl,-gy/nl,nz/nl
half=lambda a:a.reshape(H,S2,W,S2).mean((1,3))
def lam(l,wrap=.12):
    l=np.array(l,float);l/=np.linalg.norm(l);return half(np.clip((nx*l[0]+ny*l[1]+nn*l[2])*(1-wrap)+wrap,0,None))
lm,ld,up=lam((.55,-.62,.45)),lam((-.70,-.42,.42)),lam((0,-1,.35),.3)
h1=half(h);ao=1.
for r,k in((3,.9),(9,.8),(28,.6),(80,.4)):ao=ao*np.clip(1-k*np.maximum(G(h1,r)-h1,0)*130/r*.55,.15,1)
led,ste,idv=half(C[...,3]),half(C[...,4]),half(C[...,2])
mixc=lambda a,b,t:a+(b-a)*t[...,None]
rock=mixc(c3(.115,.125,.140),c3(.205,.160,.125),sm(noise(210,150,320,4),.38,.62));rock=mixc(rock,c3(.27,.20,.135),.7*sm(led,.6,.85));rock=mixc(rock,c3(.05,.055,.062),.65*sm(ste,.52,.36))
rock*=(.75+.5*idv)[...,None]*(.8+.4*noise(12,9,321,4))[...,None]
moss=sm(up,.72,.93)*sm(noise(46,34,322,4),.42,.60)*.9;rock=mixc(rock,c3(.040,.082,.038),moss)
# ---- where the water runs
cx1=lambda y:800+10*np.sin(y/70)+4*np.sin(y/23)
LIP,MID,POOL=338,566,806
def fallmask(yc,x0,w0,w1,y0,y1,sd,sag=0,jag=0):
    y0=y0+sag*np.abs((X-x0)/w0)**2.2+jag*(noise(26,900,sd+7,3)[300][None]-.5)*2
    v=np.clip((Y-y0)/(y1-y0),0,1);w=w0+(w1-w0)*v**.8+(noise(900,60,sd,3)-.5)*22*v+(noise(900,22,sd+1,2)-.5)*4
    c=x0+9*np.sin((Y-y0)/60)*v+(noise(900,150,sd+2,2)-.5)*24*v
    return (X-c)/np.maximum(w,3),v,(Y>=y0)&(Y<=y1)
F1=fallmask(0,801,44,62,LIP,MID+14,330,5,3);F2=fallmask(0,808,82,124,MID-12,POOL+4,340,26,9)
wetd=np.zeros((H,W),np.float32)
for u,v,on in(F1,F2):wetd=np.maximum(wetd,np.exp(-np.maximum(np.abs(u)-1,0)*1.1)*on)
wetd=G(wetd,14);rock*=(1-.55*wetd)[...,None]
# ---- sky
v=cl(Y/420)[...,None]
M=c3(.0045,.0105,.030)*(1-v)+c3(.020,.050,.088)*v**1.3
mx,my=1168,128;md=np.hypot(X-mx,Y-my)
neb=noise(260,120,350,6,.58);M=M+(sm(neb,.45,.8)*.012*(1-v[...,0]))[...,None]*c3(.7,.85,1.3)
M=M+(.060*np.exp(-md/70)+.020*np.exp(-md/260))[...,None]*c3(.72,.86,1.)
cloud=sm(noise(380,44,351,5,.55),.48,.74)*np.exp(-((Y-215)/110)**2)
M=M+(cloud*(.010+.075*np.exp(-md/190)))[...,None]*c3(.75,.88,1.)
D=c3(.095,.155,.300)*(1-v)**1.2+c3(.62,.34,.20)*v**1.6+c3(.26,.13,.15)*(4*v*(1-v))*.5
D=D*(1.12-.30*X/W)[...,None]+(cloud*.55)[...,None]*c3(1.,.50,.36)
disc=cl((31-md)/1.6);mar=.72+.42*noise(20,18,352,4);M=M*(1-disc[...,None])+(disc*mar*1.25)[...,None]*c3(.95,.97,.90)
D=D*(1-.0*disc[...,None])+(disc*mar*.10)[...,None]
occ=disc.copy();F0=np.zeros((H,W,3),np.float32)
def put(m,a,b):
    global M,D,occ
    occ=np.maximum(occ,m);m=m[...,None];M=M*(1-m)+a*m;D=D*(1-m)+b*m
def haze(k,a=c3(.024,.058,.092),b=c3(.52,.30,.215)):
    global M,D
    k=cl(k)[...,None];M=M*(1-k)+a*k;D=D*(1-k)+b*k
xs=np.arange(W)
def ridgeline(y0,amp,sd,jag=8):return y0-amp*G(np.random.default_rng(sd).random(W+400),46)[200:-200]*0-amp*(noise(300,900,sd,3)[400]-.5)*2-(noise(24,900,sd+1,4)[400]-.5)*jag
for yy,amp,sd,a,b in((262,60,360,(.021,.049,.080),(.44,.27,.235)),(300,46,363,(.016,.037,.060),(.30,.185,.17))):
    m=cl(Y-ridgeline(yy,amp,sd)[None]);put(m,c3(*a)*(.8+.4*noise(50,30,sd))[...,None],c3(*b)*(.8+.4*noise(50,30,sd))[...,None]);haze(.55*sm(Y,yy,yy+90)*m)
def trees(t,a,b,rimm,rimd,wide=.2):
    im,d=new()
    for x,y,q in t:fir(d,x,y,q,wide)
    m,s=fin(im);k=(.35+1.15*s)[...,None]
    gxs=cl((G(s,1.2)-G(s,5))*3+.3)
    put(m,c3(*a)*k+(gxs*s*rimm)[...,None]*MOON*c3(.6,1.1,.9),c3(*b)*k+(gxs*s*rimd)[...,None]*SUN*c3(.8,1.05,.6))
top=lambda x:236+58*math.exp(-((x-800)/118)**2)*1.75-46*min(1,abs(x-800)/700)+16*math.sin(x/97)+9*math.sin(x/41)
trees(sorted([(x+R.uniform(-9,9),322+R.uniform(-4,6),R.uniform(46,88)) for x in range(610,1000,13)],key=lambda q:q[1]),(.0135,.032,.050),(.165,.115,.105),.03,.16)
haze(.40*np.exp(-((Y-318)/30)**2)*(.5+noise(200,40,371,3)))
def bank(dy,h0,h1,gap,a,b,rm_,rd,st):
    t=[]
    for x in np.arange(-40,W+40,st):
        x=x+R.uniform(-st*.45,st*.45)
        if abs(x-800)<gap*R.uniform(.8,1.2):continue
        t.append((x,top(x)+dy+R.uniform(-3,9),R.uniform(h0,h1)*(.62+.6*min(1,abs(x-800)/560))))
    trees(sorted(t,key=lambda q:q[1]),a,b,rm_,rd)
bank(14,70,130,92,(.0088,.022,.032),(.082,.066,.058),.035,.17,17)
# ---- the wall of stone
prof=np.array([top(x) for x in xs])+6*(noise(18,900,372,4)[300]-.5)*2
wall=cl(Y-prof[None]);wall*=1.
sh=np.exp(-((X-800)/210)**2)*sm(Y,300,420)     # the gorge sits in shade
kM=(lm**1.25*ao*.62*(1-.40*sh))[...,None]*MOON+(up*ao*.075)[...,None]*c3(.5,.8,1.2)+.010*ao[...,None]*c3(.5,.8,1.)
kD=(ld**1.2*ao*1.55*(1-.55*sh))[...,None]*SUN+(up*ao*.26)[...,None]*c3(.62,.70,1.0)+.050*ao[...,None]*c3(.9,.7,.75)
put(wall,rock*kM,rock*kD)
bank(10,54,118,86,(.0050,.0135,.0190),(.040,.040,.031),.05,.22,29)
# small firs that found a hold on the ledges
lt=[]
for x,y,q in((300,430,64),(352,520,52),(230,560,70),(498,470,50),(560,610,44),(1120,455,62),(1210,560,70),(1302,470,58),(1050,600,42),(1405,590,74),(430,650,48),(1168,680,50),(150,440,80),(1480,430,84)):lt.append((x,y,q*1.25))
trees(lt,(.0048,.0130,.0170),(.034,.036,.027),.07,.28,.23)
# ---- water in the air: soft veil in the gorge, plume over the pool
haze(.30*np.exp(-((X-800)/150)**2-((Y-MID)/60)**2)*(.6+.6*noise(90,60,373,4)),c3(.075,.125,.175),c3(.52,.37,.30))
haze(.62*np.exp(-((X-808)/250)**2-((Y-POOL+18)/62)**2)*(.55+.7*noise(110,60,374,4)),c3(.090,.150,.205),c3(.66,.46,.36))
# ---- boulders at the foot
@njit(parallel=True,cache=True)
def bould(H,W,cx,cy,rx,ry,sd):
    o=np.zeros((H,W,4),np.float32)
    for a in prange(max(0,int(cy-ry*1.6)),min(H,int(cy+ry*1.3))):
        for b in range(max(0,int(cx-rx*1.4)),min(W,int(cx+rx*1.4))):
            x=(b-cx)/rx;y=(a-cy)/ry;f,e,i=facet(b/rx*1.1+sd,a/ry*.9,sd*1.3,401,.8);f2,e2,i2=facet(b/rx*3.1+sd,a/ry*2.6,sd,402,.9)
            r=x*x+y*y*(1. if y<0 else 2.2)+(.35-f)*.5+(vn(b/rx*2.,a/ry*2.,sd,403)-.5)*.3
            o[a,b,0]=max(0.,min(1.,(1-r)*rx*.35));o[a,b,1]=math.sqrt(max(0.,1.02-r))*1.+f*.35+f2*.10
            o[a,b,2]=i2
    return o
def rock1(cx,cy,rx,ry,sd,dk=1.):
    o=bould(H,W,cx,cy,rx,ry,sd);m,hh=o[...,0],G(o[...,1],.7);q=1./rx
    y0,y1=max(0,int(cy-ry*1.7)),min(H,int(cy+ry*1.4));gy,gx=np.gradient(hh);gx,gy=gx*rx,gy*ry;l=np.sqrt(gx*gx+gy*gy+1)
    L=lambda a:(lambda a:np.clip((-gx*a[0]-gy*a[1]+a[2])/l,0,None))(np.array(a)/np.linalg.norm(a))
    t=(c3(.085,.090,.098)*(.7+.5*o[...,2])[...,None])*dk;wl=sm((cy+ry*.55-Y)/ry,-.1,.35)
    mo=sm(-gy/l,.45,.8)*sm(noise(22,16,410+int(sd*7)%50,3),.45,.62);t=t*(1-mo[...,None]*.85)+c3(.034,.070,.032)*mo[...,None]*.85
    put(m,t*((L((.55,-.62,.45))**1.2*.62)[...,None]*MOON+(L((0,-1,.4))*.06+.012)[...,None]*c3(.5,.8,1.2))*(.35+.65*wl)[...,None],t*((L((-.7,-.42,.42))**1.2*1.6)[...,None]*SUN+(L((0,-1,.4))*.30+.06)[...,None]*c3(.65,.7,1.))*(.35+.65*wl)[...,None])
for i,(a,b,c,d) in enumerate(((548,812,66,40),(470,826,48,28),(1062,814,72,42),(1140,832,54,30),(618,828,34,20),(998,832,36,20),(388,824,60,34),(1230,826,66,36),(300,832,70,38),(1330,834,74,40))):rock1(a,b,c,d,3.7+i*2.31)
M0,D0,OCC0=M.copy(),D.copy(),occ.copy()
# ---- the pool
shore=812+7*(noise(120,900,420,3)[500]-.5)*2
wm=sm(Y,shore[None]-1.,shore[None]+1.5)
# things nearest to us, kept apart
M=np.zeros_like(M0);D=np.zeros_like(D0);occ=np.zeros((H,W),np.float32);M0_,D0_=M0,D0
for i,(a,b,c,d) in enumerate(((120,985,150,76),(1500,980,160,84),(330,1008,96,44),(1290,1012,84,40))):rock1(a,b,c,d,31.7+i*3.1,.55)
def bigfir(x,b,h,w):
    trees([(x,b,h)],(.0022,.0066,.0090),(.0135,.0165,.0125),.055,.26,w)
bigfir(62,1010,850,.17);bigfir(1546,1015,900,.17);bigfir(196,1012,560,.19);bigfir(1420,1012,500,.19)
exec(open('../forest/paint.py').read().split('def ferns():')[1].join(['def ferns():','']).split('def kuw(')[0].replace("over(m,","FM=(m,"  ).replace("FM=(m,c3(.0022,.0066,.0072)*(.25+1.7*s)[...,None],(fall(300,1.1)*.085*(s*1.5)**2)[...,None]*WARM*c3(.55,1.15,.5))\n    return m","return m,s"))
m,s=ferns();put(m,c3(.0030,.0088,.0100)*(.25+1.7*s)[...,None]+(s**2*.010)[...,None]*MOON,c3(.018,.026,.014)*(.25+1.7*s)[...,None]+(s**2*.06)[...,None]*SUN*c3(.8,1.1,.5))
fM,fD,cov=M,D,occ
# lay the paint down in dabs
def dab(a,b,k=3):
    lib.A,lib.F=a,b;lib.kuw(k);return lib.A,lib.F
M0,D0=dab(M0,D0,3)
np.savez('falls.npz',M=M0.astype(np.float32),D=D0.astype(np.float32),fM=fM.astype(np.float32),fD=fD.astype(np.float32),cov=cov.astype(np.float32),occ=OCC0.astype(np.float32),wm=wm.astype(np.float32),shore=shore.astype(np.float32),
  u1=F1[0].astype(np.float32),v1=F1[1].astype(np.float32),o1=F1[2],u2=F2[0].astype(np.float32),v2=F2[1].astype(np.float32),o2=F2[2])
from PIL import Image
k=(1-cov)[...,None]
Image.fromarray((np.concatenate([enc(M0*k+fM)[::2,::2],enc(D0*k+fD)[::2,::2]],1)*255).astype(np.uint8)).save('dry.jpg',quality=90)
