"""the fine grain of the rock, as a tile that repeats without a seam: r and g say how the surface tips, b how light it is"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
N=1024;r=np.random.default_rng(41);fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.fftfreq(N)[None]*N;f=np.hypot(fx,fy)
def fbm(p,lo,hi,s):
    q=np.random.default_rng(s);a=np.fft.fft2(q.standard_normal((N,N)))*np.where(f>0,np.maximum(f,lo)**-p,0)*np.exp(-(f/hi)**2);h=np.real(np.fft.ifft2(a));return (h-h.mean())/h.std()
def cells(n,s):
    """how far each point is from the crack between its two nearest seeds, on a tile"""
    from scipy.spatial import cKDTree
    q=np.random.default_rng(s);p=q.random((n,2))*N;p=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]);Y,X=np.mgrid[0:N,0:N].astype(float);wx,wy=fbm(1.6,4,60,s+1)*17,fbm(1.6,4,60,s+2)*17
    d,_=cKDTree(p).query(np.stack([Y+wy,X+wx],-1),k=2,workers=-1);return d[...,1]-d[...,0]
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
big=fbm(1.9,5,90,1);mid=fbm(1.35,14,220,2);fine=fbm(.75,40,330,3);patch=sst(fbm(1.8,3,14,4),-.7,.9)
h=big*3.0+np.abs(mid)*-2.6+mid*1.0+fine*.8*(.4+.9*patch)
c=cells(46,7);k=sst(fbm(1.7,3,18,9),.15,.9);h-=np.exp(-(c/2.6)**2)*4.2*k                       # a few cracks, that come and go
c2=cells(420,17);h+=np.minimum(c2,14)*.16*(1-patch)                                            # crumbly places
pt=np.zeros((N,N))
for _ in range(1500):
    y,x=r.integers(0,N,2);pt[y,x]-=r.random()**2.2*80
h+=gaussian_filter(pt,2.1,mode='wrap')*1.25                                                       # pits
g=gaussian_filter(h,.7,mode='wrap');gx=(np.roll(g,-1,1)-np.roll(g,1,1))/2;gy=(np.roll(g,-1,0)-np.roll(g,1,0))/2;z=2.7
al=.5+.11*np.clip(h/4.2,-2.4,2.4)*.8+.05*np.clip(h-gaussian_filter(h,7,mode='wrap'),-3,3)*.8+.03*big
o=np.stack([.5+gx*z*.21,.5-gy*z*.21,al],-1);print([ (round(float(o[...,i].mean()),3),round(float(o[...,i].std()),3)) for i in range(3)])
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save('../../look/grain.jpg',quality=80,subsampling=2,optimize=True,progressive=True)
