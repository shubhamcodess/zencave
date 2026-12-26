"""One room's wall as a height field r(z,theta) round a wandering centre line. Worn, lumpy, uneven stone with rough patches: nothing sharp.
Near both ends every noise and colour is taken from one shared piece of stone, so all rooms fit together without a seam."""
import numpy as np, math, time
from numba import njit, prange
from rock import *
import plan
from plan import L,PAD
Z0,Z1=-PAD,L+PAD
@njit(inline="always",cache=True)
def lk(z,K,c):
    n=len(K)
    if z<=K[0,0]:return K[0,c]
    for i in range(n-1):
        if z<K[i+1,0]:
            t=(z-K[i,0])/(K[i+1,0]-K[i,0]);t=t*t*(3-2*t);return K[i,c]+(K[i+1,c]-K[i,c])*t
    return K[n-1,c]
@njit(inline="always",cache=True)
def base(z,th,K):
    w=lk(z,K,2);h=lk(z,K,3);f=lk(z,K,4);c=math.cos(th);s=math.sin(th);v=h if s>0 else f*1.12;p=2.3 if s>0 else 3.6
    return (abs(c/w)**p+abs(s/v)**p)**(-1/p)
@njit(inline="always",cache=True)
def own(z):
    """0 in the shared stone at both ends, 1 in the room's own"""
    d=min(z,L-z);return sst(d,1.95,3.3)
@njit(inline="always",cache=True)
def lump(x,y,z,s,k):
    """rounded stones melted together: soft union of balls. about 0 in the seams, up to 1 on the crowns"""
    i=int(math.floor(x));j=int(math.floor(y));q=int(math.floor(z));a=0.
    for u in range(-1,2):
        for v in range(-1,2):
            for w in range(-1,2):
                g,h,l=i+u,j+v,q+w;dx=x-g-.15-.7*h3(g,h,l,s);dy=y-h-.15-.7*h3(g,h,l,s+1);dz=z-l-.15-.7*h3(g,h,l,s+2)
                d=(dx*dx+dy*dy+dz*dz)*(.75+.6*h3(g,h,l,s+3));a+=math.exp(-k*d)
    return 1+math.log(a+1e-9)/k
@njit(cache=True)
def stuff(x,y,z,th,cx):
    """how far the stone stands in from the plain tube here, and what it is like: d, rough, bed, worn, floor"""
    s=math.sin(th);floor=sst(-y,1.00,1.44);roof=sst(s,.35,.8)
    wx=(fb(x*.55,y*.55,z*.55,11,3)-.5)*1.6;wy=(fb(x*.55+9,y*.55,z*.55,12,3)-.5)*1.6;wz=(fb(x*.55,y*.55+5,z*.55,13,3)-.5)*1.6
    X,Y,Z=x+wx*.6,y+wy*.45,z+wz*.6
    big=(fb(x*.24,y*.24,z*.24,21,3)-.5)*2.6
    swell=lump(X*.46,Y*.40,Z*.46,31,4.5)-.62
    l1=lump(X*1.05,Y*.92,Z*1.05,41,5.)-.66
    l2=lump(X*2.7+wx,Y*2.3,Z*2.7,42,5.)-.66
    rough=sst(fb(x*.42+3,y*.42,z*.42,63,3),.50,.62);bed=sst(fb(x*.33,y*.5+7,z*.33,64,3),.54,.66)*(1-roof*.7);worn=sst(fb(x*.36,y*.36+2,z*.36+8,65,3),.55,.68)*(1-rough)
    t=(Y+X*.12+Z*.08+(fb(x*.9,y*.9,z*.9,51,3)-.5)*.6)*2.5;q=math.floor(t);fr=t-q
    led=(vn(q*7.7,3.3,1.1,52)-.5)*(1-sst(fr,.45,1.))+(vn(q*7.7+7.7,3.3,1.1,52)-.5)*sst(fr,.45,1.)
    sc=lump(X*1.7+4,Y*1.7,Z*1.35,71,4.)-.62
    fine=fb(x*8,y*8,z*8,72,4)-.5;chip=lump(x*6.5+wx*2,y*6.5,z*6.5+wy*2,73,7.)-.7;grit=fb(x*26,y*26,z*26,74,3)-.5
    wall=big*.50+swell*.62+l1*(.30-.14*worn)+l2*.085*(1-.8*worn)+led*.30*bed-sc*.13*worn+fine*(.035+.045*rough)+chip*.060*rough+grit*(.008+.010*rough)
    wall*=1-.30*roof
    mid=math.exp(-((x-cx*.72)/1.35)**2);g1=lump(x*1.3,0.,z*1.3,81,5.);g2=lump(x*4.6,.3,z*4.6,82,7.)
    flo=(fb(x*.4,2.,z*.4,83,3)-.5)*.46+max(0.,g1-.70)*.55*(1-.75*mid)+max(0.,g2-.80)*.16*(1-.6*mid)+fine*.018+grit*.006
    return wall,flo,rough,bed,worn,floor
@njit(parallel=True,cache=True)
def build(nz,nt,K,PP,PL,b_):
    """PP: the painting (x,y,z,yaw,w,h). PL: the pool (x,z,rx,rz), or rx 0"""
    R=np.zeros((nt,nz),np.float32);D=np.zeros((nt,nz),np.float32);F=np.zeros((nt,nz),np.float32);P=np.zeros((nt,nz,4),np.float32);off=40.+b_*23.7
    for a in prange(nt):
        th=(a+.5)/nt*2*math.pi;c=math.cos(th);s=math.sin(th)
        for b in range(nz):
            z=Z0+(b+.5)/nz*(Z1-Z0);r0=base(z,th,K);cx=lk(z,K,1);x=cx+c*r0;y=s*r0;m=own(z);zc=z if z<L/2 else z-L;w1=0.;f1=0.;q0=0.;q1=0.;q2=0.;floor=0.
            if m<1:w1,f1,q0,q1,q2,floor=stuff(x,y,zc,th,cx)
            if m>0:
                w2,f2,p0,p1,p2,floor=stuff(x,y,z+off,th,cx);w1+=(w2-w1)*m;f1+=(f2-f1)*m;q0+=(p0-q0)*m;q1+=(p1-q1)*m;q2+=(p2-q2)*m
            if PL[2]>0:
                ex=(x-PL[0])/PL[2];ez=(z-PL[1])/PL[3];pe=math.sqrt(ex*ex+ez*ez)+(fb(x*.8,1.,z*.8,84,3)-.5)*.5
                f1=f1-(1-sst(pe,.72,1.18))*.52+math.exp(-((pe-1.16)/.16)**2)*.05
            d=w1*(1-floor)+f1*floor;r=max(min(.35,r0*.5),r0-d*min(1.,r0/1.2))
            if PL[2]>0 and s<-.05 and pe<2.8:
                lim=(1.66-.035)/-s;r-=max(0.,r-lim)*sst(pe,1.02,1.2)*(1-sst(pe,2.1,2.8))   # beyond its edge the floor stays above the water
            # a flat place cut into the wall behind the painting, with the chisel marks still in it
            cut=0.
            if abs(z-PP[2])<3.6:
                nx=math.sin(PP[3]);nn=-math.cos(PP[3])
                if nx*c<-.05:
                    e0=(fb(z*1.1,y*1.1,b_*3.3,91,3)-.5)*.34;rp=(-.40-nn*(z-PP[2])-nx*(cx-PP[0]))/(nx*c)
                    if .5<rp<9.:
                        X1=cx+c*rp;y1=s*rp;u=(X1-PP[0])*(-math.cos(PP[3]))+(z-PP[2])*(-math.sin(PP[3]));e=max(abs(u)-PP[4]/2-.18,(abs(y1-PP[1])-PP[5]/2-.16))+e0*.5;w=1-sst(e,0.,.55)
                        if w>0:
                            v=u*5.2+y1*7.5+(fb(u*1.6,y1*1.6,b_*1.,92,3)-.5)*5;ch=abs(math.sin(v*1.6+1.3*math.sin(u*9+3*math.floor(v*.5))))
                            r=r*(1-w)+(rp+.016*ch-.010+e0*.10)*w;cut=max(cut,w)
            R[a,b]=r;D[a,b]=r0-r;F[a,b]=floor*(1-cut);P[a,b,0]=q0;P[a,b,1]=q1;P[a,b,2]=q2;P[a,b,3]=cut
    return R,D,F,P
def room(b,nz=1660,nt=2048):
    p=plan.PAINT[b];PP=np.array([*p['pos'],p['yaw'],p['w'],p['h']],float);q=plan.POOL;PL=np.array([q['x'],q['z'],q['rx'],q['rz']] if q['bay']==b else [0,0,0,0],float);K=plan.knots(b);return build(nz,nt,K,PP,PL,b)+(K,)
if __name__=='__main__':
    import sys
    t=time.time();o=[];only=[int(a) for a in sys.argv[1:]]
    for b in only or range(plan.NB):R,D,F,P,K=room(b);o.append(R);np.savez(f'room{b}.npz',R=R,D=D,F=F,P=P,K=K);print(b,round(time.time()-t),R.min(),R.max(),flush=True)
    if only:sys.exit()
    ds=(Z1-Z0)/1660;i=int(PAD/ds);n=int(L/ds);print('ends agree to',max(float(np.abs(o[a][:,int((0-Z0)/ds)-150:int((0-Z0)/ds)+150]-o[c][:,int((L-Z0)/ds)-150:int((L-Z0)/ds)+150]).max()) for a in range(10) for c in range(10)))
