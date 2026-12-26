"""makes the files the page loads: two pictures for each place to look from (the sky's light, the fire's light), and one small file with their shapes"""
import sys,os,json,struct,zlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,percentile_filter
H=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,H);os.chdir(H)
from field import Cam
src=open('scene.py').read();i=src.index('CAMS=');CAMS=eval(src[i+5:src.index('\n',i)])
SKY=dict(wide=3.6,tall=3.6,near=3.6,lip=3.6,deep=3.6,inner=3.6);FIRE=1.7;TINT=np.array([.050,.075,.125])*3.4**.5*.9
show=lambda x:(1-np.exp(-3*np.maximum(x,0)))**(1/1.8)
def tone(c):c=np.maximum(c,0);return np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,.985)**(1/2.2) # a film's curve: deep shadows, soft highlights
if __name__=='__main__':
    head={};body=b'';Q=int(os.environ.get('Q','80'));o='../../gate/'
    for a in sys.argv[1:]:
        n,W=a.split(':');z=np.load(f'out/{n}_{W}.npz');c=CAMS[n];dd=z['dd'];h,w=dd.shape;s=w/768
        fire=z['warm']*FIRE;sky=z['dusk']*SKY[n]
        # air: a little haze before the rock, none in the dark of the passage
        zc=c.E[2]+c.rays(w,h)[...,2]*dd;out=G(np.clip((-4.9-zc)/.8,0,1),1.5*s);f=((1-np.exp(-np.maximum(dd-3.5,0)*.013))*out)[...,None];sky=sky*(1-f)+TINT*f;fire=fire*(1-f*.5)
        gl=lambda c,k:c*.90+.14*(G(np.minimum(c,3),(9*s,9*s,0))*.6+G(np.minimum(c,3),(34*s,34*s,0))*.4);sky=gl(sky,1);fire=gl(fire,1)
        for m,x in(('sky',sky),('fire',fire)):
            im=Image.fromarray((tone(x)*255+.5).astype(np.uint8));
            if m=='fire':im=im.resize((w*2//3,h*2//3),Image.LANCZOS)
            im.save(f'{o}{n}-{m}.jpg',quality=Q if m=='sky' else 76,optimize=True,progressive=True,subsampling=2)
        nx,ny=(176,int(176*(c.ay[1]-c.ay[0])/2/c.ax)) if n!='tall' else (112,192)
        if ny>200:nx,ny=int(nx*200/ny),200
        y=np.clip((np.arange(ny)/(ny-1)*(h-1)).round().astype(int),0,h-1);x=np.clip((np.arange(nx)/(nx-1)*(w-1)).round().astype(int),0,w-1);r=max(3,int(w/nx*1.3)|1);d=percentile_filter(dd,45,size=r);d=G(d,r*.25)[np.ix_(y,x)]
        al=z['al'];green=G(((al[...,1]>al[...,0]*1.12)&(al[...,1]>.012)).astype(float),r*.7)[np.ix_(y,x)];hang=np.clip(green*1.25,0,1)
        head[n]=dict(E=c.E.round(5).tolist(),F=c.F.round(6).tolist(),R=c.R.round(6).tolist(),U=c.U.round(6).tolist(),ax=c.ax,ay=list(c.ay),nx=nx,ny=ny);u=np.clip(d/40*65535,0,65535).astype('<u2');body+=u.tobytes()+(hang*255).astype(np.uint8).tobytes()
        print(n,w,h,nx,ny,round(float(d.min()),2),round(float(d.max()),2),[os.path.getsize(f'{o}{n}-{m}.jpg')//1000 for m in('sky','fire')])
    j=json.dumps(head,separators=(',',':')).encode();j+=b' '*(-(len(j)+4)%2);raw=struct.pack('<I',len(j))+j+body;open(o+'gate.bin','wb').write(zlib.compress(raw,9));print('gate.bin',os.path.getsize(o+'gate.bin'))
