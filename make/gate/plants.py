"""Everything that grows at the mouth, as triangles: ferns, ivy, grass, fallen leaves, trunks and boughs"""
import numpy as np
TAU=2*np.pi;nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
class Tri:
    def __init__(s):s.v=[];s.f=[];s.c=[];s.n=0
    def add(s,v,f,c):s.v.append(np.asarray(v,np.float32));s.f.append(np.asarray(f,np.int64)+s.n);s.c.append(np.broadcast_to(np.asarray(c,np.float32),(len(v),3)));s.n+=len(v)
    def get(s):return np.concatenate(s.v),np.concatenate(s.f).astype(np.uint32),np.concatenate(s.c)
def leaves(T,P,D,N,size,col,shape,curl=.25):
    """many leaves at once. P base, D the way it points, N its face; shape: outline (along, across) from base to tip, half"""
    P,D=np.asarray(P,float),nrm(np.asarray(D,float));S=nrm(np.cross(D,N));N=np.cross(S,D);k=len(P);sh=np.asarray(shape,float);m=len(sh);size=np.broadcast_to(size,(k,))[:,None]
    mid=[P+D*size*a-N*size*curl*a*a for a,_ in sh];V=[];
    for (a,w),c in zip(sh,mid):V+=[c+S*size*w+N*size*w*.18,c,c-S*size*w+N*size*w*.18]
    V=np.stack(V,1).reshape(-1,3);f=[]
    for i in range(m-1):
        q=i*3
        for e in(0,1):f+=[(q+e,q+e+1,q+e+3),(q+e+1,q+e+4,q+e+3)]
    F=(np.arange(k)[:,None,None]*m*3+np.array(f)[None]).reshape(-1,3);T.add(V,F,np.repeat(np.broadcast_to(col,(k,3)),m*3,0))
PINNA=[(0,.02),(.10,.075),(.40,.070),(.75,.042),(1,.0)];IVY=[(0,.03),(.10,.42),(.32,.52),(.55,.26),(.8,.14),(1.05,.0)];OVAL=[(0,.02),(.25,.24),(.55,.30),(.82,.17),(1.05,.0)];MAPLE=[(0,.02),(.18,.45),(.35,.20),(.55,.42),(.75,.12),(1.1,.0)]
def fern(T,at,r,size,seed,up=np.array([0,1,0.]),lean=None):
    g=np.random.default_rng(seed);n=g.integers(10,17);P,D,N,Z,C=[],[],[],[],[]
    base=np.array([.036,.066,.026])*g.uniform(.6,1.3)*np.array([g.uniform(.85,1.35),1,g.uniform(.8,1.2)])
    for i in range(n):
        a=i/n*TAU+g.normal()*.25;o=np.array([np.cos(a),0,np.sin(a)])
        if lean is not None:o=nrm(o+lean*.8)
        L=size*g.uniform(.7,1.1);rise=g.uniform(.75,1.25);m=46;t=np.linspace(0,1,m);side=np.cross(o,up);c=at+np.outer(t*L*.95,o)+np.outer(L*(rise*t*.95-t**2.1*rise*1.15),up)+np.outer(np.sin(t*2.5+g.random()*6)*L*.03,side)
        d=nrm(np.gradient(c,axis=0));nn=nrm(np.cross(np.broadcast_to(side,d.shape),d));nn*=np.sign(nn[:,1:2]+1e-6);l=np.sin(np.clip(t*1.04+.07,0,1)*np.pi)**.75*L*.23*(1-t*.35)*g.uniform(.85,1.12,m)
        for s in(1,-1):
            q=slice(3,m);P.append(c[q]);D.append(nrm(side*s+d[q]*(.35+.5*t[q])[:,None]-up*.22));N.append(nn[q]);Z.append(l[q]);C.append(np.broadcast_to(base*(1.0+.5*g.random()),(m-3,3))*(1+.5*t[q])[:,None])
        w=L*.006;T.add(np.concatenate([c+side*w,c-side*w]),[(j,j+1,m+j) for j in range(m-1)]+[(j+1,m+j+1,m+j) for j in range(m-1)],base*np.array([1.6,.9,.7]))
    leaves(T,np.concatenate(P),np.concatenate(D),np.concatenate(N),np.concatenate(Z),np.concatenate(C),PINNA,.35)
def strand(T,V,at,L,g,push,ivy=.055,every=.045):
    """a vine that hangs. V takes the stem, T the leaves"""
    m=max(6,int(L/.05));t=np.linspace(0,1,m);a=g.uniform(0,TAU);sw=np.stack([np.sin(t*g.uniform(3,7)+a),0*t,np.cos(t*g.uniform(3,7)+a)],-1)*(.02+.05*t)[:,None]*L**.5
    c=at-np.outer(t*L,[0,1,0])+sw+np.outer(np.sqrt(t)*.08,push);w=.004+.003*(1-t)
    for s in np.array([[1,0,0],[0,0,1.]]):T_=np.concatenate([c+s*w[:,None],c-s*w[:,None]]);V.add(T_,[(j,j+1,m+j) for j in range(m-1)]+[(j+1,m+j+1,m+j) for j in range(m-1)],[.05,.035,.02])
    k=int(L/every);u=np.sort(g.random(k))**.9;p=np.stack([np.interp(u,t,c[:,i]) for i in range(3)],-1);a=np.arange(k)*2.4+g.normal(size=k)*.6;o=np.stack([np.cos(a),0*a,np.sin(a)],-1)*.8+push*.7
    d=nrm(o+np.array([0,-1.,0])*g.uniform(.3,1.3,(k,1)));n=nrm(o*.8+np.array([0,.8,0])+g.normal(size=(k,3))*.25);leaves(T,p,d,n,ivy*g.uniform(.5,1.25,k)*(1.1-.45*u),np.array([.036,.066,.026])*g.uniform(.6,1.7,(k,1))*(1+g.normal(size=(k,3))*.08),IVY)
def grass(T,P,g,h,up=None):
    k=len(P);m=5;t=np.linspace(0,1,m);a=g.uniform(0,TAU,k);o=np.stack([np.cos(a),0*a,np.sin(a)],-1);H=h*g.uniform(.45,1.2,k);b=g.uniform(.15,.75,k)*H;c=P[:,None]+np.array([0,1,0.])*(H[:,None]*(t-.25*t*t*(b/H)[:,None]))[...,None]+o[:,None]*(b[:,None]*t*t)[...,None]
    s=np.stack([-o[:,2],0*a,o[:,0]],-1)[:,None]*((.0035+.0025*g.random(k))[:,None]*(1-t**1.6))[...,None];V=np.stack([c+s,c-s],2).reshape(-1,3);f=np.array([(q*2,q*2+1,q*2+2) for q in range(m-1)]+[(q*2+1,q*2+3,q*2+2) for q in range(m-1)]);F=(np.arange(k)[:,None,None]*m*2+f[None]).reshape(-1,3)
    col=np.array([.060,.085,.032])*g.uniform(.6,1.5,(k,1));dry=g.random((k,1))<.22;col=np.where(dry,np.array([.20,.155,.07])*g.uniform(.6,1.2,(k,1)),col);T.add(V,F,np.repeat(col,m*2,0))
def tube(T,c,r,col,g,sides=48,bark=.10):
    """a trunk or a bough along the points c, with ridged bark"""
    from scipy.ndimage import gaussian_filter1d as G1,gaussian_filter as G
    m=len(c);d=nrm(np.gradient(c,axis=0));s=nrm(np.cross(d,[.31,.2,.93]));u=np.cross(d,s);a=np.arange(sides)/sides*TAU
    n=G(g.normal(size=(m,sides)),(9,1.1),mode=('nearest','wrap'));n/=n.std();n2=G(g.normal(size=(m,sides)),(26,4),mode=('nearest','wrap'));n2/=n2.std();q=1+bark*(-np.abs(n)*.8+.5)+.05*n2
    V=(c[:,None]+(np.cos(a)[None,:,None]*s[:,None]+np.sin(a)[None,:,None]*u[:,None])*(np.asarray(r)[:,None]*q)[...,None]).reshape(-1,3);i,j=np.meshgrid(np.arange(m-1),np.arange(sides),indexing='ij');k=(j+1)%sides
    F=np.concatenate([np.stack([i*sides+j,i*sides+k,(i+1)*sides+j],-1).reshape(-1,3),np.stack([i*sides+k,(i+1)*sides+k,(i+1)*sides+j],-1).reshape(-1,3)]);sh=np.clip(.75+.35*(-np.abs(n)*.8+.5)+.15*n2,.25,1.5);T.add(V,F,np.asarray(col)*sh.reshape(-1,1))
