"""Scratches with a secret: one picture, 1024 square, holding everything on the walls that can be pressed. White is where stone was scraped away."""
import numpy as np, math, subprocess, io
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, map_coordinates as mc
S=4;TAU=2*math.pi
class Pen:
    def __init__(s,w,h,seed):s.w,s.h=w,h;s.im=Image.new('L',(w*S,h*S),0);s.d=ImageDraw.Draw(s.im);s.r=np.random.default_rng(seed)
    def line(s,pts,w=8,j=1.5,taper=True):
        """a scratch: the point wanders a little, bites and lifts; gone over twice"""
        pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
        for k in range(2):
            n=max(6,int(L[-1]/2));t=np.linspace(0,L[-1],n);x,y=np.interp(t,L,pts[:,0]),np.interp(t,L,pts[:,1]);x=x+G(s.r.normal(size=n),6)*j*2.6+s.r.normal()*.8*k;y=y+G(s.r.normal(size=n),6)*j*2.6+s.r.normal()*.8*k;ww=w*(.62 if k else 1)*(1+.55*G(s.r.normal(size=n)*2,3));u=t/L[-1]
            if taper:ww=ww*(.45+.55*np.minimum(1,np.minimum(u*9+.1,(1-u)*7+.05)))
            for a,b,c in zip(x,y,np.maximum(ww,1.1)):s.d.ellipse([(a-c/2)*S,(b-c/2)*S,(a+c/2)*S,(b+c/2)*S],fill=255)
    def ring(s,x,y,r,w=8,a0=0,a1=TAU,k=1.):s.line([(x+r*math.cos(a),y+r*k*math.sin(a)) for a in np.linspace(a0,a1+.12,48)],w)
    def out(s):return np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS),np.float32)/255
bz=lambda *p:[tuple(sum(math.comb(len(p)-1,i)*(1-t)**(len(p)-1-i)*t**i*np.array(q,float) for i,q in enumerate(p))) for t in np.linspace(0,1,18)]
# letters scratched by hand, each a few strokes; x 0..1, y 0 (foot) .. 1 (small letters) .. 1.7 (tall ones)
A={'s':[bz((.85,.86),(.50,1.12),(.08,.98),(.14,.70))+bz((.14,.70),(.30,.50),(.92,.56),(.86,.24))+bz((.86,.24),(.78,-.06),(.28,-.04),(.08,.16))],
'h':[[(.16,1.72),(.14,0)],bz((.15,.62),(.40,1.16),(.90,1.06),(.86,.52))+[(.86,.02)]],'u':[[(.12,1.),(.12,.40)]+bz((.12,.40),(.16,-.10),(.72,-.10),(.86,.38)),[(.86,1.02),(.88,0)]],
'b':[[(.14,1.72),(.14,.04)],bz((.14,.70),(.40,1.16),(1.0,1.0),(.92,.46))+bz((.92,.46),(.84,-.10),(.34,-.10),(.14,.18))],'a':[bz((.86,.78),(.60,1.14),(.04,1.02),(.08,.44))+bz((.08,.44),(.14,-.12),(.70,-.08),(.86,.34)),[(.87,1.0),(.89,0)]],
'm':[[(.08,1.0),(.08,0)],bz((.08,.66),(.22,1.14),(.52,1.1),(.52,.56))+[(.52,.02)],bz((.52,.66),(.68,1.14),(1.02,1.08),(1.0,.52))+[(1.0,0)]],'c':[bz((.88,.80),(.58,1.16),(.04,1.0),(.08,.46))+bz((.08,.46),(.16,-.12),(.70,-.08),(.90,.20))],
'o':[bz((.52,1.0),(-.02,.98),(-.04,.02),(.50,0))+bz((.50,0),(1.04,.02),(1.02,.98),(.50,1.02))],'d':[bz((.86,.72),(.58,1.14),(.02,1.0),(.08,.44))+bz((.08,.44),(.14,-.12),(.72,-.08),(.86,.32)),[(.88,1.74),(.88,0)]],'e':[[(.12,.54),(.88,.62)]+bz((.88,.62),(.84,1.10),(.20,1.14),(.10,.52))+bz((.10,.52),(.14,-.10),(.68,-.08),(.90,.18))]}
def handle():
    p=Pen(1024,256,3);x=258;r=np.random.default_rng(6);h=84
    for c in 'shubhamcodess':
        w=62 if c=='m' else 44;b=176+r.normal()*4;t=r.normal()*.05
        for st in A[c]:p.line([(x+u*w+(v*h*t),b-v*h*(.88+.0*t)) for u,v in st],10.5,1.3)
        x+=w+13+r.normal()*2
    p.line([(262,212),(520,218),(800,209),(x-6,214)],6.5,2.4);o=p.out()
    # GitHub's own mark, from their published icon set, scraped out rather than redrawn
    im=Image.open(io.BytesIO(open('github-mark.png','rb').read())).convert('RGBA').resize((190,190),Image.LANCZOS);m=np.asarray(im,np.float32)[...,3]/255;o[34:224,36:226]=np.maximum(o[34:224,36:226],m);return o
def steps():
    p=Pen(256,256,11);q=[(22,226)]
    for i in range(6):x,y=22+i*32,226-i*27;q+=[(x,y-27),(x+32,y-27)]
    p.line(q,9,1.);p.line([(214,64),(238,64)],9);p.line([(222,62),(221,18)],6);p.line([(221,20),(196,30),(221,40)],6)
    x,y=98,118;p.ring(x,y-34,8,7);p.line([(x,y-25),(x+3,y-2)],7);p.line([(x+3,y-2),(x-8,y+22)],6);p.line([(x+3,y-2),(x+16,y+8),(x+15,y+20)],6);p.line([(x+1,y-19),(x+20,y-28)],5.5);p.line([(x+1,y-18),(x-14,y-6)],5.5)
    for i in range(7):p.line([(20+i*34,238+(i%2)*3),(44+i*34,240)],4)
    return p.out()
def paper():
    p=Pen(256,256,12);p.line([(40,64),(38,236),(216,238),(218,62),(40,64)],9,1.);p.ring(128,38,17,7)
    for i in range(9):a=math.pi+i/8*math.pi;p.line([(128+24*math.cos(a),38+24*math.sin(a)),(128+36*math.cos(a),38+36*math.sin(a))],5)
    p.line([(58,88),(198,86)],13);p.line([(58,106),(160,107)],7)
    for y in(130,146,162,178,194,210):p.line([(58,y),(118,y+1)],5);y<170 or p.line([(136,y),(198,y+1)],5)
    p.line([(136,126),(198,126),(197,160),(137,161),(136,126)],5);p.line([(140,156),(158,138),(170,150),(180,142),(194,157)],4.5);return p.out()
def prompt():
    p=Pen(256,256,13);p.line([(46,72),(120,122),(48,174)],17,1.3);p.line([(136,180),(214,178)],16,1.2);p.line(bz((30,34),(128,8),(236,30),(232,120))+bz((232,120),(236,232),(140,228),(84,222))+[(50,246),(56,216)]+bz((56,216),(16,200),(14,60),(30,34)),7,1.6);return p.out()
def tally():
    p=Pen(256,256,14);r=np.random.default_rng(3)
    for row in range(3):
        for g in range(3):
            x,y=24+g*76,30+row*72
            for i in range(4):p.line([(x+i*13+r.normal(),y+r.normal()*2),(x+i*13+r.normal()*2,y+48+r.normal()*2)],6)
            p.line([(x-8,y+40),(x+50,y+8)],6)
    o=p.out();q=Pen(256,256,15)
    for row in range(3):
        for g in range(3):
            if (row,g)==(2,2):continue
            x,y=18+g*76,30+row*72
            for i in range(5):q.line([(x-6+r.normal()*3,y+6+i*10),(x+56+r.normal()*3,y-2+i*10+r.normal()*4)],3.4)
    p2=Pen(256,256,16);p2.ring(196,198,37,5);return np.maximum(np.maximum(o*np.where(np.arange(256)[:,None]*0+1,1,1),q.out()*.85),p2.out())
def compass():
    p=Pen(256,256,17);p.ring(116,116,88,10);p.ring(116,116,88,6,0,TAU,.36);p.line(bz((116,28),(58,74),(58,158),(116,204)),6);p.line(bz((116,28),(174,74),(174,158),(116,204)),6);p.line([(116,28),(116,204)],6)
    p.line([(150,146),(158,236),(180,212),(204,244),(220,232),(196,200),(228,192),(150,146)],9,1.);return p.out()
def porch():
    p=Pen(256,256,18);p.line([(24,122),(128,34),(232,120)],11,1.2);p.line([(48,106),(46,216)],9);p.line([(208,104),(210,216)],9);p.line([(24,218),(234,216)],9);p.line([(108,216),(107,158)]+bz((107,158),(110,132),(148,132),(150,158))+[(150,216)],7);p.ring(140,186,3,5);p.line([(66,140),(88,140),(88,164),(66,164),(66,140)],5.5);p.line([(170,140),(192,140),(192,164),(170,164),(170,140)],5.5)
    p.line([(178,72),(178,40),(194,40),(194,86)],7);p.line(bz((186,32),(170,20),(204,14),(188,0)),5);p.line(bz((114,220),(100,238),(70,240),(60,254)),5);p.line(bz((146,220),(150,238),(124,244),(118,254)),5);return p.out()
def eye():
    p=Pen(256,256,19);p.line(bz((14,132),(70,46),(186,46),(242,130)),11);p.line(bz((242,130),(186,214),(70,214),(14,132)),11);p.ring(128,130,49,8);p.line([(112,104),(112,157),(156,130),(112,104)],9,.8)
    for i in range(5):a=-2.35+i*.40;p.line([(128+92*math.cos(a)*1.05,132+84*math.sin(a)),(128+118*math.cos(a)*1.05,132+112*math.sin(a))],6)
    return p.out()
CELL=dict(handle=(0,0,1024,256),groundwork=(0,256,256,256),paper=(256,256,256,256),prompt=(512,256,256,256),tally=(768,256,256,256),compass=(0,512,256,256),porch=(256,512,256,256),eye=(512,512,256,256))
if __name__=='__main__':
    f=dict(handle=handle,groundwork=steps,paper=paper,prompt=prompt,tally=tally,compass=compass,porch=porch,eye=eye);o=np.zeros((1024,1024),np.float32)
    for k,(x,y,w,h) in CELL.items():
        m=f[k]();r=np.random.default_rng(len(k));dx,dy=[G(r.normal(size=(h,w)),1.6)*4.2 for _ in range(2)];yy,xx=np.mgrid[0:h,0:w];m=mc(m,[yy+dy,xx+dx],order=1);n=G(r.random((h,w)),(1.2,2.6));n=(n-n.min())/(n.max()-n.min());c=G(r.random((h,w)),6);c=(c-c.min())/(c.max()-c.min());o[y:y+h,x:x+w]=np.clip(m*(.62+.62*n)*(.70+.5*c),0,1);o[y:y+3,x:x+w]=0;o[y+h-3:y+h,x:x+w]=0;o[y:y+h,x:x+3]=0;o[y:y+h,x+w-3:x+w]=0
    Image.fromarray((o*255).astype(np.uint8)).convert('RGB').save('../../look/scratches.webp',quality=70,method=6);Image.fromarray((o[:768]*255).astype(np.uint8)).save('../shots/scratches.png')
