"""scratches the cave's own sign into the spare square of ../../look/scratches.webp and says where it is in the first room. Run after scratches.py and bake.py"""
import json,struct,numpy as np,os,sys
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))+'/../'
m=np.clip(np.load(H+'shots/mark.npy')+np.load(H+'shots/ember.npy'),0,1);m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((236,236),Image.LANCZOS));f=H+'page/look/scratches.webp';a=np.asarray(Image.open(f).convert('L')).copy();a[522:758,778:1014]=(m*.8).astype(np.uint8);Image.fromarray(a).convert('RGB').save(f,quality=72,method=6)
sys.path.insert(0,H+'cave');from shape import Z0;s=np.load(H+'cave/room0.npz');R,K=s['R'],s['K'];from shape import lk;z,y,sd=9.0,.38,-1;nt,nz=R.shape;k=int((z-Z0)/(11/1128));t=(np.arange(nt)+.5)/nt*2*np.pi;c=np.cos(t)*sd>.15;yy=np.sin(t[c])*R[c,k];xx=(lk(z,K,1)+np.cos(t)*R[:,k])[c];o=np.argsort(yy);x=float(np.interp(y,yy[o],xx[o]))
f=H+'page/room/room0.bin';d=open(f,'rb').read();n=struct.unpack('<I',d[4:8])[0];h=json.loads(d[8:8+n]);h['eggs']=[dict(k='home',p=[round(x,3),y,z],side=sd,w=.62)];b=json.dumps(h,separators=(',',':')).encode();b+=b' '*(-len(b)%4);open(f,'wb').write(d[:4]+struct.pack('<I',len(b))+b+d[8+n:]);print(h['eggs'])
