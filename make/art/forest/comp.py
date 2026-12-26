import numpy as np, math
from paint import W,H,X,Y,FX,FY,G,cl,sm,c3,noise,enc,WARM,map_coordinates
from PIL import Image
z=np.load('layers.npz');A,F,fA,fF,cov,occ,wm,shore=[z[k] for k in('A','F','fA','fF','cov','occ','wm','shore')]
N=np.random.default_rng(3);TAU=2*math.pi
# ---- stars
SD=np.zeros((H,W),np.float32);SP=np.zeros((H,W),np.int32);best=np.zeros((H,W),np.float32)
for i in range(1500):
    x,y=N.random()*W,N.random()**1.25*560
    big=i<46;b=(.25+.5*N.random()) if big else .03+.30*N.random()**3.2;s=N.uniform(.95,1.35) if big else N.uniform(.62,.85)
    x0,y0=int(x),int(y);k=9 if big else 3
    ys=slice(max(0,y0-k),min(H,y0+k+1));xs=slice(max(0,x0-k),min(W,x0+k+1))
    d2=(X[ys,xs]-x)**2+(Y[ys,xs]-y)**2;g=b*(np.exp(-d2/(2*s*s))+(.055*np.exp(-np.sqrt(d2)/2.3) if big else 0))
    w=g>best[ys,xs];best[ys,xs]=np.where(w,g,best[ys,xs]);SP[ys,xs]=np.where(w,i%24,SP[ys,xs]);SD[ys,xs]+=g
SD*=(1-np.clip(G(occ,1.6)*1.7,0,1))*(1-.35*sm(Y,350,560))*np.clip(1-cov*1.02,0,1)
# ---- flame loop, 40 frames, noise wraps in time
NF=40;x0,x1,y0,y1=FX-84,FX+84,FY-190,FY+16
gx,gy=X[y0:y1,x0:x1],Y[y0:y1,x0:x1]
def lat(seed,py,pt,nx=16):return np.random.default_rng(seed).random((pt,py,nx)).astype(np.float32)
def sam(L,t,yy,xx):
    pt,py,nx=L.shape;return map_coordinates(L,[np.full(yy.shape,t%pt,np.float32),yy%py,xx%nx],order=1,mode='grid-wrap')
L1,L2,L3=lat(1,6,4),lat(2,12,8),lat(3,24,8)
fl=np.zeros((NF,)+gx.shape,np.float32)
for f in range(NF):
    t=f/NF;v=(FY+4-gy)/128;u=(gx-FX)/50
    wob=(sam(L1,t*4,v*2.0-t*6+50,u*.6+3)-.5)*1.5+(sam(L2,t*8,v*4.5-t*12+50,u*1.2+5)-.5)*.6
    up=np.clip(v,0,1.4);uu=u+wob*up**.9*1.05
    wd=.92*np.sqrt(np.clip(v+.09,0,1))*np.clip(1.08-v,0,1)**.75*1.35
    body=1-(np.abs(uu)/np.maximum(wd,.02))**1.6
    er=sam(L2,t*8+3,v*3.6-t*12+20,uu*2.6+4)*.6+sam(L3,t*8,v*8-t*24+20,uu*4.6+2)*.4
    q=(body*1.08-(er-.25)*(.35+1.85*up)+.06)*np.clip((wd*50-1.5)/4,0,1)
    fl[f]=np.clip(q,0,1)**1.35*np.clip((v+.10)/.12,0,1)*np.clip(1.25-v*.75,0,1)
fl=np.stack([G(a,.9) for a in fl])
fire=lambda i:np.stack([2.3*i**1.1,1.15*i**1.9,.30*i**3.4],-1)
fm=np.zeros((H,W,3),np.float32);fm[y0:y1,x0:x1]=np.mean([fire(a) for a in fl],0)
# ---- pond
scA=A+SD[...,None]*c3(.9,.96,1.)*.8;scF=F+fm+np.stack([G(fm[...,i],16) for i in range(3)],-1)*.45
NW=24;wy0=int(shore.min())-3
wY,wX=Y[wy0:],X[wy0:];sh=shore[None];d=np.maximum(wY-sh,0);p=np.clip((wY-762)/238,.02,1);yp=np.log(p*9+1)*5
scA2,scF2=[np.stack([G(s[...,i],(1.6,.5)) for i in range(3)],-1) for s in(scA,scF)]
def ripple(t):
    a=0
    for kx,ky,n,ph,am in((.017,2.1,1,0,.8),(-.011,3.4,1,2,.8),(.032,4.9,2,4,.45),(-.041,6.7,-2,1,.4),(.006,8.8,1,5,.5),(.074,11.3,2,3,.25),(-.09,14.1,-3,2.5,.16)):
        a=a+am*np.sin(kx*wX/(.35+p*.9)+ky*yp-TAU*n*t+ph+warp*4)
    return a
warp=noise(230,60,81,3)[wy0:]
body=c3(.0022,.0075,.0100)
def water(t):
    a=ripple(t);b=ripple(t+.13)
    sy=770-np.maximum(wY-772,0)*2.15-(1.2+a*(1.0+10*p)*np.clip(d/26,0,1));sx=wX+b*(.6+5.5*p)
    fres=np.clip(.50+.10*a*p-.10*p,.2,.75)[...,None]
    o=[]
    for s in(scA2,scF2):o.append(np.stack([map_coordinates(s[...,i],[np.clip(sy,0,H-1),np.clip(sx,0,W-1)],order=1) for i in range(3)],-1)*fres*c3(.86,.97,1.))
    o[0]+=body*(1+.25*a)[...,None]
    e=(1-.55*np.exp(-d/3.5))[...,None]
    return o[0]*e,o[1]*e
wl=[water(k/NW) for k in range(NW)]
WA=np.stack([w[0] for w in wl]);WF=np.stack([w[1] for w in wl])
m=wm[wy0:][None,...,None];c=(1-cov[wy0:])[None,...,None]
WA=(A[wy0:]*(1-m)+WA*m)*c+fA[wy0:];WF=(F[wy0:]*(1-m)+WF*m)*c+fF[wy0:]
# final still base
c=(1-cov)[...,None];BA=A*c+fA;BF=F*c+fF
isw=np.zeros((H,W),bool);isw[wy0:]=(wm[wy0:]*(1-cov[wy0:]))>.02
BA[wy0:]=np.where(isw[wy0:,:,None],WA[0],BA[wy0:]);BF[wy0:]=np.where(isw[wy0:,:,None],WF[0],BF[wy0:])
if __name__=='__main__':
    im=BA+BF;im=im+SD[...,None]*c3(.9,.96,1.);im[y0:y1,x0:x1]+=fire(fl[7])
    Image.fromarray((enc(im)*255).astype(np.uint8)).save('p.png')
    np.savez('comp.npz',BA=BA,BF=BF,SD=SD,SP=SP,fl=fl,WA=WA,WF=WF,isw=isw,wy0=wy0,cov=cov)
