"""Shared stone maths: 3D noise, chiselled facets, cracks. All compiled."""
import numpy as np, math
from numba import njit, prange
@njit(inline="always",cache=True)
def h3(i,j,k,s):
    h=(i*374761393 ^ j*668265263 ^ k*2147483647 ^ s*1274126177)&0xffffffff
    h=((h^(h>>13))*1274126177)&0xffffffff
    h=((h^(h>>16))*2246822519)&0xffffffff
    return ((h^(h>>13))&0xffffffff)/4294967296.
@njit(inline="always",cache=True)
def vn(x,y,z,s):
    i=math.floor(x);j=math.floor(y);k=math.floor(z);u=x-i;v=y-j;w=z-k;i=int(i);j=int(j);k=int(k)
    u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10)
    a=0.
    for c in range(2):
        wc=w if c else 1-w
        p=(h3(i,j,k+c,s)*(1-u)+h3(i+1,j,k+c,s)*u)*(1-v)+(h3(i,j+1,k+c,s)*(1-u)+h3(i+1,j+1,k+c,s)*u)*v
        a+=p*wc
    return a
@njit(inline="always",cache=True)
def fb(x,y,z,s,o,g=.5):
    a=0.;t=0.;m=1.
    for q in range(o):
        a+=m*vn(x,y,z,s+q*17);t+=m;m*=g
        x,y,z=x*2.03+7.1,y*2.03+3.3,z*2.03+5.7
        x,z=.8*x-.6*z,.6*x+.8*z
    return a/t
@njit(inline="always",cache=True)
def ridge(x,y,z,s,o):
    a=0.;t=0.;m=1.
    for q in range(o):
        v=1-abs(vn(x,y,z,s+q*13)*2-1);a+=m*v*v;t+=m;m*=.5
        x,y,z=x*2.1+1.7,y*2.1+9.2,z*2.1+4.4
    return a/t
@njit(inline="always",cache=True)
def facet(x,y,z,s,tilt):
    """upper envelope of tilted bumps: flat planes that meet in crisp edges, like split stone. returns height, edge distance, cell id"""
    i=int(math.floor(x));j=int(math.floor(y));k=int(math.floor(z));b=-9.;c=-9.;idv=0.
    for a in range(-1,2):
        for d in range(-1,2):
            for e in range(-1,2):
                p,q,r=i+a,j+d,k+e
                dx=x-p-h3(p,q,r,s);dy=y-q-h3(p,q,r,s+1);dz=z-r-h3(p,q,r,s+2)
                gx=(h3(p,q,r,s+3)-.5)*2*tilt;gy=(h3(p,q,r,s+4)-.5)*2*tilt;gz=(h3(p,q,r,s+5)-.5)*2*tilt
                v=h3(p,q,r,s+6)*.55-1.15*(dx*dx+dy*dy+dz*dz)+gx*dx+gy*dy+gz*dz
                if v>b:c=b;b=v;idv=h3(p,q,r,s+7)
                elif v>c:c=v
    return b,b-c,idv
@njit(inline="always",cache=True)
def sst(v,a,b):
    t=(v-a)/(b-a);t=0. if t<0 else 1. if t>1 else t
    return t*t*(3-2*t)
