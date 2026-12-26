import numpy as np, math, json, base64, zlib, time
from scipy.spatial import cKDTree
from lib import *
z=np.load('water.npz');BM,BD,isw,B,AL,TH,isf,isf0,cov,occ=[z[k] for k in('BM','BD','isw','B','AL','TH','isf','isf0','cov','occ')];wy0=int(z['wy0'])
N=np.random.default_rng(5);TAU=2*math.pi;T0=time.time()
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
lab=np.full((H,W),-1,np.int64);cols={k:[] for k in('A','D','m','ph','ty','ix')};tot=0
def add(mask,i,n,ty,m=None,ph=None,ix=None):
    global tot
    lab[mask]=i+tot;cols['A'].append(mean(i,n,BM[mask]));cols['D'].append(mean(i,n,BD[mask]))
    for k,v in(('m',m),('ph',ph),('ix',ix)):cols[k].append(np.zeros(n) if v is None else v)
    cols['ty'].append(np.full(n,ty));tot+=n;print(ty,n,tot,round(time.time()-T0,1),flush=True)
# stars
SD=np.zeros((H,W),np.float32);SP=np.zeros((H,W),np.int32)
for i in range(700):
    x,y=N.random()*W,N.random()**1.2*330;big=i<18;b=N.uniform(.25,.7) if big else .03+.28*N.random()**3;s=N.uniform(.95,1.25) if big else N.uniform(.62,.85)
    k=8 if big else 3;x0,y0=int(x),int(y);ys=slice(max(0,y0-k),y0+k+1);xs=slice(max(0,x0-k),min(W,x0+k+1));d2=(X[ys,xs]-x)**2+(Y[ys,xs]-y)**2
    g=b*np.exp(-d2/(2*s*s));w=g>SD[ys,xs];SP[ys,xs]=np.where(w,i%24,SP[ys,xs]);SD[ys,xs]=np.maximum(SD[ys,xs],g)
SD*=(1-np.clip(G(occ,1.6)*1.7,0,1))*(1-.8*np.exp(-np.hypot(X-1168,Y-128)/150))*np.clip(1-cov*1.02,0,1)
# drifting veil: strongest where the water lands
MM=(.050*np.exp(-((X-808)/290)**2-((Y-782)/58)**2)+.022*np.exp(-((X-803)/170)**2-((Y-560)/46)**2)+.010*np.exp(-((Y-318)/34)**2)*(np.abs(X-800)<260))*(.35+noise(150,60,91,3))*np.clip(1-cov*1.02,0,1)
MP=X*TAU/330-Y*TAU/420+noise(170,80,92,3)*8
iss=(SD>.004)&~isw&~isf;st=~(isw|isf|iss)
eM,eD=enc(BM),enc(BD);base=np.concatenate([eM,.85*eD],-1)+N.normal(0,.0016,(H,W,6)).astype(np.float32)
def phase(i,n,m,p):
    a=np.bincount(i,m*np.cos(p),n);b=np.bincount(i,m*np.sin(p),n);return np.hypot(a,b)/np.bincount(i,minlength=n),np.arctan2(b,a)%TAU
m,p=MM[st],MP[st]%TAU;g=5.;i,n=vq(np.concatenate([base[st],(m*g*np.cos(p))[:,None],(m*g*np.sin(p))[:,None]],1),36000,2);a,b=phase(i,n,m,p);add(st,i,n,0,a,b)
key=SP[iss]*10000000+np.minimum(39,np.sqrt(SD[iss])*36).astype(int)*2000+(Y[iss]/20).astype(int)*20+(enc(BD[iss]).mean(-1)/.05).astype(int);u,i=np.unique(key,return_inverse=True);n=len(u);add(iss,i,n,2,mean(i,n,SD[iss][:,None])[:,0],mean(i,n,SP[iss][:,None].astype(float))[:,0]/24*TAU)
PL=[np.load(f'pool{k}.npz') for k in range(3)];wa=np.concatenate([p['WM'] for p in PL]).transpose(1,0,2);wd=np.concatenate([p['WD'] for p in PL]).transpose(1,0,2);q=np.concatenate([enc(wa).reshape(len(wa),-1),.7*enc(wd).reshape(len(wa),-1)],1)
s=q[N.choice(len(q),20000,False)];mu=s.mean(0);V=np.linalg.svd(s-mu,full_matrices=False)[2][:14]
i,n=vq((q-mu)@V.T+N.normal(0,.009,(len(q),14)),8000,2,60000,.6);add(isw,i,n,3,ix=np.arange(n));wl=np.concatenate([mean(i,n,wa.reshape(len(wa),-1)).reshape(n,72,3),mean(i,n,wd.reshape(len(wd),-1)).reshape(n,72,3)],-1)
sel=isf[isf0];b_=B[:,sel].T;a_=AL[:,sel].T;q=np.concatenate([np.sqrt(np.clip(b_*a_,0,None)),.6*a_],1);s=q[N.choice(len(q),20000,False)];mu=s.mean(0);V=np.linalg.svd(s-mu,full_matrices=False)[2][:13]
i,n=vq(np.concatenate([(q-mu)@V.T,TH[isf][:,None]*1.4,base[isf]*.5],1),7500,2,60000);add(isf,i,n,4,TH_ if False else mean(i,n,TH[isf][:,None])[:,0],np.clip(mean(i,n,MM[isf][:,None])[:,0]/.09,0,.999)*TAU,ix=np.arange(n));fb_,fa_=mean(i,n,b_*a_),mean(i,n,a_)
assert tot<65536 and lab.min()>=0
C={k:np.concatenate(v) for k,v in cols.items()};od=np.lexsort((enc(C['A']).mean(-1),C['ty']));rk=np.empty(tot,int);rk[od]=np.arange(tot);lab=rk[lab]
for k in C:C[k]=C[k][od]
q16=lambda v,mx:np.round(np.sqrt(np.clip(v/mx,0,1))*65535).astype('<u2');q8=lambda v,mx:np.round(np.sqrt(np.clip(v/mx,0,1))*255).astype(np.uint8)
parts=[q16(C['A'],2),q16(C['D'],2),q16(C['m'],2),np.round(C['ph']/TAU*65535).astype('<u2'),C['ix'].astype('<u2'),C['ty'].astype(np.uint8),q8(wl[...,:3],1),q8(wl[...,3:],2),q8(fb_,2.5),q8(fa_,1)]
d=lab.astype(np.uint16);raw=b''.join(p.tobytes() for p in[(d&255).astype(np.uint8),(d>>8).astype(np.uint8)]+parts);b=zlib.compress(raw,9)
json.dump(dict(W=W,H=H,n=tot,nw=len(wl),nf=len(fb_),data=base64.b64encode(b).decode()),open('falls.json','w'));print('slots',tot,'raw',len(raw),'b64',len(b)*4//3)
