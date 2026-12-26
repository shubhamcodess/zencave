"""Shared paint box for the new paintings: noise, brush strokes, slot packing."""
import numpy as np, math, json, base64, zlib, time, sys
from PIL import Image, ImageDraw
from numba import njit, prange
from scipy.ndimage import gaussian_filter as G, uniform_filter as U, map_coordinates as mc, zoom
from scipy.spatial import cKDTree
W,H=1600,1000;TAU=2*math.pi;T0=time.time()
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def noise(sx,sy,seed,oct=4,gain=.5,x=None,y=None):
    r=np.random.default_rng(seed);x=X if x is None else x;y=Y if y is None else y;out=np.zeros(x.shape,np.float32);a=1;t=0
    for o in range(oct):
        gx,gy=max(1.2,sx/2**o),max(1.2,sy/2**o);g=r.random((int(H*1.3/gy)+6,int(W*1.3/gx)+6)).astype(np.float32)
        out+=a*mc(g,[y/gy+2,x/gx+2],order=3 if o<2 else 1,mode='grid-wrap');t+=a;a*=gain
    return np.clip(out/t,0,1)
cl=lambda v,a=0.,b=1.:np.clip(v,a,b)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
c3=lambda *c:np.array(c,np.float32)
mixc=lambda a,b,t:a+(b-a)*t[...,None]
enc=lambda x:cl(1-np.exp(-3.0*np.maximum(x,0)))**(1/1.8)
dec=lambda c:-np.log(1-np.minimum(c,.985)**1.8)/3        # a colour as seen (0..1) to light
hexl=lambda h:dec(np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],np.float32))
def poly(pts,S=3,blur=0):
    x0,y0=max(0,int(min(p[0] for p in pts))-2),max(0,int(min(p[1] for p in pts))-2);x1,y1=min(W,int(max(p[0] for p in pts))+3),min(H,int(max(p[1] for p in pts))+3);o=np.zeros((H,W),np.float32)
    if x1<=x0 or y1<=y0:return o
    i=Image.new('L',((x1-x0)*S,(y1-y0)*S),0);ImageDraw.Draw(i).polygon([((x-x0)*S,(y-y0)*S) for x,y in pts],fill=255);o[y0:y1,x0:x1]=np.asarray(i.resize((x1-x0,y1-y0),Image.BOX),np.float32)/255
    return G(o,blur) if blur else o
def lines(segs,w=1,S=2):
    i=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(i)
    for s in segs:
        ww=w
        if isinstance(s,tuple) and len(s)==2 and isinstance(s[1],(int,float)):s,ww=s
        d.line([(x*S,y*S) for x,y in s],fill=255,width=max(1,int(ww*S)),joint='curve')
    return np.asarray(i.resize((W,H),Image.BOX),np.float32)/255
bez=lambda *p,n=24:[tuple(sum(math.comb(len(p)-1,i)*(1-t)**(len(p)-1-i)*t**i*np.array(q,float) for i,q in enumerate(p))) for t in np.linspace(0,1,n)]
# ---- real brush strokes. T: (H,W,C) what to paint; ang: which way the brush runs there. Every stroke picks up one colour (with a little variation) and lays it down with bristle marks.
@njit(cache=True)
def _lay(out,hgt,pha,T,mask,sx,sy,ln,wd,ang,jit,ph0,seed,keep,lam,bris):
    H,W,C=out.shape;n=len(sx);col=np.zeros(C);np.random.seed(seed)
    for k in range(n):
        x,y=sx[k],sy[k];i,j=int(y),int(x)
        if i<0 or j<0 or i>=H or j>=W or mask[i,j]<.5:continue
        w=wd[k];L=ln[k];m=max(4,int(L/2.))
        # trace the path both ways from the middle
        px=np.zeros(2*m+1);py=np.zeros(2*m+1);px[m]=x;py[m]=y
        for sgn in (-1,1):
            xx,yy=x,y
            for q in range(1,m+1):
                a=ang[min(H-1,max(0,int(yy))),min(W-1,max(0,int(xx)))];xx+=math.cos(a)*sgn*1.;yy+=math.sin(a)*sgn*1.;px[m+sgn*q]=xx;py[m+sgn*q]=yy
        for c in range(C):col[c]=T[i,j,c]*jit[k]
        bs=np.random.random(24);off=np.random.random()*6.28;tilt=(np.random.random()-.5)*.5
        x0=int(max(0,px.min()-w-1));x1=int(min(W-1,px.max()+w+1));y0=int(max(0,py.min()-w-1));y1=int(min(H-1,py.max()+w+1))
        for yy in range(y0,y1+1):
            for xx in range(x0,x1+1):
                best=1e9;bi=0
                for q in range(0,2*m+1,2):
                    d=(px[q]-xx)**2+(py[q]-yy)**2
                    if d<best:best=d;bi=q
                if best>(w+1)**2:continue
                a0,a1=max(0,bi-2),min(2*m,bi+2);tx,ty=px[a1]-px[a0],py[a1]-py[a0];l=math.sqrt(tx*tx+ty*ty)+1e-6;v=((xx-px[bi])*(-ty)+(yy-py[bi])*tx)/l
                s=bi/(2.*m);ta=min(1.,min(s*5.,(1-s)*3.2)+.12);ww=w*(.55+.45*math.sqrt(ta));u=v/ww
                if abs(u)>=1.15:continue
                b=bs[int((u*.5+.5)*20+2)%24];b2=bs[int((u*.5+.5)*9+7)%24]
                dry=1.-bris*max(0.,s-.45)*1.6*(b>.55)
                al=min(1.,max(0.,(1.02-abs(u))*ww*.9))*min(1.,ta*2.2)*dry*keep
                if al<=0:continue
                sh=1.+(b-.5)*.22+(b2-.5)*.16+tilt*u*.5
                for c in range(C):out[yy,xx,c]=out[yy,xx,c]*(1-al)+col[c]*sh*al
                hgt[yy,xx]=hgt[yy,xx]*(1-al)+(b*.5+b2*.3+(1-u*u)*.5+.2*s)*al
                if al>.5:pha[yy,xx]=ph0[k]+(s-.5)*L/lam*6.2832
def strokes(out,hgt,pha,T,ang,n,L,w,seed,mask=None,jit=.12,keep=.95,lam=120.,ph=None,order=None,bris=.5,at=None):
    r=np.random.default_rng(seed);mask=np.ones((H,W),np.float32) if mask is None else mask.astype(np.float32)
    if at is None:
        ys,xs=np.nonzero(mask>.5);k=r.integers(0,len(ys),n);sx=xs[k]+r.random(n);sy=ys[k]+r.random(n)
    else:sx,sy=at;n=len(sx)
    if order is not None:o=np.argsort(order[np.clip(sy.astype(int),0,H-1),np.clip(sx.astype(int),0,W-1)]+r.random(n)*.05);sx,sy=sx[o],sy[o]
    ph0=r.random(n)*TAU if ph is None else ph[np.clip(sy.astype(int),0,H-1),np.clip(sx.astype(int),0,W-1)] if hasattr(ph,'ndim') and ph.ndim==2 else ph
    _lay(out,hgt,pha,T.astype(np.float32),mask,sx.astype(np.float64),sy.astype(np.float64),L*r.uniform(.6,1.35,n),w*r.uniform(.6,1.3,n),ang.astype(np.float32),np.exp(r.normal(size=n)*jit),np.asarray(ph0,np.float64),seed,keep,lam,bris)
def impasto(hgt,k=.10,l=(-.6,-.8)):
    gy,gx=np.gradient(G(hgt,.6));return 1+np.clip((gx*l[0]+gy*l[1])*-1*k*6,-.28,.34)
def kuw(L,r=3,keep=.3):
    """flatten a picture (H,W,C) into dabs, keeping its edges"""
    l=np.log(L.mean(-1)+.002);k=r+1;o=r//2+1;mv=np.stack([U(L[...,i],k,mode='nearest') for i in range(L.shape[-1])],-1);m1=U(l,k,mode='nearest');va=U(l*l,k,mode='nearest')-m1*m1;n=0;d=0
    for dy,dx in((-o,-o),(-o,o),(o,-o),(o,o)):w=1/(np.roll(va,(dy,dx),(0,1))+1e-3)**4;n=n+np.roll(mv,(dy,dx),(0,1))*w[...,None];d=d+w[...,None]
    return L*keep+n/d*(1-keep)
# ---- packing into slots
class Pack:
    """layers: dict name->(H,W,3) light; they are added together on the page, each with its own strength"""
    def __init__(s,layers,feat,seed=5):
        s.L=layers;s.N=np.random.default_rng(seed);s.lab=np.full((H,W),-1,np.int64);s.tot=0;s.ty=[];s.m=[];s.ph=[];s.ix=[];s.loops=[];s.cols=[]
        s.feat=np.concatenate([k*enc(v) for v,k in feat],-1).astype(np.float32);s.feat+=s.N.normal(0,.0016,s.feat.shape).astype(np.float32)
    def vq(s,f,K,it=3,ns=250000,eps=0.):
        N=s.N;f=f.astype(np.float32);q=f[N.choice(len(f),min(ns,len(f)),False)];v=np.floor(q[:,:min(8,q.shape[1])]/.03).astype(np.int64);_,u=np.unique(v,axis=0,return_index=True)
        a=q[N.permutation(u)[:K//2]];b=q[N.choice(len(q),min(len(q),K-len(a)),False)];C=np.unique(np.concatenate([a,b]),axis=0)
        for _ in range(it):
            i=cKDTree(C).query(q,eps=.4,workers=-1)[1];n=np.bincount(i,minlength=len(C));k=n>0;C=np.stack([np.bincount(i,q[:,j],len(C)) for j in range(q.shape[1])],1)[k]/n[k][:,None]
        i=cKDTree(C).query(f,eps=eps,workers=-1)[1];u,i=np.unique(i,return_inverse=True);return i,len(u)
    def mean(s,i,n,v):
        v=v.reshape(len(v),-1);c=np.bincount(i,minlength=n);return np.stack([np.bincount(i,v[:,j],n) for j in range(v.shape[1])],1)/c[:,None]
    def add(s,mask,i,n,ty,m=None,ph=None,ix=None):
        s.lab[mask]=i+s.tot;s.cols.append({k:s.mean(i,n,v[mask]) for k,v in s.L.items()});z=np.zeros(n);s.m.append(z if m is None else m);s.ph.append(z if ph is None else ph);s.ix.append(z if ix is None else ix);s.ty.append(np.full(n,ty));s.tot+=n;print(ty,n,s.tot,round(time.time()-T0,1),flush=True)
    def wave(s,mask,M,P,K,ty=0,g=5.,it=2):
        """pixels whose brightness goes up and down; M how much, P when"""
        m,p=M[mask],P[mask]%TAU;i,n=s.vq(np.concatenate([s.feat[mask],(m*g*np.cos(p))[:,None],(m*g*np.sin(p))[:,None]],1),K,it)
        a=np.bincount(i,m*np.cos(p),n);b=np.bincount(i,m*np.sin(p),n);s.add(mask,i,n,ty,np.hypot(a,b)/np.bincount(i,minlength=n),np.arctan2(b,a)%TAU)
    def stars(s,mask,SD,SP,ty=1):
        ll=(s.feat[mask].mean(-1)/.05).astype(int);key=(SP[mask].astype(int)*10000000+np.minimum(39,np.sqrt(SD[mask])*36).astype(int)*2000+(Y[mask]/20).astype(int)*20+np.clip(ll,0,19));u,i=np.unique(key,return_inverse=True);n=len(u);s.add(mask,i,n,ty,s.mean(i,n,SD[mask][:,None])[:,0],s.mean(i,n,SP[mask][:,None].astype(float))[:,0]/24*TAU)
    def loop(s,mask,A,K,ty,name,mx,w=1.,base=.5,dims=13,colour=False,extra=None,m=None,ph=None):
        """A: (pixels in mask, channels) of a loop, in light. Kept as one row of bytes per slot"""
        q=enc(A) if colour else np.sqrt(np.clip(A,0,None));N=s.N;t=q[N.choice(len(q),min(20000,len(q)),False)];mu=t.mean(0);V=np.linalg.svd(t-mu,full_matrices=False)[2][:dims];f=[(q-mu)@V.T*w+N.normal(0,.006,(len(q),V.shape[0])),s.feat[mask]*base]
        if extra is not None:f.append(extra[mask][:,None])
        i,n=s.vq(np.concatenate(f,1),K,2,60000,.3);s.add(mask,i,n,ty,None if m is None else s.mean(i,n,m[mask][:,None])[:,0],None if ph is None else s.mean(i,n,ph[mask][:,None])[:,0],ix=np.arange(n));s.loops.append((name,ty,A.shape[1],mx,s.mean(i,n,A)))
    def save(s,name,**meta):
        assert s.tot<65536 and s.lab.min()>=0,(s.tot,s.lab.min());cols={k:np.concatenate([c[k] for c in s.cols]) for k in s.L};ty=np.concatenate(s.ty);m,ph,ix=[np.concatenate(v) for v in(s.m,s.ph,s.ix)]
        od=np.lexsort((enc(sum(cols.values())).mean(-1),ty));rk=np.empty(s.tot,int);rk[od]=np.arange(s.tot);lab=rk[s.lab];q16=lambda v,mx:np.round(np.sqrt(np.clip(v/mx,0,1))*65535).astype('<u2')
        mxs={k:float(max(.25,min(8.,np.ceil(v.max()*4)/4))) for k,v in cols.items()};two=lambda a:[(a&255).astype(np.uint8),(a>>8).astype(np.uint8)]
        d=lab.astype(np.uint16);dd=d.copy();dd[:,1:]=d[:,1:]-d[:,:-1]
        parts=two(d)
        for k in s.L:parts+=[q16(cols[k][od],mxs[k])]
        parts+=[q16(m[od],2),np.round(ph[od]/TAU*65535%65536).astype('<u2'),ix[od].astype('<u2'),ty[od].astype(np.uint8)]
        for nm,t,C,mx,v in s.loops:parts.append(np.round(np.sqrt(np.clip(v/mx,0,1))*255).astype(np.uint8))
        raw=b''.join(p.tobytes() for p in parts);b=zlib.compress(raw,9);json.dump(dict(W=W,H=H,n=s.tot,layers=[[k,mxs[k]] for k in s.L],loops=[dict(name=nm,ty=t,C=C,mx=mx,n=len(v)) for nm,t,C,mx,v in s.loops],data=base64.b64encode(b).decode(),**meta),open(f'../packs/{name}.json','w'))
        print(name,'slots',s.tot,'raw',len(raw),'MB',round(len(b)*4/3/1e6,2),round(time.time()-T0,1),flush=True)
def show(img,f,s=1):Image.fromarray((enc(img)[::s,::s]*255).astype(np.uint8)).save(f'../shots/{f}.png')
def edge(L):
    """brushes run dry at the rim of the canvas: carry the colour out to it"""
    L[:3]=L[3:4];L[-3:]=L[-4:-3];L[:,:3]=L[:,3:4];L[:,-3:]=L[:,-4:-3];return L
def lanes(kinds,F,seed,ok=None,y0=0,y1=H):
    """things that fall for ever: each keeps to its own lane and the lane repeats, so one short loop is enough.
    kinds: list of (how many, radius x, radius y, repeat length, brightness, sway). Returns mask, brightness (pixels,F), and each lane's rank 0..1 (the control lets lanes in by rank)"""
    rr=np.random.default_rng(seed);own=np.full((H,W),-1,np.int32);near=np.zeros((H,W),np.float32);Ln=[]
    for n,rx,ry,per,b,sw in kinds:
        for i in range(n):
            x0=(i+rr.random())/n*W;Ln.append((x0,rx*rr.uniform(.85,1.15),ry,per,b*rr.uniform(.65,1.1),sw,rr.integers(0,5)/5*TAU,rr.random()*per,rr.random()));k=len(Ln)-1;a,c=int(max(0,x0-sw-rx*2.2)),int(min(W,x0+sw+rx*2.2+1));v=b*(1.2-np.abs(X[y0:y1,a:c]-x0)/(sw+rx*2.4));q=v>near[y0:y1,a:c];near[y0:y1,a:c][q]=v[q];own[y0:y1,a:c][q]=k
    if ok is not None:own[~ok]=-1
    m=own>=0;o=own[m];L=np.array(Ln,np.float32);x,y=X[m],Y[m];A=np.zeros((len(o),F),np.float32);l=L[o]
    for f in range(F):
        u=f/F;d=y-l[:,7]-u*l[:,3];d=(d+l[:,3]/2)%l[:,3]-l[:,3]/2;dx=x-l[:,0]-l[:,5]*np.sin(TAU*u+l[:,6]);A[:,f]=l[:,4]*np.exp(-(dx/l[:,1])**2-(d/l[:,2])**2)
    k=A.max(1)>.02;mm=m.copy();mm[m]=k;rk=np.zeros((H,W),np.float32);rk[m]=l[:,8];return mm,A[k],rk
