"""Cave drawings of our own: a few cut into the stone, a few in red earth. Each returns a 512 x 512 picture, 0..1."""
import numpy as np, math
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, map_coordinates
N=512;S=2
class Pen:
    def __init__(s,seed):s.im=Image.new('L',(N*S,N*S),0);s.d=ImageDraw.Draw(s.im);s.r=np.random.default_rng(seed)
    def line(s,pts,w=16):
        pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))];n=max(8,int(L[-1]/5));t=np.linspace(0,L[-1],n)
        x,y=np.interp(t,L,pts[:,0]),np.interp(t,L,pts[:,1]);k=9;q=lambda v:np.convolve(np.pad(v,k,mode='edge'),np.ones(5)/5,'same')[k:-k]
        jx,jy=[G(s.r.normal(size=n)*7,3) for _ in range(2)];ww=w*(1+.30*G(s.r.normal(size=n)*2.2,4))
        for a,b,c in zip(q(x)+jx,q(y)+jy,ww):s.d.ellipse([(a-c/2)*S,(b-c/2)*S,(a+c/2)*S,(b+c/2)*S],fill=255)
    def ring(s,x,y,r,w=16,a0=0,a1=2*math.pi):s.line([(x+r*math.cos(a),y+r*math.sin(a)) for a in np.linspace(a0,a1,60)],w)
    def fill(s,pts):s.d.polygon([(x*S,y*S) for x,y in pts],fill=255)
    def dot(s,x,y,r):s.d.polygon([((x+r*(1+.12*s.r.normal())*math.cos(a))*S,(y+r*(1+.12*s.r.normal())*math.sin(a))*S) for a in np.linspace(0,6.28,11)[:-1]],fill=255)
    def out(s):return np.asarray(s.im.resize((N,N),Image.LANCZOS),np.float32)/255
curve=lambda *p:[tuple(sum(math.comb(len(p)-1,i)*(1-t)**(len(p)-1-i)*t**i*np.array(q) for i,q in enumerate(p))) for t in np.linspace(0,1,26)]
def spiral(p):p.line([(256+(14+10.6*a)*math.cos(a),256+(14+10.6*a)*math.sin(a)) for a in np.linspace(0,19.3,300)],19)
def rings(p):
    for r in(38,88,140,194):p.ring(256,256,r,19)
    p.dot(256,256,13);p.line([(256,256),(256,470)],17)
def sun(p):
    p.ring(256,256,86,20);p.ring(256,256,34,15)
    for i in range(14):
        a=i/14*2*math.pi+.1;q=205+22*(i%2);p.line([(256+118*math.cos(a),256+118*math.sin(a)),(256+q*math.cos(a),256+q*math.sin(a))],17)
def deer(p,x=0,y=0,k=1,w=17):
    T=lambda L:[(256+(a-256)*k+x,256+(b-256)*k+y) for a,b in L]
    p.line(T(curve((120,262),(180,216),(290,228),(346,214))),w*1.25);p.line(T(curve((120,262),(170,330),(280,318),(340,262))),w*1.25)
    p.line(T(curve((346,214),(376,190),(384,168),(392,150))),w*1.2);p.line(T(curve((340,262),(380,230),(400,200),(408,176))),w*1.1);p.line(T([(392,150),(442,170),(408,180)]),w)
    for a,b,c in((146,282,-14),(172,300,4),(306,292,-6),(330,276,14)):p.line(T([(a,b),(a+c,b+58),(a+c*.3,b+122)]),w)
    p.line(T(curve((394,150),(372,96),(330,86),(308,56))),w*.8);p.line(T(curve((402,150),(420,96),(396,66),(404,30))),w*.8)
    for a,b,c,d in((356,108,340,64),(334,88,302,92),(410,98,446,72),(402,72,372,46)):p.line(T([(a,b),(c,d)]),w*.7)
    p.line(T([(120,262),(98,284)]),w*.8)
def elephant(p):
    p.line(curve((116,300),(108,166),(240,140),(330,166)),22);p.line(curve((330,166),(392,160),(420,214),(404,262)),22);p.line(curve((404,262),(420,340),(396,392),(430,412)),20)
    p.line(curve((376,262),(384,330),(360,380),(370,412)),17);p.line(curve((330,176),(284,196),(292,276),(342,268)),17)
    p.line([(116,300),(122,430),(172,430),(178,338)],20);p.line(curve((178,338),(230,356),(270,350),(300,330)),20);p.line([(300,330),(300,430),(350,430),(356,300)],20)
    p.line(curve((116,250),(84,270),(88,320),(76,344)),12);p.line(curve((384,286),(410,318),(446,316),(466,292)),13);p.dot(366,214,8)
def fish(p):
    p.line(curve((90,256),(190,150),(330,160),(410,256)),19);p.line(curve((90,256),(190,362),(330,352),(410,256)),19);p.line([(410,256),(472,196),(456,256),(472,318),(410,256)],17);p.dot(146,242,10)
    for x in(196,240,284,328):p.line(curve((x,196+abs(x-240)*.1),(x+24,236),(x+24,276),(x,318-abs(x-240)*.1)),12)
def lotus(p):
    for i in range(12):
        a=i/12*2*math.pi;c,s=math.cos(a),math.sin(a);q=lambda u,v:(256+u*c-v*s,256+u*s+v*c);p.line(curve(q(62,0),q(104,-62),q(168,-46),q(206,0)),15);p.line(curve(q(62,0),q(104,62),q(168,46),q(206,0)),15)
    p.ring(256,256,52,16);p.ring(256,256,232,15)
    for i in range(7):a=i/7*6.28;p.dot(256+26*math.cos(a),256+26*math.sin(a),6)
def wave(p):
    for j in range(5):p.line([(30+x,140+j*58+26*math.sin(x/38+j*.7)) for x in range(0,452,6)],16)
def rain(p):
    p.line(curve((96,190),(110,80),(400,80),(416,190)),19);p.line([(96,190),(416,190)],17);p.line(curve((150,186),(180,130),(330,130),(362,186)),13)
    for i in range(6):
        x=122+i*54
        for j in range(3):p.line([(x+(j%2)*18,228+j*76),(x-10+(j%2)*18,268+j*76)],13)
def moons(p):
    y=256
    for i,k in enumerate((-.8,-.35,1,.35,.8)):
        x=66+i*95;p.ring(x,y,36,11)
        if i==2:p.dot(x,y,24)
        else:p.line([(x+(36 if i<2 else -36)*0+ (1 if i<2 else -1)*(-k if k>0 else k)*0+(1 if i<2 else -1)*(8+abs(k)*18)*math.cos(a),y+36*math.sin(a)) for a in np.linspace(-1.5,1.5,30)],10)
    p.line([(30,340),(482,340)],9);p.line([(30,176),(482,176)],9)
def bird(p):
    p.line(curve((60,220),(150,120),(220,150),(256,250)),19);p.line(curve((256,250),(292,150),(362,120),(452,220)),19);p.line(curve((60,220),(160,190),(210,230),(256,310)),15);p.line(curve((452,220),(352,190),(302,230),(256,310)),15)
    p.line([(256,250),(256,360)],20);p.line([(256,360),(214,424)],14);p.line([(256,360),(256,436)],14);p.line([(256,360),(298,424)],14);p.line([(256,250),(272,200)],16)
def tree(p):
    def br(x,y,a,l,w,n):
        X,Y=x+l*math.cos(a),y+l*math.sin(a);p.line(curve((x,y),(x+l*.5*math.cos(a+.2),y+l*.5*math.sin(a+.2)),(X,Y)),w)
        if n:
            for s in(-1,1):br(X,Y,a+s*(.42+.12*p.r.random()),l*.72,w*.8,n-1)
        else:p.dot(X,Y,11)
    br(256,470,-math.pi/2,118,22,4);p.line([(170,474),(342,474)],16)
def man(p,x,y,h,arm=0,leg=0,w=13):
    p.dot(x,y-h,h*.10);p.line([(x,y-h*.88),(x+leg*h*.04,y-h*.42)],w*1.25)
    p.line([(x+leg*h*.04,y-h*.42),(x+leg*h*.22+h*.05,y-h*.2),(x+leg*h*.26,y)],w);p.line([(x+leg*h*.04,y-h*.42),(x-leg*h*.18-h*.05,y-h*.2),(x-leg*h*.30-h*.06,y)],w)
    p.line([(x,y-h*.80),(x+h*.18,y-h*(.70+arm*.12)),(x+h*.32,y-h*(.62+arm*.42))],w*.85);p.line([(x,y-h*.80),(x-h*.18,y-h*(.70+arm*.10)),(x-h*.32,y-h*(.60+arm*.38))],w*.85)
def hunters(p):
    deer(p,96,-20,.56,12);man(p,70,330,120,.4,.9);p.line(curve((112,212),(128,260),(120,300),(104,326)),6)
    man(p,176,396,116,.2,1);p.line([(150,300),(270,330)],6);deer(p,130,160,.40,9)
def dance(p):
    for i in range(6):man(p,62+i*78,330+10*math.sin(i*2),150,.10,(-1)**i*.7)
    p.line([(20,372),(492,366)],8)
def hand(p): # a palm print: red all round is left to the painter, this is the palm itself
    p.fill([(180,300),(176,410),(214,462),(300,462),(344,404),(338,292),(260,270)])
    for (x,y),(a,b),w in(((196,310),(164,150),46),((240,290),(228,92),48),((286,290),(292,100),48),((324,304),(352,146),42),((334,384),(430,286),46)):p.line([(x,y),((x+a)/2,(y+b)/2),(a,b)],w)
def get(name,seed=1):
    p=Pen(seed);globals()[name](p);m=p.out()
    if name=='hand':
        g=np.random.default_rng(seed);n=G(g.random((N,N)),7);n=(n-n.min())/(n.max()-n.min());f=G(g.random((N,N)),1.3);f=(f-f.min())/(f.max()-f.min());m=np.clip(G(m,2)*(.35+1.0*n)*(.6+.8*f),0,1)
    return m
NAMES=['spiral','rings','sun','deer','elephant','fish','lotus','wave','rain','moons','bird','tree','hunters','dance','hand']
if __name__=='__main__':
    o=np.concatenate([np.concatenate([get(n,3)[::2,::2] for n in NAMES[i:i+5]],1) for i in(0,5,10)]);Image.fromarray((o*255).astype(np.uint8)).save('../shots/motifs.png')
