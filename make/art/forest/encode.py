import numpy as np, math, json, base64, zlib, time
from scipy.spatial import cKDTree
from paint import W,H,X,Y,FX,FY,G,cl,sm,c3,noise,enc
z=np.load('comp.npz');BA,BF,SD,SP,fl,WA,WF,isw,cov=[z[k] for k in('BA','BF','SD','SP','fl','WA','WF','isw','cov')];wy0=int(z['wy0'])
DU=np.load('dusk.npy');N=np.random.default_rng(5);TAU=2*math.pi;T0=time.time()
def vq(f,K,it=3,ns=250000,eps=0.):
    f=f.astype(np.float32);s=f[N.choice(len(f),min(ns,len(f)),False)]
    v=np.floor(s[:,:min(8,s.shape[1])]/.03).astype(np.int64);_,u=np.unique(v,axis=0,return_index=True)
    a=s[N.permutation(u)[:K//2]];b=s[N.choice(len(s),min(len(s),K-len(a)),False)];C=np.unique(np.concatenate([a,b]),axis=0)
    for _ in range(it):
        i=cKDTree(C).query(s,eps=.4,workers=-1)[1];n=np.bincount(i,minlength=len(C));k=n>0
        C=np.stack([np.bincount(i,s[:,j],len(C)) for j in range(s.shape[1])],1)[k]/n[k][:,None]
    i=cKDTree(C).query(f,eps=eps,workers=-1)[1];u,i=np.unique(i,return_inverse=True);return i,len(u)
def mean(i,n,v):
    v=v.reshape(len(v),-1);c=np.bincount(i,minlength=n);return np.stack([np.bincount(i,v[:,j],n) for j in range(v.shape[1])],1)/c[:,None]
lab=np.full((H,W),-1,np.int64);cols={k:[] for k in('A','F','D','m','ph','ty','ix','x','y')};tot=0
def add(mask,i,n,ty,m=None,ph=None,ix=None,x=None,y=None):
    global tot
    lab[mask]=i+tot;cols['A'].append(mean(i,n,BA[mask]));cols['F'].append(mean(i,n,BF[mask]));cols['D'].append(mean(i,n,DU[mask]))
    for k,v in(('m',m),('ph',ph),('ix',ix),('x',x),('y',y)):cols[k].append(np.zeros(n) if v is None else v)
    cols['ty'].append(np.broadcast_to(ty,(n,)));tot+=n;print(n,tot,round(time.time()-T0,1),flush=True)
# movers: fireflies wander on closed loops, embers rise
mov=[]
for i,(cx,cy) in enumerate([(420,590),(330,690),(640,560),(955,585),(1240,610),(1215,700),(690,470),(1020,520),(480,470),(1290,480)]):
    a=N.uniform(60,105);mov.append(dict(k=0,x=cx,y=cy,ax=a,ay=a*N.uniform(.35,.55),n=[int(N.integers(1,3)),int(N.integers(2,4)),int(N.integers(1,3)),3],p=[round(v,3) for v in N.random(4)*TAU],s=round(N.uniform(.85,1.35),2),w=round(N.uniform(.5,.95),2),q=round(N.random()*TAU,2)))
for i in range(58):
    cx=N.uniform(170,1430);cy=N.uniform(430,700) if abs(cx-800)>330 else N.uniform(520,650);a=N.uniform(7,18);cy=min(cy,690);dp=.42+.5*N.random()
    mov.append(dict(k=0,x=round(cx),y=round(cy),ax=a,ay=a*.7,n=[1,2,1,3],p=[round(v,3) for v in N.random(4)*TAU],s=round(dp,2),w=round(N.uniform(.35,.9),2),q=round(N.random()*TAU,2)))
for i in range(9):mov.append(dict(k=1,x=FX+round(N.uniform(-16,16)),y=FY-70,dx=round(N.uniform(-26,40)),h=round(N.uniform(170,290)),P=round(N.uniform(4.5,8),2),q=round(N.random(),3),a=round(N.uniform(6,16),1),s=round(N.uniform(.5,.8),2)))
Tm=60.
def pos(o,u):
    if o['k']==0:
        a=lambda n,p:np.sin(TAU*n*u+p)
        return o['x']+o['ax']*(.7*a(o['n'][0],o['p'][0])+.3*a(o['n'][1],o['p'][1])),o['y']+o['ay']*(.7*a(o['n'][2],o['p'][2])+.3*a(o['n'][3],o['p'][3]))
    return o['x']+o['dx']*u+np.sin(u*7+o['q']*9)*o['a']*u,o['y']-o['h']*u
own=np.full((H,W),-1);dist=np.full((H,W),1e9,np.float32)
for j,o in enumerate(mov):
    px,py=pos(o,np.linspace(0,1,900));rad=(23 if o['k']==0 else 7)*o['s']+1
    xa,xb,ya,yb=[int(v) for v in(max(0,px.min()-rad),min(W,px.max()+rad+2),max(0,py.min()-rad),min(H,py.max()+rad+2))]
    d=cKDTree(np.stack([px,py],1)).query(np.stack([X[ya:yb,xa:xb].ravel(),Y[ya:yb,xa:xb].ravel()],1),workers=-1)[0].reshape(yb-ya,xb-xa)
    q=d/o['s']*(1 if o['k']==0 else 3);w=(d<rad)&(q<dist[ya:yb,xa:xb]);dist[ya:yb,xa:xb][w]=q[w];own[ya:yb,xa:xb][w]=j
# mist and smoke
MM=.013*np.exp(-((Y-606)/40)**2)*(.3+noise(300,60,91,3))*np.clip(1-cov*1.02,0,1)*(1-np.exp(-((X-FX)/90)**2)*.7)
MP=X*TAU/460+noise(260,60,92,3)*7
hh=FY-120-Y;cx=FX+hh*.10+22*np.sin(hh/75)*sm(hh,0,200);wd=13+np.maximum(hh,0)*.17
SM=.030*np.exp(-((X-cx)/wd)**2)*sm(hh,8,90)*np.exp(-np.maximum(hh,0)/230)*(.4+noise(40,60,93,3));SQ=hh*TAU/120-noise(60,70,94,3)*9
sk=SM>.0012
fy,fx=slice(FY-190,FY+16),slice(FX-84,FX+84);isf=np.zeros((H,W),bool);isf[fy,fx]=fl.max(0)>.006
ism=(own>=0)&~isf&~isw;iss=(SD>.004)&~isw&~isf&~ism;sk&=~(isw|isf|ism|iss);st=~(isw|isf|ism|iss|sk)
SM[hh<8]=0;BA[iss|isf]+=(SM[iss|isf]*.5)[:,None]*c3(.8,.9,1.)
eA,eT=enc(BA),enc(BA+BF)
base=np.concatenate([eA,eT,.55*enc(BA+DU)],-1)+N.normal(0,.0016,(H,W,9)).astype(np.float32)
def phase(i,n,m,p):
    a=np.bincount(i,m*np.cos(p),n);b=np.bincount(i,m*np.sin(p),n);return np.hypot(a,b)/np.bincount(i,minlength=n),np.arctan2(b,a)%TAU
for mask,M,P,K,ty in((st,MM,MP,14000,0),(sk,SM,SQ,3000,1)):
    m,p=M[mask],P[mask]%TAU;g=9.;i,n=vq(np.concatenate([base[mask],(m*g*np.cos(p))[:,None],(m*g*np.sin(p))[:,None]],1),K,2)
    a,b=phase(i,n,m,p);BA_=None;add(mask,i,n,ty,a,b)
    # keep the average brightness when a phase cancels: fold the lost half into A
    cols['A'][-1]+=(.5*(mean(i,n,m[:,None])[:,0]-a))[:,None]*(c3(.42,.86,1.) if ty==0 else c3(.8,.9,1.))
db=(enc(DU[iss]).mean(-1)/.07).astype(int);key=((SP[iss]*40+np.minimum(39,np.sqrt(SD[iss])*36).astype(int))*40+(Y[iss]/30).astype(int))*20+db;u,i=np.unique(key,return_inverse=True);n=len(u)
add(iss,i,n,2,mean(i,n,SD[iss][:,None])[:,0],mean(i,n,SP[iss][:,None].astype(float))[:,0]/24*TAU)
ds=isw[wy0:];wa=WA[:,ds].transpose(1,0,2);wf=WF[:,ds].transpose(1,0,2);q=np.concatenate([enc(wa+wf).reshape(len(wa),-1),enc(wa[:,::4]).reshape(len(wa),-1)*.7],1)
s=q[N.choice(len(q),20000,False)];mu=s.mean(0);V=np.linalg.svd(s-mu,full_matrices=False)[2][:10]
i,n=vq((q-mu)@V.T+N.normal(0,.009,(len(q),10)),4200,2,60000,.6);add(isw,i,n,3,ix=np.arange(n))
wl=np.concatenate([mean(i,n,wa.reshape(len(wa),-1)).reshape(n,24,3),mean(i,n,wf.reshape(len(wf),-1)).reshape(n,24,3)],-1)
f=fl[:,isf[fy,fx]].T;fq=np.sqrt(f);mu=fq.mean(0);V=np.linalg.svd(fq[::3]-mu,full_matrices=False)[2][:14]
i,n=vq(np.concatenate([(fq-mu)@V.T,base[isf]*1.0],1),4000,2,30000);add(isf,i,n,4,ix=np.arange(n));ff=mean(i,n,f)
jx,jy=X+N.uniform(-.5,.5,(H,W))*0,Y;o=own[ism];d=dist[ism];xx,yy=X[ism],Y[ism]
cell=np.where((o>=len(mov)-9)|(d<4.5),2,np.where(d<10,5,8));jt=N.uniform(-.5,.5,(2,len(o)))*np.where(cell==2,.9,cell*.8)
lum=eT[ism].mean(-1);lq=np.round(lum/np.where(cell==2,.07,.05)).astype(np.int64)
kx,ky=((xx+jt[0])//cell).astype(np.int64),((yy+jt[1])//cell).astype(np.int64)
so=SM[ism]>MM[ism];mm=np.where(so,SM[ism],MM[ism]);mp=np.where(so,SQ[ism],MP[ism])%TAU
u,i=np.unique((((so*3+np.searchsorted([2,5,8],cell))*1000+kx)*600+ky)*64+lq,return_inverse=True);n=len(u)
a,b=phase(i,n,mm+1e-7,mp)
add(ism,i,n,5,a,b,ix=np.round(mean(i,n,so[:,None].astype(float))[:,0]),x=mean(i,n,xx[:,None])[:,0],y=mean(i,n,yy[:,None])[:,0])
assert tot<65536 and lab.min()>=0
C={k:np.concatenate(v) for k,v in cols.items()}
od=np.lexsort((enc(C['A']+C['F']).mean(-1),C['ty']));rk=np.empty(tot,int);rk[od]=np.arange(tot);lab=rk[lab]
for k in C:C[k]=C[k][od]
q16=lambda v,mx:np.round(np.sqrt(np.clip(v/mx,0,1))*65535).astype('<u2')
parts=[q16(C['A'],4),q16(C['F'],8),q16(C['D'],2),q16(C['m'],2),np.round(C['ph']/TAU*65535).astype('<u2'),C['ix'].astype('<u2'),np.round(C['x']*16).astype('<u2'),np.round(C['y']*16).astype('<u2'),C['ty'].astype(np.uint8)]
q8=lambda v,mx:np.round(np.sqrt(np.clip(v/mx,0,1))*255).astype(np.uint8)
parts+=[q8(wl[...,:3],2),q8(wl[...,3:],4),q8(ff,1)]
d=lab.astype(np.uint16);parts=[(d&255).astype(np.uint8),(d>>8).astype(np.uint8)]+parts
raw=b''.join(p.tobytes() for p in parts);b=zlib.compress(raw,9)
json.dump(dict(W=W,H=H,n=tot,nw=len(wl),nf=len(ff),FX=FX,FY=FY,movers=mov,data=base64.b64encode(b).decode()),open('painting.json','w'))
print('slots',tot,'raw',len(raw),'b64',len(b)*4//3,round(time.time()-T0,1))
