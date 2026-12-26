"""The sign of Zen Cave: one brush stroke that is both an enso and the mouth of a cave, with a point of light inside. Writes masks (white where paint is), an SVG and the icons."""
import numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc,zoom
H=os.path.dirname(os.path.abspath(__file__))+'/';TAU=2*np.pi;ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def n2(seed,shape,p,q):
    r=np.random.default_rng(seed).random((p+3,q+3));return mc(r,np.meshgrid(np.linspace(0,p+1,shape[0]),np.linspace(0,q+1,shape[1]),indexing='ij'),order=3)
def look(seed,t,u,a,b,o=1):
    v=0;w=0
    for k in range(o):r=np.random.default_rng(seed+k).random((int(a*2**k)+4,int(b*2**k)+4));v=v+.5**k*mc(r,[t*a*2**k+1,(u+1)/2*b*2**k+1],order=1,mode='nearest');w+=.5**k
    return v/w
def stroke(P,W,N,seed,dry):
    """P: points along the brush, W: half width there. N: picture size"""
    s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]);t=np.linspace(0,1,6000);C=np.stack([np.interp(t*s[-1],s,P[:,i]) for i in(0,1)],1);C=np.stack([G(C[:,i],60,mode='nearest') for i in(0,1)],1);w=np.interp(t*s[-1],s,W);D=np.gradient(C,axis=0);D/=np.hypot(*D.T)[:,None]
    y,x=np.mgrid[0:N,0:N]/N;Q=np.stack([x.ravel(),y.ravel()],1);d,i=cKDTree(C).query(Q,workers=-1);v=Q-C[i];u=(v[:,0]*-D[i,1]+v[:,1]*D[i,0])/w[i];along=(v*D[i]).sum(1);tt=t[i];u=np.sign(u+1e-9)*np.hypot(u,np.where(np.abs(along)>.0006,along/w[i],0))
    e=1+.10*(look(seed,tt,np.sign(u)*.5,60,2,3)-.5)*2;br=look(seed+9,tt,np.clip(u,-1,1),7,34,2);br2=look(seed+19,tt,np.clip(u,-1,1),26,60,1);k=np.interp(tt,*dry);ink=ss(e-np.abs(u),0,.10)*ss(br*.72+br2*.28,k-.09,k+.09)
    return ink.reshape(N,N)
def mark(N,seed=5):
    # rises on the left, goes over, comes down on the right and runs dry: a mouth of rock with its foot open
    a=np.radians(np.linspace(226,-50,120));rx,ry=.345,.375;x=.5+np.cos(a)*rx*(1+.028*np.sin(a*2+.6));y=.545-np.sin(a)*ry*(1+.012*np.cos(a*3));q=np.linspace(0,1,120)
    x=x+.018*np.sin(q*9);W=np.interp(q,[0,.04,.16,.42,.62,.85,1],[.052,.060,.066,.047,.052,.040,.012]);return stroke(np.stack([x,y],1),W,N,seed,([0,.30,.55,.78,1],[.12,.20,.33,.47,.66]))
def ember(N):
    """a dab of light, low in the dark"""
    y,x=np.mgrid[0:N,0:N]/N;x=x-.492;y=y-.752;a=np.arctan2(y,x);r=np.hypot(x,y*1.06);return ss(.0465*(1+.05*np.sin(a*2+.7)+.03*np.sin(a*3+2)+.018*np.sin(a*7))-r,0,.004)
# the letters, each stroke as the hand would make it. unit: the height of a letter
Z=[[(0,.06),(.62,.0),(.04,.98),(.70,.93)]];E_=[[(.06,.02),(.03,.97)],[(.05,.03),(.55,.0)],[(.05,.49),(.46,.46)],[(.03,.97),(.60,.93)]];N_=[[(.04,1.),(.06,.02),(.62,.98),(.64,-.04)]]
C=[[(.66,.16),(.44,.0),(.12,.18),(.02,.52),(.13,.86),(.40,1.),(.68,.86)]];A=[[(.0,1.),(.33,.0),(.72,1.02)]];V=[[(.0,.0),(.36,1.),(.72,-.03)]]
def word(h):
    """ZEN CAVE. The A is left open, like the mouth above it"""
    X=0;out=[];g=.36
    for ch in [Z,E_,N_,None,C,A,V,E_]:
        if ch is None:X+=.50;continue
        out.append((X,ch));X+=max(p[0] for q in ch for p in q)+g
    W=X-g;pad=.16;N=int(h);img=np.zeros((int(N*(1+2*pad)),int(N*(W+2*pad))))
    for n,(x0,ch) in enumerate(out):
        for k,q in enumerate(ch):
            P=np.array(q,float);d=[];M=int(N*1.4)
            for a,b in zip(P[:-1],P[1:]):d.append(a+(b-a)*np.linspace(0,1,40,endpoint=False)[:,None])
            d.append(P[-1:]);d=np.concatenate(d)
            if ch is C:
                from scipy.interpolate import splprep,splev;tk,_=splprep(P.T,s=0);d=np.stack(splev(np.linspace(0,1,120),tk),1)
            q_=np.linspace(0,1,len(d));w=.052*np.interp(q_,[0,.1,.5,.9,1],[.75,1.05,.92,.80,.42])*(1. if k==0 else .86);t=stroke((d+.2)/1.4,w/1.4,M,70+n*7+k,([0,.4,.8,1],[.10,.17,.30,.44]))
            ox,oy=int((x0+pad-.2)*N),int((pad-.2)*N);a0=max(0,-oy);b0=max(0,-ox);hh=min(M-a0,img.shape[0]-max(oy,0));ww=min(M-b0,img.shape[1]-max(ox,0));sl=img[max(oy,0):max(oy,0)+hh,max(ox,0):max(ox,0)+ww];np.maximum(sl,t[a0:a0+hh,b0:b0+ww],out=sl)
    return img
if __name__=='__main__':
    m=mark(1600);e=ember(1600);im=np.clip(m,0,1);o=np.zeros((1600,1600,3));bg=np.array([.045,.035,.03]);o=bg+(np.array([.93,.88,.79])-bg)*im[...,None];o=o+(np.array([1,.70,.32])-o)*e[...,None];Image.fromarray((o*255).astype(np.uint8)).resize((800,800),Image.LANCZOS).save(H+'../shots/logo.png')
    w=word(420);np.save(H+'../shots/word.npy',w.astype(np.float32));q=bg+(np.array([.93,.88,.79])-bg)*w[...,None];Image.fromarray((q*255).astype(np.uint8)).save(H+'../shots/word.png');np.save(H+'../shots/mark.npy',m.astype(np.float32));np.save(H+'../shots/ember.npy',e.astype(np.float32))
