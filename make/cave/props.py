"""Things lying about in the cave: stones big and small, balanced stones, clay pots, a stone bench, a ring of embers, and torches on the wall.
Writes meshes per bay (position, normal, colour, hollows) plus simple round stand-ins used for shadows."""
import numpy as np, math, json
from numba import njit
from rock import *
from shape import lk,Z0,Z1
import plan
from plan import *
g=np.random.default_rng(11);R=None;K=None;nt=nz=0
cen=lambda z:float(lk(z,K,1))
def use(b):
    global R,K,nt,nz,BALLS,FLAMES,BAY
    s=np.load(f'room{b}.npz');R=s['R'];K=s['K'];nt,nz=R.shape;BALLS=[];FLAMES=[];BAY=dict(P=[],N=[],C=[],A=[],F=[],n=0)
def col(z):return min(nz-1,max(0,int((z-Z0)/(Z1-Z0)*nz)))
def floor_y(x,z):
    b=col(z);cx=cen(z);a=np.arange(int(nt*.5),nt);t=(a+.5)/nt*2*np.pi;X=cx+np.cos(t)*R[a,b];Yy=np.sin(t)*R[a,b];o=np.argsort(X);return float(np.interp(x,X[o],Yy[o]))
def wall_x(z,y,side):
    b=col(z);cx=cen(z);a=np.arange(nt);t=(a+.5)/nt*2*np.pi;c=np.cos(t);k=(c*side>.15);X=cx+c[k]*R[a[k],b];Yy=np.sin(t[k])*R[a[k],b];o=np.argsort(Yy);return float(np.interp(y,Yy[o],X[o]))
def ico(n):
    p=(1+5**.5)/2;V=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]
    F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[np.array(v)/np.linalg.norm(v) for v in V]
    for _ in range(n):
        M={};f=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in M:m=V[a]+V[b];V.append(m/np.linalg.norm(m));M[k]=len(V)-1
            return M[k]
        for a,b,c in F:x,y,z=mid(a,b),mid(b,c),mid(c,a);f+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        F=f
    return np.array(V),np.array(F)
ICO={n:ico(n) for n in(1,2,3,4)}
@njit(cache=True)
def stone_r(V,sd,rough):
    o=np.zeros(len(V));q=np.zeros(len(V))
    for i in range(len(V)):
        x,y,z=V[i]*1.0;b=(fb(x*.9+sd,y*.9,z*.9,501,3)-.5)*.62
        # a few flat sides, softened, so it reads as broken rock and not a potato
        m=9.
        for k in range(13):
            a=h3(k,int(sd*10),1,502)*6.283;u=h3(k,int(sd*10),2,502)*2-1;s=math.sqrt(1-u*u);d=x*s*math.cos(a)+y*u+z*s*math.sin(a);h=.62+.34*h3(k,int(sd*10),3,502)
            if d>.05:
                v=h/d
                m=m if m<v else v
        r=1+b;r=-math.log(math.exp(-16*r)+math.exp(-16*min(m,3.)))/16
        f=(fb(x*4+sd,y*4,z*4,503,4)-.5)*.16*rough;o[i]=r+f+.06;q[i]=fb(x*2.2+sd,y*2.2,z*2.2,504,4)
    return o,q
def normals(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o=np.zeros_like(P)
    for k in range(3):np.add.at(o,F[:,k],n)
    return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9)
def put(P,F,C,A,z=None):
    b=BAY;N=normals(P,F);b['P'].append(P);b['N'].append(N);b['C'].append(np.clip(C,0,1));b['A'].append(np.clip(A,0,1));b['F'].append(F+b['n']);b['n']+=len(P)
GREY,TAN,RED,DARK=np.array((.23,.215,.20)),np.array((.33,.265,.19)),np.array((.28,.17,.12)),np.array((.12,.115,.115))
def stone(x,y,z,rx,ry,rz,n=3,tint=None,sink=.25,shadow=True,rough=1.,rest=None):
    V,F=ICO[n];sd=g.uniform(0,90);r,q=stone_r(V,sd,rough);a=g.uniform(0,6.28);P=V*r[:,None]*np.array((rx,ry,rz));c,s_=math.cos(a),math.sin(a)
    P=np.stack([P[:,0]*c+P[:,2]*s_,P[:,1],-P[:,0]*s_+P[:,2]*c],1);y0=P[:,1].min();P+=np.array((x,y-y0-ry*2*sink if rest is None else rest-y0,z))
    t=tint if tint is not None else GREY*(1-(k:=g.random()*.8))+TAN*k;C=t[None]*(.62+.8*q)[:,None]*g.uniform(.8,1.12)
    A=np.clip((P[:,1]-y)/(ry*.9)+.35,.25,1) if rest is None else np.clip((P[:,1]-P[:,1].min())/(ry*.7)+.35,.4,1)
    put(P,F,C,A,z)
    if shadow:BALLS.append((x,float(P[:,1].mean()),z,rx*.92,ry*.92,rz*.92))
    return float(P[:,1].max())
def lathe(x,y,z,prof,n=30,tint=RED,band=None,tilt=0,seed=0):
    m=len(prof);th=np.arange(n)/n*2*np.pi;P=[];C=[];A=[]
    for i,(r,h) in enumerate(prof):
        w=1+.025*np.sin(th*2+seed)+.012*np.sin(th*5+h*9);P.append(np.stack([np.cos(th)*r*w,np.full(n,h),np.sin(th)*r*w],1));q=np.array([fb(math.cos(t)*2+seed,h*6,math.sin(t)*2,505,3) for t in th]);c=tint[None]*(.55+.9*q)[:,None]
        if band and band[0]<h<band[1]:c=np.where((np.sin(th*9+(h-band[0])/(band[1]-band[0])*3.1)>0)[:,None],c*.35,c*1.5)
        C.append(c);A.append(np.full(n,min(1,.3+h*4) if i<m-4 else .3 if i>=m-2 else .9))
    P=np.concatenate(P);F=[]
    for i in range(m-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[(a,a+n,b),(b,a+n,b+n)]
    c,s_=math.cos(tilt),math.sin(tilt);P=np.stack([P[:,0]*c-P[:,1]*s_,P[:,0]*s_+P[:,1]*c,P[:,2]],1);P[:,1]-=min(0,P[:,1].min());P+=np.array((x,y,z));put(P,np.array(F),np.concatenate(C),np.concatenate(A),z)
    r=max(p[0] for p in prof);h=max(p[1] for p in prof);BALLS.append((x-math.sin(tilt)*h/2,y+h/2,z,r*.9,h*.5,r*.9))
def pot(x,z,k,tilt=0,band=True):
    p=[(.05,0),(.11,.01),(.16,.05),(.205,.12),(.215,.19),(.19,.265),(.135,.32),(.105,.345),(.105,.37),(.135,.395),(.13,.40),(.09,.36),(.08,.30)];lathe(x,floor_y(x,z)-.02,z,[(a*k,b*k) for a,b in p],tint=RED*g.uniform(.8,1.25)+TAN*g.uniform(0,.3),band=(.17*k,.27*k) if band else None,tilt=tilt,seed=g.uniform(0,9))
def tube(pts,rad,tint,n=9,z=None,rough=.25):
    pts=np.array(pts,float);m=len(pts);P=[];C=[];th=np.arange(n)/n*2*np.pi;sd=g.uniform(0,50)
    for i,p in enumerate(pts):
        d=pts[min(m-1,i+1)]-pts[max(0,i-1)];d/=np.linalg.norm(d);u=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0));u/=np.linalg.norm(u);v=np.cross(d,u);r=rad[i] if hasattr(rad,'__len__') else rad
        q=np.array([fb(math.cos(t)*1.5+sd,i*.5,math.sin(t)*1.5,506,3) for t in th]);P.append(p+(np.cos(th)[:,None]*u+np.sin(th)[:,None]*v)*(r*(1+rough*(q-.5)))[:,None]);C.append(np.array(tint)[None]*(.4+1.2*q)[:,None])
    P=np.concatenate(P+[pts[:1],pts[-1:]]);C=np.concatenate(C+[C[0][:1],C[-1][:1]]);F=[]
    for i in range(m-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[(a,b,a+n),(b,b+n,a+n)]
    e=m*n
    for j in range(n):F+=[(e,(j+1)%n,j),(e+1,(m-1)*n+j,(m-1)*n+(j+1)%n)]
    put(P,np.array(F),C,np.ones(len(P)),z)
def torch(z,side,y):
    x=min((wall_x(z+d,y+e,side) for d in(-.1,0,.1) for e in(-.3,-.1,.2)),key=lambda v:v*side);w=np.array((x,y,z));o=np.array((-side,0.,0.))
    a=w+o*.02+np.array((0,-.42,0));b=w+o*.34+np.array((0,.30,0));L=[a+(b-a)*t+np.array((0,0,.012*math.sin(t*7))) for t in np.linspace(0,1,12)]
    tube(L,[.030-.004*t+.004*math.sin(t*23) for t in np.linspace(0,1,12)],(.17,.10,.055),10,z)             # the handle
    h=b-a;h/=np.linalg.norm(h)
    for i in range(5):                                                                                           # rag wound round the head
        c=b-h*(.16-.045*i);u=np.cross(h,(0,0,1.));v=np.array((0,0,1.));r=.052+.014*math.sin(i*1.1+.5);tube([c+(math.cos(t)*u+math.sin(t)*v)*r+h*.022*math.sin(t+i) for t in np.linspace(0,6.6,16)],.024,(.085,.06,.045) if i>2 else (.20,.15,.10),7,z,.6)
    tube([b-h*.17,b-h*.05,b+h*.02],[.05,.07,.045],(.05,.035,.03),10,z,.5)
    c=a+(b-a)*.42;u=np.cross(h,(0,0,1.));v=np.array((0,0,1.))                                                    # iron ring, and the spike that holds it
    tube([c+(math.cos(t)*u+math.sin(t)*v)*.046 for t in np.linspace(0,6.283,16)],.010,(.055,.05,.05),6,z,.2);tube([c+u*.046*np.sign(np.dot(u,-o)),c-o*.10+np.array((0,-.01,0)),np.array((x+side*.10,c[1]-.02,z))],.014,(.055,.05,.05),7,z,.2)
    tube([a-o*.03,a+o*.0+np.array((0,0,0)),np.array((x+side*.1,a[1]-.01,z))],.012,(.055,.05,.05),6,z,.2)
    f=b+h*.05;FLAMES.append(dict(p=[float(v) for v in f],s=.46,k=1.))
def embers(x,z):
    y=floor_y(x,z)
    for i in range(13):
        a=i/13*6.28;q=g.uniform(.08,.13);stone(x+.42*math.cos(a),floor_y(x+.42*math.cos(a),z+.42*math.sin(a)),z+.42*math.sin(a),q*1.15,q*.8,q,2,DARK*g.uniform(.8,1.7),.2,False)
    for i in range(6):
        a=i/6*6.28+.3;tube([np.array((x+.30*math.cos(a),y+.05,z+.30*math.sin(a))),np.array((x+.05*math.cos(a+.6),y+.17+.02*i,z+.05*math.sin(a+.6)))],[.040,.030],(.07,.05,.04),8,z,.7)
    FLAMES.append(dict(p=[x,y+.09,z],s=.62,k=1.25))
def cairn(x,z,k=1.,n=5):
    y=floor_y(x,z)-.03;r=.21*k
    for i in range(n):y=stone(x+g.normal()*.012,0,z+g.normal()*.012,r*g.uniform(.95,1.15),r*g.uniform(.34,.48),r*g.uniform(.9,1.1),3,None,0,i<3,.5,rest=y-.018);r*=g.uniform(.62,.80)
def bench(x,z,a):
    c,s_=math.cos(a),math.sin(a);y=max(floor_y(x+c*t,z+s_*t) for t in(-.5,0,.5))
    for t in(-.48,.48):stone(x+c*t,floor_y(x+c*t,z+s_*t),z+s_*t,.20,.20,.22,3,None,.12)
    V,F=ICO[4];r,q=stone_r(V,33.,1.);P=np.sign(V)*np.abs(V)**.62*r[:,None]*np.array((.86,.075,.27));P=np.stack([P[:,0]*c-P[:,2]*s_,P[:,1],P[:,0]*s_+P[:,2]*c],1)+np.array((x,y+.37,z));put(P,F,(GREY*1.15)[None]*(.6+.8*q)[:,None],np.clip((P[:,1]-y-.28)/.1,.35,1),z)
    for t in(-.55,-.2,.2,.55):BALLS.append((x+c*t,y+.37,z+s_*t,.28,.08,.26))
PATHX=lambda z:cen(z)*.72
def clear(x,z,r,p):
    if math.hypot(x-p['pos'][0],z-p['pos'][2])<1.35+r:return False
    n=(math.sin(p['yaw']),-math.cos(p['yaw']));dx,dz=x-p['pos'][0],z-p['pos'][2];d=dx*n[0]+dz*n[1];u=abs(dx*n[1]-dz*n[0]) # keep the view of the painting open
    if 0<d<5.4 and u<1.5+r:return False
    return not any(math.hypot(x-b[0],z-b[2])<b[3]+r*.8 for b in BALLS)
def pillar(x,z,r):
    """a column where roof and floor have grown together; the way out goes round it on both sides"""
    n,m=40,46;th=np.arange(n)/n*TAU;P=[];C=[];A=[]
    for i in range(m):
        t=i/(m-1);y=-2.1+t*5.6;f=1+1.15*max(0,(.24-t)/.24)**1.7+1.5*max(0,(t-.60)/.40)**1.7
        q=np.array([fb(math.cos(a)*1.5+9,y*.7,math.sin(a)*1.5,511,4) for a in th]);fl=np.array([fb(math.cos(a)*5+3,y*.35,math.sin(a)*5,512,3) for a in th]);rr=r*f*(.72+.55*q+.16*(fl-.5))+.02*np.sin(y*9+q*6);P.append(np.stack([x+np.cos(th)*rr,np.full(n,y)+.05*(q-.5),z+np.sin(th)*rr],1));C.append((GREY*1.05*(1-q[:,None])+TAN*q[:,None])*(.5+.9*fl)[:,None]);A.append(np.full(n,min(1,.35+max(0,y+1.5)*.8)))
    P,C,A=map(np.concatenate,(P,C,A));F=[]
    for i in range(m-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[(a,a+n,b),(b,a+n,b+n)]
    put(P,np.array(F),C,A,z)
    for y in(-1.4,-.9,-.4,.1,.6,1.1,1.6,2.1,2.6):BALLS.append((x,y,z,r*(1.35 if y<-1 or y>2 else 1.0),.42,r*(1.35 if y<-1 or y>2 else 1.0)))
TAU=2*math.pi
def main():
    global g
    out={}
    for b in range(NB):
        use(b);g=np.random.default_rng(11+b*7);p=PAINT[b];s=SIDE[b];torch(TORCH['z'],TORCH['side'],TORCH['y']);pool=POOL if POOL['bay']==b else None;SPOT={}
        if b==NB-1:pillar(PILLAR['x'],PILLAR['z'],PILLAR['r'])
        w=lambda z,sd,o:wall_x(z,-1.2,sd)-sd*o
        if b==0:cairn(w(4.6,1,.8),4.6,1.05);embers(w(8.0,1,1.25),7.9)
        if b==1:cairn(w(8.3,-1,.75),8.3,.9,4)
        if b==2:x=w(7.0,1,.62);pot(x,7.0,1.15);pot(x-.52,7.35,.8);pot(x-.35,6.55,.62,1.25);SPOT['pots']=[x-.1,-1.1,7.0]
        if b==3:cairn(w(3.7,1,.7),3.7,.8,4);bench(w(6.6,-1,1.1),6.6,1.35)
        if b==5:x=w(8.4,-1,.6);cairn(x,8.4,1.15,6);cairn(x+.7,8.9,.6,4)
        if b==6:x=w(4.0,1,.62);pot(x,4.0,1.0);pot(x-.48,4.35,.7,0,False);SPOT['pots']=[x-.1,-1.1,4.0]
        if b==7:x=w(7.6,-1,.62);pot(x,7.6,1.1);pot(x+.5,7.95,.75);pot(x+.33,7.15,.6,1.2);SPOT['pots']=[x+.1,-1.1,7.6]
        if b==8:bench(w(5.4,1,1.0),5.2,1.5);cairn(w(8.2,1,.7),8.2,1.0,5)
        if b==9:cairn(w(4.0,-1,.7),4.0,.9,5)
        n=0;want=17 if b not in(4,9) else 13                           # boulders at the foot of the walls, then smaller stones, then pebbles
        for i in range(700):
            z=g.uniform(1.0,L-1.);sd=g.choice((-1,1));r=g.uniform(.24,.78) if n<6 else g.uniform(.12,.26);xw=wall_x(z,-1.1,sd);x=xw-sd*r*g.uniform(.3,1.05)
            if min(z,L-z)<2 and r>.3 or abs(x-PATHX(z))<.95+r or not clear(x,z,r,p) or floor_y(x,z)>-1.08 or z-r<.05 or z+r>L-.05:continue
            if b==NB-1 and z>6.4 and r>.2:continue
            if pool and ((x-pool['x'])/(pool['rx']+.2))**2+((z-pool['z'])/(pool['rz']+.2))**2<1:continue
            stone(x,floor_y(x,z),z,r*g.uniform(.9,1.2),r*g.uniform(.6,.95),r*g.uniform(.85,1.1),4 if r>.62 else 3 if r>.17 else 2);n+=1
            if n>=want:break
        if pool:
            for i in range(7):a=g.uniform(0,6.28);q=g.uniform(.55,.95);x,z=pool['x']+math.cos(a)*pool['rx']*q,pool['z']+math.sin(a)*pool['rz']*q;r=g.uniform(.16,.34);stone(x,floor_y(x,z),z,r*1.1,r*.9,r,3,DARK*1.6)
        m=0
        for i in range(1200):
            z=g.uniform(.2,L-.2);x=PATHX(z)+g.normal()*1.9
            if abs(x-PATHX(z))<.35:continue
            try:y=floor_y(x,z)
            except Exception:continue
            if y>-1.0:continue
            r=.018+.055*g.random()**2.2;stone(x,y,z,r*g.uniform(.9,1.4),r*.7,r,1,None,.3,False);m+=1
            if m>=74:break
        P,Nn,C,A,F=[np.concatenate(BAY[q]) for q in('P','N','C','A','F')];print(b,'stones',n,'points',len(P),'triangles',len(F),'flames',len(FLAMES),flush=True);assert len(P)<65536
        for q,v in zip('PNCAF',(P,Nn,C,A,F)):out[f'{q}{b}']=v
        out[f'balls{b}']=np.array(BALLS);json.dump(dict(flames=FLAMES,spot=SPOT),open(f'flames{b}.json','w'))
    np.savez('props.npz',**out)
if __name__=='__main__':main()
