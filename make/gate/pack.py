"""makes the files the page loads: two pictures for each place to look from (the sky's light, the fire's light), and one small file with their shapes"""
import sys,os,json,struct,zlib,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,percentile_filter
H=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,H);os.chdir(H)
from field import Cam
from views import CAMS
SKY=3.6;FIRE=1.7;LIP=(-5.08,-4.78);TINT=np.array([.050,.075,.125])*3.4**.5*.9
show=lambda x:(1-np.exp(-3*np.maximum(x,0)))**(1/1.8)
def tone(c):c=np.maximum(c,0);return np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,.985)**(1/2.2) # a film's curve: deep shadows, soft highlights
if __name__=='__main__':
    head={};body=b'';Q=int(os.environ.get('Q','80'));o='../../gate/'
    ONE=os.environ.get('ONE')
    for a in sys.argv[1:]:
        n,W=a.split(':');z=np.load(f'out/{n}_{W}.npz');c=CAMS[n];dd=z['dd'].astype(np.float32);h,w=dd.shape;s=w/768/(1 if n[:4]=='wide' else .5)
        fire=z['warm']*FIRE;sky=z['dusk']*SKY;P=c.E+c.rays(w,h)*dd[...,None]
        # air: a little haze before the rock, none in the dark of the passage
        out=G(np.clip((-4.9-P[...,2])/.8,0,1),1.5*s);f=((1-np.exp(-np.maximum(dd-3.5,0)*.013))*out)[...,None];sky=sky*(1-f)+TINT*f;fire=fire*(1-f*.5)
        gl=lambda c,k:c*.90+.14*(G(np.minimum(c,3),(9*s,9*s,0))*.6+G(np.minimum(c,3),(34*s,34*s,0))*.4);sky=gl(sky,1);fire=gl(fire,1)
        for m,x in(('sky',sky),('fire',fire)):
            im=Image.fromarray((tone(x)*255+.5).astype(np.uint8))
            if m=='fire':im=im.resize((w//2,h//2),Image.LANCZOS)
            im.save(f'{o}{n}-{m}.webp',quality=Q if m=='sky' else 78,method=6)
        # the opening: from here on the passage itself is drawn, not its picture
        cx=np.interp(P[...,2],[-5.8,-5.2,-3.8,-1.9],[.62,.70,1.25,1.70]);inn=np.hypot(P[...,0]-cx,P[...,1])<2.6;t=np.clip((P[...,2]-LIP[0])/(LIP[1]-LIP[0]),0,1);hole=(t*t*(3-2*t)*(inn|(P[...,2]>-4.4))).astype(np.float32)
        Image.fromarray((hole*255+.5).astype(np.uint8)).save(f'{o}{n}-hole.webp',quality=72,method=6)
        # shape: over the opening it goes on as the rock beside it, so nothing is stretched across the edge
        keep=(hole<.02).astype(np.float32);d=dd.copy();done=keep>0
        for q in(3,9,27,80,240):
            q*=s*.5;k=G(keep,q);v=G(dd*keep,q)/np.maximum(k,1e-6);new=~done&(k>.02);d[new]=v[new];done|=new
        nx,ny=(256,round(256*(c.ay[1]-c.ay[0])/2/c.ax)) if n[:4]=='wide' else (120,round(120*(c.ay[1]-c.ay[0])/2/c.ax))
        y=np.clip((np.arange(ny)/(ny-1)*(h-1)).round().astype(int),0,h-1);x=np.clip((np.arange(nx)/(nx-1)*(w-1)).round().astype(int),0,w-1);r=max(3,int(w/nx*1.2)|1);st=max(1,r//5);d=percentile_filter(d[::st,::st],45,size=max(3,(r//st)|1));d=G(d,r/st*.22)[np.ix_(np.minimum(y//st,d.shape[0]-1),np.minimum(x//st,d.shape[1]-1))]
        al=z['al'];green=G(((al[...,1]>al[...,0]*1.12)&(al[...,1]>.012)).astype(np.float32),r*.6)[np.ix_(y,x)];hang=np.clip(green*1.25,0,1)
        head[n]=dict(E=c.E.round(5).tolist(),F=c.F.round(6).tolist(),R=c.R.round(6).tolist(),U=c.U.round(6).tolist(),ax=c.ax,ay=list(c.ay),nx=nx,ny=ny);u=np.clip(d/40*65535,0,65535).astype('<u2')
        b=np.diff(u.astype(np.int64),axis=1,prepend=0)&65535;np.savez(f'out/net_{n}.npz',head=json.dumps(head[n]),u=u,m=(hang*255).astype(np.uint8))
        print(n,w,h,nx,ny,round(float(d.min()),2),round(float(d.max()),2),{m:os.path.getsize(f'{o}{n}-{m}.webp')//1000 for m in('sky','fire','hole')},flush=True)
    # every net made so far goes into the one small file: heights first, then lows, each as the step from its neighbour
    head={};body=b''
    for n in CAMS:
        if n=='all' or not os.path.exists(f'out/net_{n}.npz'):continue
        z=np.load(f'out/net_{n}.npz');head[n]=json.loads(str(z['head']));b=np.diff(z['u'].astype(np.int64),axis=1,prepend=0)&65535;body+=(b>>8).astype(np.uint8).tobytes()+(b&255).astype(np.uint8).tobytes()+z['m'].tobytes()
    j=json.dumps(head,separators=(',',':')).encode();j+=b' '*(-(len(j)+4)%2);raw=struct.pack('<I',len(j))+j+body;open(o+'gate.bin','wb').write(zlib.compress(raw,9));print('gate.bin',os.path.getsize(o+'gate.bin'))
