"""lays the lights over each other, adds air and glow, and shows the picture. python3 grade.py <file> mood,warm,sky,fog ..."""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
TINT=dict(dusk=(.050,.075,.125),mist=(.30,.36,.38),night=(.020,.032,.060))
def light(z,m,w,k,fog,cam=None):
    dd=z['dd'];c=z[m]*k+z['warm']*w;H,W=dd.shape;y=np.linspace(0,1,H)[:,None]
    f=1-np.exp(-np.maximum(dd-3.5,0)*fog);low=np.exp(-np.maximum(.72-y,0)*5)*np.clip((dd-3)/7,0,1);r=np.random.default_rng(3).random((H,W));n=G(r,(H*.03,H*.10));n=(n-n.min())/(n.max()-n.min());ins=np.clip((dd-6.3)/1.2,0,1)*(G(z['warm'].mean(-1)/(z[m].mean(-1)+1e-4),2)>.25);f=np.clip(f+low*fog*7*(n*1.6-.35).clip(0),0,.8)*(1-.85*G(ins.astype(float),3));f=f[...,None]
    inside=G(z['warm']*w,(H*.03,H*.03,0));t=np.array(TINT[m])*k**.5*.9+inside*.5;c=c*(1-f)+t*f;b=G(np.minimum(c,3),(H*.012,H*.012,0))*.6+G(np.minimum(c,3),(H*.05,H*.05,0))*.4;return c*.88+b*.16
def tone(c):x=np.maximum(c,0);return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
if __name__=='__main__':
    z=np.load(sys.argv[1]);o=[]
    for a in sys.argv[2:]:
        m,w,k,f=a.split(',');o.append(tone(light(z,m,float(w),float(k),float(f))))
    Image.fromarray((np.concatenate(o,0)*255).astype(np.uint8)).save('out/g.png')
