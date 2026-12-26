import numpy as np, math
from lib import *
z=np.load('falls.npz');M,D,fM,fD,cov,occ,wm,shore,u1,v1,o1,u2,v2,o2=[z[k] for k in('M','D','fM','fD','cov','occ','wm','shore','u1','v1','o1','u2','v2','o2')]
MOON,SUN=c3(.40,.58,.86),c3(1.,.58,.33);TAU=2*math.pi;NF=32
N=np.random.default_rng(23)
def lat(seed,py,pt,nx):return np.random.default_rng(seed).random((pt,py,nx)).astype(np.float32)
def sam(L,t,yy,xx):
    pt,py,nx=L.shape;return map_coordinates(L,[np.full(yy.shape,t%pt,np.float32),yy%py,xx%nx],order=1,mode='grid-wrap')
# ---- falling water: strands that stretch as they speed up; one loop = whole turns of the pattern
def fall(u,v,on,sd,W0,H0,turns,keep):
    L1,L2,L3,L4=lat(sd,8,1,40),lat(sd+1,16,1,64),lat(sd+2,32,1,96),lat(sd+3,8,4,24)
    s=np.sqrt(v*1.0+.05)*(H0/46.)              # farther down, the same drop takes less time, so it stretches
    st=.5*noise(W0*.18,900,sd+5,3)+.5*noise(W0*.06,900,sd+6,2)  # strands that stay put
    th=cl(np.abs(u)**1.5*.80+(.60-st)*.75+.02,0,1)   # how much flow it takes to wet this spot
    fr=[]
    for f in range(NF):
        t=f/NF;x=u*W0/34.+(sam(L4,t*4,s*.35,u*2.+9)-.5)*.8
        a=sam(L1,0,s*1.0-t*8*turns,x*1.6+30);b=sam(L2,0,s*2.0-t*16*turns,x*3.4+30);c=sam(L3,0,s*3.4-t*32*turns,x*7.0+30)
        q=.42*a+.34*b+.24*c
        fr.append(q)
    q=np.stack(fr);q=(q-q[:,on].mean())/q[:,on].std()
    body=np.clip(.50+.20*q+.55*(st-.5)*1.6,0,None)
    foam=np.clip(q*.5+st*1.2-.9,0,None)
    b=(body*(.55+.45*sm(v,0,.25))+.55*foam)*(.80+.35*np.exp(-((v-1)/.16)**2))
    edge=np.clip((1.04-np.abs(u)+.10*q*.5)*W0*.055,0,1)
    return np.clip(b,0,2.2)*on,edge*on*sm(v,0,.02),th,on
pad=26
def box(on):
    ys,xs=np.where(on);return slice(max(0,ys.min()-2),min(H,ys.max()+3)),slice(max(0,xs.min()-pad),min(W,xs.max()+pad))
b1,a1,t1,_=fall(u1,v1,o1&(np.abs(u1)<1.6),500,110,230,1,0);b2,a2,t2,_=fall(u2,v2,o2&(np.abs(u2)<1.35),520,205,250,1,0)
use2=a2.max(0)>0.02;B=np.where(use2,b2,b1);AL=np.where(use2,a2,a1);TH=np.where(use2,t2,t1)
del b1,b2,a1,a2
veil=.92*np.exp(-np.abs((X-808)/230)**3-((Y-812)/42)**2)*(.55+.9*noise(80,44,490,4))+.55*np.exp(-np.abs((X-803)/95)**3-((Y-572)/17)**2)*(.4+1.1*noise(50,26,491,3))
AL*=1-cl(veil)
isf=AL.max(0)>.02
wetM,wetD=c3(.155,.235,.335),c3(.80,.60,.50)
if __name__=='__main__':
    # ---- pool: the scene upside down, broken by rings from the plunge
    wy0=int(shore.min())-3;wY,wX=Y[wy0:],X[wy0:];d=np.maximum(wY-shore[None],0);p=np.clip((wY-800)/200,.02,1);yp=np.log(p*9+1)*5
    f0=.72;cfl=lambda f:np.clip((f-TH)/.16+.5,0,1)*np.clip(f/.1,0,1)   # at 0 the rock is really dry
    import sys;LV=((0.,0.,.22),(.4,.75,.8),(1.,1.2,1.15));lv=LV[int(sys.argv[1])]   # flow, white water, rings from the plunge
    def still(Lb,col,f=8):
        a=(AL[f]*cfl(lv[0]))[...,None];return Lb*(1-a*.93)+B[f][...,None]*col*a
    sM,sD=still(M,wetM),still(D,wetD);sM2,sD2=[np.stack([G(s[...,i],(2.0,.8)) for i in range(3)],-1) for s in(sM,sD)]
    warp=noise(230,60,481,3)[wy0:]
    NW=24
    def ripple(t):
        a=0
        for kx,ky,n,ph,am in((.017,2.1,1,0,.7),(-.011,3.4,1,2,.7),(.032,4.9,2,4,.45),(-.041,6.7,-2,1,.4),(.074,11.3,2,3,.25),(-.09,14.1,-3,2.5,.16)):
            a=a+am*np.sin(kx*wX/(.35+p*.9)+ky*yp-TAU*n*t+ph+warp*4)
        r=np.hypot((wX-806),(wY-812)*3.6);a=a+lv[2]*(1.5*np.exp(-r/330)*np.sin(r/15-TAU*3*t+warp*5)+.8*np.exp(-r/420)*np.sin(r/8.3-TAU*5*t+warp*8))
        return a
    WM,WD=[],[]
    for k in range(NW):
        t=k/NW;a=ripple(t);b=ripple(t+.13)
        sy=806-np.maximum(wY-812,0)*2.6-(1.2+a*(1.2+11*p)*np.clip(d/18,0,1));sx=wX+b*(.6+5.5*p)
        fr=np.clip(.62+.10*a*p-.12*p,.25,.85)[...,None];r=np.hypot((wX-806)/210,(wY-810)/34)
        ch=np.clip(np.exp(-r*r*1.1)*(.55+.45*np.sin(a*2.2+wX*.13+TAU*2*t)+.35*a),0,1.4)[...,None]*lv[1]     # white water where it lands
        gl=lv[1]*np.clip(a-1.15,0,None)[...,None]*np.exp(-np.hypot((wX-806)/520,(wY-840)/90))[...,None]
        o=[]
        for s,bd,w in((sM2,c3(.0035,.0100,.0150),wetM),(sD2,c3(.035,.042,.045),wetD)):
            q=np.stack([map_coordinates(s[...,i],[np.clip(sy,0,H-1),np.clip(sx,0,W-1)],order=1) for i in range(3)],-1)*fr*c3(.86,.97,1.)+bd
            q=q*(1-np.minimum(1,ch*.8))+w*ch*.85+w*gl*.35;o.append(q*(1-.5*np.exp(-d/3.))[...,None])
        WM.append(o[0]);WD.append(o[1])
    WM,WD=np.stack(WM),np.stack(WD);m=wm[wy0:][None,...,None]
    sM,sD=still(M,wetM,0),still(D,wetD,0)
    c=(1-cov[wy0:])[None,...,None]
    WM=(sM[wy0:]*(1-m)+WM*m)*c+fM[wy0:];WD=(sD[wy0:]*(1-m)+WD*m)*c+fD[wy0:]
    isw=np.zeros((H,W),bool);isw[wy0:]=(wm[wy0:]*(1-cov[wy0:]))>.02
    k=(1-cov)[...,None];BM,BD=M*k+fM,D*k+fD
    ds=isw[wy0:];np.savez(f'pool{sys.argv[1]}.npz',WM=WM[:,ds],WD=WD[:,ds])
    if sys.argv[1]=='1':np.savez('water.npz',BM=BM,BD=BD,isw=isw,wy0=wy0,B=B[:,isf].astype(np.float32),AL=(AL*(1-cov))[:,isf].astype(np.float32),TH=TH,isf=isf&~isw,isf0=isf,cov=cov,occ=occ)
