"""the brush mark and the brushed name as files the page uses, and the small icons"""
import os,base64,io,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))+'/../';o=H+'../look/'
m=np.clip(np.load(H+'shots/mark.npy'),0,1);w=np.clip(np.load(H+'shots/word.npy'),0,1);e=np.clip(np.load(H+'shots/ember.npy'),0,1)
def rgba(a,size):
    a=Image.fromarray((a*255).astype(np.uint8)).resize(size,Image.LANCZOS);r=Image.new('RGBA',size,(255,255,255,0));r.putalpha(a);return r
b=m[150:1370,130:1480];rgba(b,(675,610)).save(o+'mark.webp',quality=82,method=6)
y=np.where(w.max(1)>.1)[0];x=np.where(w.max(0)>.1)[0];q=w[y[0]-4:y[-1]+5,x[0]-4:x[-1]+5];W=960;rgba(q,(W,int(W*q.shape[0]/q.shape[1]))).save(o+'word.webp',quality=82,method=6);print('word',W,int(W*q.shape[0]/q.shape[1]))
def icon(n,pad,round_=0):
    S=1024;c=np.zeros((S,S,3));yy,xx=np.mgrid[0:S,0:S]/S;g=np.exp(-(((xx-.5)/.30)**2+((yy-.74)/.24)**2));c[:]=np.array([.050,.045,.050]);c+=g[...,None]*np.array([.52,.22,.05])
    k=int(S*(1-2*pad));r=lambda a:np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((k,k),Image.LANCZOS))/255.;z=np.zeros((S,S));i=int(S*pad);z[i:i+k,i:i+k]=r(m[60:1460,105:1505]);f=np.zeros((S,S));f[i:i+k,i:i+k]=r(e[60:1460,105:1505])
    if n<64:
        from scipy.ndimage import maximum_filter,gaussian_filter;z=gaussian_filter(maximum_filter(z,21),4);f=gaussian_filter(maximum_filter(f,45),4)
    c=c*(1-z[...,None])+np.array([.93,.88,.79])*z[...,None];c=c*(1-f[...,None])+np.array([1.,.72,.34])*f[...,None];im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).convert('RGBA')
    if round_:
        d=np.hypot(np.maximum(np.abs(xx-.5)-(.5-round_),0),np.maximum(np.abs(yy-.5)-(.5-round_),0));im.putalpha(Image.fromarray((np.clip((round_-d)*S,0,1)*255).astype(np.uint8)))
    return im.resize((n,n),Image.LANCZOS)
icon(32,.04,.22).save(o+'icon-32.png',optimize=True);icon(180,.10).convert('RGB').save(o+'icon-180.png',optimize=True);icon(512,.10).convert('RGB').save(H+'shots/icon.png')
# a clean outline of the same stroke for icon.svg
from skimage import measure
from scipy.ndimage import gaussian_filter
def path(a,t,eps):
    s=''
    for c in measure.find_contours(gaussian_filter(np.pad(a,20),6),.45):
        if len(c)<500:continue
        c=measure.approximate_polygon(c-20,eps);P=(c[:-1,::-1]-np.array([105,60]))/1400*52+6;n=len(P);d=f'M{P[0][0]:.1f} {P[0][1]:.1f}'
        for i in range(n):
            p0,p1,p2,p3=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n];b1=p1+(p2-p0)/6;b2=p2-(p3-p1)/6;d+='C'+' '.join(f'{v:.1f}' for v in(*b1,*b2,*p2))
        s+=d+'Z'
    return s
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><radialGradient id="g" cx=".5" cy=".74" r=".42"><stop offset="0" stop-color="#8f4012"/><stop offset="1" stop-color="#0d0b0d"/></radialGradient></defs><rect width="64" height="64" rx="14" fill="url(#g)"/><path d="{path(m,.4,7)}" fill="#ede1ca" fill-rule="evenodd"/><path d="{path(e,.4,3)}" fill="#ffb857"/></svg>'
open(o+'icon.svg','w').write(svg);print({f:os.path.getsize(o+f) for f in('mark.webp','word.webp','icon.svg','icon-32.png','icon-180.png')})
