"""The passage behind the mouth of the cave, as an eleventh room that ends like all the others, so the first room follows it without a seam.
Only its last six metres are ever seen. The lip has the shape of the cliff in ../gate/field.py; deeper in it is the cave's own stone. python3 mouth.py, then python3 bake.py 10"""
import os,sys,math,time,numpy as np
from numba import njit,prange
from rock import *
from shape import lk,build,Z0,Z1,own
import plan
from plan import L,JO,PAD
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gate'))
CAP=3.4
K=np.array([JO[0],(1.,.55,2.35,3.3,1.5),(4.4,.55,2.25,3.2,1.5),(5.8,.70,1.80,2.75,1.48),(7.2,1.25,1.70,2.40,1.5),(L-1.9,1.70,1.95,2.55,1.5),(L,0.,1.42,2.30,1.46),(L+1.9,-1.70,1.95,2.55,1.5),(L+PAD+1.9,-1.1,2.4,2.7,1.52)],float)
def cut():
    from field import full
    @njit(parallel=True)
    def polar(nt,nz,z0,ds,K):
        R=np.full((nt,nz),CAP)
        for a in prange(nt):
            th=(a+.5)/nt*2*math.pi;c=math.cos(th);s=math.sin(th)
            for b in range(nz):
                z=z0+(b+.5)*ds
                if z<4.2 or z>7.6:continue
                cx=lk(z,K,1);r=.45;pr=r
                while r<CAP:
                    d=full(cx+c*r,s*r,z-L)
                    if d<.002:
                        lo=pr;hi=r
                        for q in range(9):
                            m=.5*(lo+hi)
                            if full(cx+c*m,s*m,z-L)<0:hi=m
                            else:lo=m
                        r=hi;break
                    pr=r;r+=max(.008,d*.55)
                R[a,b]=min(r,CAP)
        return R
    nz,nt=1660,2048;ds=L/1128;t=time.time();Rc=polar(nt,nz,Z0,ds,K);print('lip',round(time.time()-t),flush=True)
    R,D,F,P=build(nz,nt,K,np.array([0,0,-50.,0,1,1.]),np.zeros(4),10);Z=Z0+(np.arange(nz)+.5)*ds
    w=np.clip((Z-6.05)/1.1,0,1);w=(w*w*(3-2*w))[None];Rn=(Rc*(1-w)+R*w).astype(np.float32);r0=R+D
    from scipy.ndimage import gaussian_filter as G
    D=np.where(w<1,(G(Rn,(90,60),mode=('wrap','nearest'))-Rn)*(1-w)+D*w,D).astype(np.float32);th=(np.arange(nt)+.5)/nt*2*np.pi;y=np.sin(th)[:,None]*Rn;fl=np.clip((-y-1.0)/.44,0,1);F=np.where(w<1,fl*fl*(3-2*fl),F).astype(np.float32)
    P=P*w[...,None].astype(np.float32);np.savez('room10.npz',R=Rn,D=D,F=F,P=P,K=K);np.save('lip.npy',Rc[::4,::2])
    for z in(4.6,5.,5.3,5.5,5.7,5.9,6.2):i=int((z-Z0)/ds);print(z-L,'open',round(float((Rc[:,i]>CAP-.05).mean()),2),'half width',Rc[[0,nt//2],i].round(2),'top',Rc[nt//4,i].round(2))
@njit(parallel=True,cache=True)
def gather(R,B,cxs,X,Y,Z,N,V,VN,W,op):
    n=len(X);o=np.zeros(n)
    for i in prange(n):
        h=0.
        for k in range(len(V)):
            dx=V[k,0]-X[i];dy=V[k,1]-Y[i];dz=V[k,2]-Z[i];d2=dx*dx+dy*dy+dz*dz;l=math.sqrt(d2)+1e-6;a=(N[i,0]*dx+N[i,1]*dy+N[i,2]*dz)/l;b=-(VN[k,0]*dx+VN[k,1]*dy+VN[k,2]*dz)/l
            if a<=0 or b<=0:continue
            g=a*b/(d2+.12)*W[k]
            if g<1e-5:continue
            h+=g*op(R,B,cxs,X[i],Y[i],Z[i],V[k,0]+VN[k,0]*.05,V[k,1]+VN[k,1]*.05,V[k,2]+VN[k,2]*.05,h3(i,k,3,7))
        o[i]=h
    return o
def light(R,balls,cxs,X,Y,Z,M,MS,torch):
    """what comes back off the stones that the first torch lights, and the evening that falls in at the mouth. One number each for every point"""
    import bake
    op=bake.open_;x=X[:M].reshape(MS,MS);y=Y[:M].reshape(MS,MS);z=Z[:M].reshape(MS,MS);P=np.stack([x,y,z],-1);Q=np.concatenate([P[-1:],P,P[:1]],0);n=np.cross(Q[2:]-Q[:-2],np.gradient(P,axis=1));cx=np.interp(z,Z0+(np.arange(len(cxs))+.5)*(Z1-Z0)/len(cxs),cxs);n*=np.sign(n[...,0:1]*(cx-x)[...,None]+n[...,1:2]*(-y)[...,None]+1e-9);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    g=np.random.default_rng(3);T=np.array(torch,float)+[0,.15,0]
    # stones lit by the torch, in this passage and in the first two metres of the room behind it
    zz=np.linspace(6.2,14.,120);tt=np.linspace(0,2*np.pi,128,endpoint=False);nt,nz=R.shape;dz=(Z1-Z0)/nz;ib=np.clip(((zz-Z0)/dz).astype(int),0,nz-1);ia=(tt/(2*np.pi)*nt).astype(int);r=R[ia][:,ib];p=np.stack([cxs[ib][None]+np.cos(tt)[:,None]*r,np.sin(tt)[:,None]*r,np.broadcast_to(zz,r.shape)],-1);q=np.concatenate([p[-1:],p,p[:1]],0);m=np.cross(q[2:]-q[:-2],np.gradient(p,axis=1));ar=np.linalg.norm(m,axis=-1)/2;m/=np.linalg.norm(m,axis=-1,keepdims=True)+1e-9;ctr=np.stack([cxs[ib][None]-p[...,0],-p[...,1],0*p[...,2]],-1);m*=np.sign((m*ctr).sum(-1,keepdims=True)+1e-9)
    p=(p+m*.04).reshape(-1,3);m=m.reshape(-1,3);ar=ar.ravel();d=T-p;d2=(d*d).sum(-1);co=np.clip((m*d).sum(-1)/np.sqrt(d2),0,1);vis=bake.reach(R,balls,cxs,p[:,0].copy(),p[:,1].copy(),p[:,2].copy(),T[None]);E=co/(d2+.42)*vis*ar;k=g.choice(len(E),260,p=E/E.sum());Wt=np.full(260,E.sum()/260*.30/np.pi)
    N=n.reshape(-1,3);A=[np.ascontiguousarray(a[:M]) for a in(X,Y,Z)];b1=gather(R,balls,cxs,*A,N,p[k],m[k],Wt,op)
    # once more round
    zi=A[2];w2=np.where(zi>5.2,b1,0)*np.where(zi>5.2,1,0);ar2=(np.linalg.norm(np.cross(Q[2:]-Q[:-2],np.gradient(P,axis=1)),axis=-1)/2).ravel();e=w2*ar2;k=g.choice(M,200,p=e/e.sum());b2=gather(R,balls,cxs,*A,N,np.stack([a[k] for a in A],-1)+N[k]*.03,N[k],np.full(200,e.sum()/200*.30/np.pi),op)
    # the evening: a patchy sky, seen through the mouth
    ph=g.random(150)*2*np.pi;rr=np.sqrt(g.random(150));S=np.stack([.65+rr*np.cos(ph)*2.0,.55+rr*np.sin(ph)*1.9,np.full(150,4.75)],-1);SN=np.broadcast_to([0,-.35,.937],S.shape).copy();dy=gather(R,balls,cxs,*A,N,S,SN,np.full(150,12./150/np.pi),op)
    o=b1+b2*1.3;print('bounce',np.percentile(o[zi>5.4],[5,50,95,99]).round(4),'day',np.percentile(dy[zi>5.4],[5,50,95]).round(4),flush=True)
    f=lambda v,s:np.concatenate([np.sqrt(np.clip(v/s,0,1)),np.zeros(len(X)-M)]).astype(np.float32)
    return f(o,.016),f(dy,.6)
if __name__=='__main__':cut()
