"""The mouth of the cave, seen from outside: a cliff, the ground before it and the passage going in, as one function that says how far any point is from stone.
World: x to the left of someone walking in, y up, z into the hill. The first room begins at z = 0, its floor near y = -1.5."""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cave'))
from numba import njit,prange
from rock import h3,vn,fb,ridge,sst,facet
# the passage: z, centre x, half width, roof, floor
KN=np.array([(-14.,.55,2.35,3.3,1.50),(-6.6,.55,2.25,3.2,1.50),(-5.2,.70,1.80,2.75,1.48),(-3.8,1.25,1.70,2.40,1.5),(-1.9,1.70,1.95,2.55,1.5),(0.,0.,1.42,2.30,1.46),(1.9,-1.70,1.95,2.55,1.5),(4.5,-1.1,2.4,2.7,1.52),(9.,-1.,2.4,2.7,1.52)],float)
@njit(inline='always',cache=True)
def lk(z,c):
    n=len(KN)
    if z<=KN[0,0]:return KN[0,c]
    for i in range(n-1):
        if z<KN[i+1,0]:
            t=(z-KN[i,0])/(KN[i+1,0]-KN[i,0]);t=t*t*(3-2*t);return KN[i,c]+(KN[i+1,c]-KN[i,c])*t
    return KN[n-1,c]
@njit(inline='always',cache=True)
def smin(a,b,k):
    h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25
@njit(cache=True)
def lumps(x,y,z,s,k):
    i=int(math.floor(x));j=int(math.floor(y));q=int(math.floor(z));a=0.
    for u in range(-1,2):
        for v in range(-1,2):
            for w in range(-1,2):
                g,h,l=i+u,j+v,q+w;dx=x-g-.15-.7*h3(g,h,l,s);dy=y-h-.15-.7*h3(g,h,l,s+1);dz=z-l-.15-.7*h3(g,h,l,s+2)
                d=(dx*dx+dy*dy+dz*dz)*(.75+.6*h3(g,h,l,s+3));a+=math.exp(-k*d)
    return 1+math.log(a+1e-9)/k
@njit(inline='always',cache=True)
def ground(x,z):
    """the trodden way is low and flat; the banks rise beside it"""
    c=lk(min(z,-5.),1)+.35*math.sin((z+6)*.32)*sst(-z,6.,12.);a=abs(x-c)
    return -1.50+sst(a,1.25,4.2)*(.55+.9*(fb(x*.25,1.,z*.25,301,3)-.3))+(fb(x*.7,2.,z*.7,302,3)-.5)*.30*sst(a,.7,2.2)+(fb(x*1.6,3.,z*1.6,303,3)-.5)*.07-.10*sst(-z,7.,17.)
# boulders by the way in: x, y, z, size
BL=np.array([(3.35,-1.15,-6.7,.78),(2.75,-1.35,-7.6,.40),(-2.35,-1.05,-6.5,.92),(-1.75,-1.38,-7.5,.36),(-3.4,-1.0,-8.4,.7),(4.3,-1.0,-8.8,.72),(-4.9,-.6,-7.4,1.1),(5.3,-.7,-7.2,1.1)],float)
ST=np.array([(-.32,-13.6,.46,.35,.3),(.22,-12.55,.42,.33,1.2),(-.22,-11.55,.45,.34,2.2),(.38,-10.6,.43,.36,.8),(.12,-9.65,.47,.35,1.9),(.72,-8.75,.44,.36,.2),(.42,-7.85,.50,.38,1.5),(.80,-6.95,.46,.36,2.6),(.62,-6.05,.44,.34,.7),(.55,-14.7,.46,.35,.9),(-.1,-15.8,.46,.35,.4)],float)
@njit(cache=True)
def coarse(x,y,z):
    """smooth distance: big shapes only"""
    b=(fb(x*.16+3,y*.16,z*.16,311,3)-.5)
    # the face: leans back, bulges as a brow above the mouth, steps back in shelves
    cx=.62;brow=math.exp(-(((x-cx)/3.6)**2+((y-4.05)/1.15)**2))*1.15;side=sst(abs(x-cx),2.2,7.5)*1.9
    face=-5.65+.17*max(y,-1.)+b*3.2-brow-side+(fb(x*.45,y*.35,z*.4,312,3)-.5)*1.7
    d1=(face-z)*.80
    d2=(y-ground(x,z))*.88
    d=d1
    for i in range(len(BL)):
        q=BL[i];s=q[3];dx=(x-q[0])/1.12;dy=(y-q[1])*1.15;dz=z-q[2];l=math.sqrt(dx*dx+dy*dy+dz*dz)
        if l<s*2.2:d=smin(d,(l-s*(.80+.42*(fb(x*1.1/s+i*7.,y*1.1/s,z*1.1/s,313,2)))) *.85,.10)
        else:d=min(d,(l-s*1.25)*.85+.0)
    # carve the passage out of the hill, uneven, with a worn, rounded lip
    if z>-9.:
        w=lk(z,2);h=lk(z,3);f=lk(z,4);o_=sst(-z,3.2,5.0);ox=x-lk(z,1)-o_*(.20*y*.5+.16*math.sin(y*1.7+1.));w*=1-o_*.22*sst(y,-.4,2.4);c=y>0;r=math.sqrt(ox*ox+y*y)+1e-6;C=ox/r;S=y/r;v=h if c else f*1.12;p=2.1 if c else 3.6
        r0=(abs(C/w)**p+abs(S/v)**p)**(-1/p);r0+=((fb(x*.5,y*.5,z*.5,314,3)-.5)*1.1+o_*(fb(x*1.25,y*1.25,z*1.25,315,3)-.5)*1.25)*(1. if c else sst(y,-1.3,-.2)+.12)
        t=(r0-r)*.85;k=.62;q=max(k-abs(d-t),0.)/k;d=max(d,t)+q*q*k*.25
    d=smin(d,d2,.42)
    if z<-5.6 and y<-1.1:
        for i in range(len(ST)):
            q=ST[i];dx=x-q[0];dz=z-q[1]
            if dx*dx+dz*dz<.8:
                g=ground(q[0],q[1])+.085;c_=math.cos(q[4]);s_=math.sin(q[4]);u=(dx*c_+dz*s_)/q[2];v_=(-dx*s_+dz*c_)/q[3];e=(math.sqrt(u*u+v_*v_)-1.-(fb(x*2.2+i,1.,z*2.2,316,2)-.5)*.55)*q[3]
                t_=y-g-.03*dx*math.sin(i*2.1)-(fb(x*3,2.,z*3,317,2)-.5)*.04;d=min(d,-smin(-e,-t_,.09))
    return d
@njit(cache=True)
def relief(x,y,z):
    """what the stone adds: broken beds, melted lumps, cracks, grain. metres, outward"""
    fl=1-sst(y-ground(x,z),.05,.35)
    wx=(fb(x*.5,y*.5,z*.5,321,3)-.5)*1.5;wy=(fb(x*.5+9,y*.5,z*.5,322,3)-.5)*1.5
    l1=lumps(x*.95+wx*.5,y*.8+wy*.5,z*.95,323,5.)-.62;l2=lumps(x*2.6+wx,y*2.1+wy,z*2.6,324,5.)-.62
    t=(y+x*.16+z*.07+(fb(x*.7,y*.7,z*.7,325,3)-.5)*.9)*2.1;q=math.floor(t);fr=t-q
    bed=(vn(q*7.7,3.3,1.1,326)-.5)*(1-sst(fr,.55,1.))+(vn(q*7.7+7.7,3.3,1.1,326)-.5)*sst(fr,.55,1.)
    bk=sst(fb(x*.3,y*.3+4,z*.3,327,3),.42,.62)
    fa,fe,fi=facet(x*1.5+wx*.7,y*1.15+wy*.7,z*1.5,328,.9);fa2,fe2,fi2=facet(x*4.3+wx,y*3.6+wy,z*4.3,329,.9)
    cr=ridge(x*.8+wx*.4,y*.55+wy*.4,z*.8,330,3);crack=sst(cr,.83,.95)
    fine=fb(x*9,y*9,z*9,331,4)-.5;grit=fb(x*34,y*34,z*34,332,3)-.5
    st=l1*.26+l2*.075+bed*.34*bk+(fa*.20+fa2*.055*sst(fb(x*.6,y*.6+7,z*.6,337,3),.36,.60))*(.45+.55*bk)-crack*.20-sst(.05-fe2,0.,.05)*.013*sst(fb(x*.8+3,y*.8,z*.8,336,3),.56,.72)+fine*.075+grit*.018
    # earth and trodden gravel
    peb=lumps(x*7.,y*7.,z*7.,333,9.)-.55;er=(fb(x*3,y*3,z*3,334,4)-.5)*.07+max(0.,peb)*.045*sst(fb(x*.9,3.,z*.9,335,2),.35,.6)+fine*.028+grit*.012
    return st*(1-fl)+er*fl
@njit(cache=True)
def full(x,y,z):
    d=coarse(x,y,z)
    return d if d>.75 else d-relief(x,y,z)*.85
@njit(parallel=True,cache=True)
def march(E,F,R,U,nx,ny,x0,x1,y0,y1,far):
    """first stone along each ray of a picture; returns how far"""
    T=np.full((ny,nx),far,np.float32)
    for j in prange(ny):
        for i in range(nx):
            a=x0+(i+.5)/nx*(x1-x0);b=y1-(j+.5)/ny*(y1-y0);dx=F[0]+R[0]*a+U[0]*b;dy=F[1]+R[1]*a+U[1]*b;dz=F[2]+R[2]*a+U[2]*b;l=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l;t=.3;pt=t
            for n in range(420):
                d=full(E[0]+dx*t,E[1]+dy*t,E[2]+dz*t)
                if d<.0012+t*.0002:
                    if d<0:
                        lo=pt;hi=t
                        for q in range(7):
                            m=.5*(lo+hi)
                            if full(E[0]+dx*m,E[1]+dy*m,E[2]+dz*m)<0:hi=m
                            else:lo=m
                        t=hi
                    T[j,i]=t;break
                pt=t;t+=max(d*.62,.0015*t)
                if t>far:break
    return T
@njit(parallel=True,cache=True)
def grid(x0,y0,z0,d,nx,ny,nz):
    V=np.zeros((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):V[i,j,k]=coarse(x0+i*d,y0+j*d,z0+k*d)
    return V
class Cam:
    """eye, where it looks, and how much it sees each way (tangents). a: to the right on the picture, b: up"""
    def __init__(s,eye,at,ax,ay0,ay1):
        s.E=np.array(eye,float);f=np.array(at,float)-s.E;s.F=f/np.linalg.norm(f);r=np.cross(s.F,[0,1,0]);s.R=r/np.linalg.norm(r);s.U=np.cross(s.R,s.F);s.ax=ax;s.ay=(ay0,ay1)
    def rays(s,nx,ny):
        a=-s.ax+(np.arange(nx)+.5)/nx*2*s.ax;b=s.ay[1]-(np.arange(ny)+.5)/ny*(s.ay[1]-s.ay[0]);D=s.F+a[None,:,None]*s.R+b[:,None,None]*s.U;return D/np.linalg.norm(D,axis=-1,keepdims=True)
    def march(s,nx,ny,far=60.):return march(s.E,s.F,s.R,s.U,nx,ny,-s.ax,s.ax,s.ay[0],s.ay[1],far)
