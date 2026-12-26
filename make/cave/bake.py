"""Bakes one room at a time: the mesh, small shapes and hollows, colours, and which stone each light can reach.
Across the wall the pictures follow the length of the stone itself, not the length of the cave, so steep faces keep their detail."""
import numpy as np, math, json, time, os, zlib, sys, struct
from numba import njit, prange
from scipy.ndimage import gaussian_filter as G, uniform_filter as U, map_coordinates as mc
from PIL import Image
from rock import *
from shape import lk,own,Z0,Z1
import plan, motifs
from plan import *
OUT='../../room/';os.makedirs(OUT,exist_ok=True);T0=time.time();log=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
@njit(parallel=True,cache=True)
def rest(px,py,Z,ao,B):
    nt,nz=px.shape;dz=Z[1]-Z[0]
    for n in range(B.shape[0]):
        x,y,z,a,b,c=B[n];r=max(a,c);i0=max(0,int((z-r*2.4-Z[0])/dz));i1=min(nz,int((z+r*2.4-Z[0])/dz))
        for t in prange(nt):
            for i in range(i0,i1):
                X=(px[t,i]-x)/(a*1.05);Y=(py[t,i]-y)/(b*1.5);W=(Z[i]-z)/(c*1.05);d=math.sqrt(X*X+Y*Y+W*W)
                if d<2.2:ao[t,i]*=1-.72*(1-sst(d,.75,2.1))
@njit(inline="always",cache=True)
def open_(R,B,cxs,x0,y0,z0,px_,py_,pz_,j):
    vx,vy,vz=px_-x0,py_-y0,pz_-z0;l=math.sqrt(vx*vx+vy*vy+vz*vz);n=int(l/.075)+2;nt,nz=R.shape;dz=(Z1-Z0)/nz
    for m in range(B.shape[0]):
        bx,by,bz,a,b,c=B[m]
        if (bz-c>max(z0,pz_)) or (bz+c<min(z0,pz_)):continue
        ox,oy,oz=(x0-bx)/a,(y0-by)/b,(z0-bz)/c;dx,dy,dz_=vx/a,vy/b,vz/c;A=dx*dx+dy*dy+dz_*dz_;Bq=ox*dx+oy*dy+oz*dz_;C=ox*ox+oy*oy+oz*oz-.93
        if C<0:continue
        q=Bq*Bq-A*C
        if q>0:
            t=(-Bq-math.sqrt(q))/A
            if .01<t<1:return 0.
    for i in range(n):
        t=(i+j)/n
        if t*l<.06:continue
        X,Yy,Zz=x0+vx*t,y0+vy*t,z0+vz*t;ib=int((Zz-Z0)/dz);ib=0 if ib<0 else nz-1 if ib>=nz else ib;xx=X-cxs[ib];rr=xx*xx+Yy*Yy
        tt=math.atan2(Yy,xx)
        if tt<0:tt+=2*math.pi
        ia=int(tt/(2*math.pi)*nt)%nt;rw=R[ia,ib]+.02
        if rr>rw*rw:return 0.
    return 1.
@njit(parallel=True,cache=True)
def reach(R,B,cxs,PX,PY,PZ,pts):
    n=len(PX);o=np.zeros(n,np.float32)
    for i in prange(n):
        h=0.
        for k in range(pts.shape[0]):h+=open_(R,B,cxs,PX[i],PY[i],PZ[i],pts[k,0],pts[k,1],pts[k,2],h3(i,k,3,7))
        o[i]=h/pts.shape[0]
    return o

@njit(parallel=True,cache=True)
def tints(px,py,Z,off):
    nt,nz=px.shape;o=np.zeros((nt,nz,7),np.float32)
    for a in prange(nt):
        for b in range(nz):
            x,y=px[a,b],py[a,b];m=own(Z[b]);zc=Z[b] if Z[b]<L/2 else Z[b]-L
            for k in range(2):
                f=m if k else 1-m
                if f<=0:continue
                z=Z[b]+off if k else zc
                w=(fb(x*.8,y*.8,z*.8,111,4)-.5);t=(y+x*.12+z*.08+w*1.1)*1.9;q=math.floor(t)
                o[a,b,0]+=f*(vn(q*5.3,1.,1.,112)*(1-sst(t-q,.35,1.))+vn(q*5.3+5.3,1.,1.,112)*sst(t-q,.35,1.))
                o[a,b,1]+=f*fb(x*.45,y*.45,z*.45,113,4);o[a,b,2]+=f*fb(x*2.6+w*3,y*.24,z*2.6+w*3,114,4);o[a,b,3]+=f*fb(x*2.1,y*2.1,z*2.1,115,5)
                o[a,b,4]+=f*fb(x*13.,y*13.,z*13.,116,3);o[a,b,5]+=f*fb(x*1.0+4,y*.5,z*1.0,117,3);o[a,b,6]+=f*(fb(x*5.,y*5.,z*5.,118,4)*.6+.4*fb(x*.7,y*.7,z*.7,119,2))
    return o
def kuw(A,r):
    L_=np.log(A.mean(-1)+.02);k=r+1;o=r//2+1;mv=np.stack([U(A[...,i],k,mode='nearest') for i in range(3)],-1);m1=U(L_,k);va=np.maximum(U(L_*L_,k)-m1*m1,0);n=0;dn=0
    for dy,dx in((-o,-o),(-o,o),(o,-o),(o,o)):w=1/(np.roll(va,(dy,dx),(0,1))+1e-3)**4;n=n+np.roll(mv,(dy,dx),(0,1))*w[...,None];dn=dn+w[...,None]
    return n/dn

c=lambda *v:np.array(v,np.float32);slate,umber,ochre,iron,pale,ink=c(.170,.180,.195),c(.225,.195,.170),c(.40,.295,.180),c(.31,.180,.125),c(.47,.425,.355),c(.070,.066,.068)
mix=lambda a,b,t:a+(b-a)*t[...,None]
pr=np.load('props.npz');nt,nz=2048,1660;ds=L/1128;TH=(np.arange(nt)+.5)/nt*TAU if (TAU:=2*np.pi) else 0;Z=Z0+(np.arange(nz)+.5)*ds
C_,S_=np.cos(TH).astype(np.float32)[:,None],np.sin(TH).astype(np.float32)[:,None]
MU,MT,TU,TV,MG=160,320,1024,2048,8
def GG(a,m):return G(a,(m/.0095,m/ds),mode=('wrap','nearest'),truncate=3)
def ppts(p):
    n=np.array([math.sin(p['yaw']),0,-math.cos(p['yaw'])]);u=np.array([-n[2],0,n[0]])
    return np.array([np.array(p['pos'])+u*i*.38*p['w']+np.array([0,1,0])*j*.38*p['h']+n*.06 for i in(-1,0,1) for j in(-1,0,1)])
def tpts(f):return np.array([np.array(f)+np.array(o) for o in((0,.06,0),(.05,.16,.05),(-.05,.16,-.05),(0,.26,0))])
def nrm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def room(b):
    s=np.load(f'room{b}.npz');R,D,F,PT,K=[s[k] for k in('R','D','F','P','K')];CX=np.array([lk(z,K,1) for z in Z]).astype(np.float32);p=MOUTH if b==10 else PAINT[b];pool=POOL if POOL['bay']==b else None;balls=np.zeros((1,6))+[0,-90,0,.1,.1,.1] if b==10 else pr[f'balls{b}'];fl=json.load(open(f'flames{1 if b==10 else b}.json'))
    cutm=np.zeros_like(R);red=np.zeros_like(R)
    for i,(name,rb,z,side,y,size,kind) in enumerate(CARVE):
        if rb!=b:continue
        m=motifs.get(name,i+2);b0,b1=[int((z+q*size/2-Z0)/ds) for q in(-1,1)];yy=S_*R[:,b0:b1];k=(C_*side>.12);u=(Z[b0:b1][None]-z)/size*side+.5;v=.5-(yy-y)/size
        q=mc(m,[np.clip(v,0,1)*511,np.broadcast_to(np.clip(u,0,1),v.shape)*511],order=1)*((v>0)&(v<1)&k);t=cutm if kind else red;t[:,b0:b1]=np.maximum(t[:,b0:b1],q)
    cutm=G(cutm,(1.1,1.1));dep=.026*cutm*(1-F);R=R+dep;D=D-dep;px=CX[None]+C_*R;py=S_*R
    # hollows
    ao=np.ones_like(R)
    for m,k in((.03,1.0),(.10,1.0),(.32,.8),(.9,.5)):ao*=np.clip(1-k*np.maximum(GG(D,m)-D,0)/m*1.05,.14,1)
    rest(px,py,Z.astype(np.float32),ao,balls)
    # colour
    T=tints(px,py,Z.astype(np.float32),b*31.+17.);A=mix(umber,slate,sm(T[...,1],.42,.62)*.85);A=mix(A,ochre,.55*sm(T[...,0],.52,.80)*(1-.5*sm(T[...,1],.45,.7)));A=mix(A,iron,.45*sm(T[...,0],.16,.32)*(1-sm(T[...,0],.36,.5)))
    A=mix(A,pale,.50*sm(T[...,2],.56,.74)*sm(T[...,5],.45,.64)*(1-F));A=mix(A,ink,.42*sm(T[...,2],.42,.26)*sm(T[...,5],.60,.40)*(1-F));A=mix(A,A*c(1.20,1.12,1.0)+.02,PT[...,0]);A=mix(A,A*.80,PT[...,2]*.8);A=mix(A,c(.36,.31,.25)*(.75+.5*T[...,3])[...,None],PT[...,3]*.72)
    near=(np.exp(-((Z-pool['z'])/3.6)**2)*sm(np.minimum(Z,L-Z),1.2,3.2))[None]*(1-sm(py,.2,2.4)) if pool else np.zeros_like(R);A=mix(A,c(.115,.150,.080),.65*sm(T[...,6],.52,.66)*near*(1-F*.6))
    A*=(.74+.52*T[...,3])[...,None]*(.86+.28*T[...,4])[...,None];A=mix(A,c(.235,.200,.165)*(.7+.6*T[...,3])[...,None],.78*F)
    curv=np.clip((D-GG(D,.035))/.022,-1,1);cur2=np.clip((D-GG(D,.14))/.09,-1,1);A*=(1+.26*np.maximum(curv,0)+.18*np.maximum(cur2,0)-.32*np.maximum(-curv,0)-.22*np.maximum(-cur2,0))[...,None]
    for tz in(TORCH['z'],TORCH['z']+L):
        u=(Z[None]-tz)/(.34+.30*np.maximum(py-TORCH['y']-.4,0));A=mix(A,c(.030,.027,.026),.80*np.exp(-u*u)*sm(py,TORCH['y']+.25,TORCH['y']+.9)*(1-.55*sm(py,1.6,3.4))*(C_*TORCH['side']>-.25)*(.6+.6*T[...,3]).clip(0,1))
    A=.35*A+.65*kuw(kuw(A,5),7);A=mix(A,np.clip(A*1.9+.05,0,.66),cutm*.62*(.55+.6*T[...,3]).clip(0,1));A=mix(A,c(.30,.072,.036)*(.8+.5*T[...,4])[...,None],red*.86*sm(T[...,3]*.6+T[...,4]*.4,.26,.50));A=np.clip(A,.012,.75)
    wet=np.clip(.20*F+.75*sm(T[...,5],.52,.70)*(1-F)*(1-PT[...,3])+.9*near*sm(-py,.9,1.5),0,1)
    # how the pictures run along the stone: by its own length
    gz=np.gradient(G(R,(6,6),mode=('wrap','nearest')),axis=1)/ds;gc=np.gradient(CX)[None]/ds;w=np.sqrt(1+(gc+C_*gz)**2+(S_*gz)**2);w=G(np.minimum(w,5),(34,14),mode=('wrap','nearest'));w=w*np.interp(Z,[4.9,5.3],[.03,1.])[None] if b==10 else w;i0=266;cu=np.zeros((nt,nz+1));cu[:,1:]=np.cumsum(w,1);a0,a1=cu[:,i0],cu[:,i0+1128];ue=(cu-a0[:,None])/(a1-a0)[:,None];ze=Z0+np.arange(nz+1)*ds
    def at(us):return np.stack([np.interp(us,ue[t],ze) for t in range(nt)]).astype(np.float32)
    zm=at(np.linspace(0,1,MU+1));zm[:,0]=0;zm[:,-1]=L;zt=at((np.arange(TU)+.5-MG)/(TU-2*MG))
    pick=lambda a,z,o=1:mc(a,[np.broadcast_to(np.arange(nt)[:,None],z.shape),(z-Z0)/ds-.5],order=o,mode='grid-wrap')
    Rs=G(R,(2.2,2.2),mode=('wrap','nearest'));it=(np.arange(MT)*nt//MT) if nt%MT==0 else None
    ti=np.arange(MT)/MT*nt;row=lambda a:mc(a,[np.broadcast_to(ti[:,None],(MT,a.shape[1])),np.broadcast_to(np.arange(a.shape[1])[None],(MT,a.shape[1]))],order=1,mode='grid-wrap')
    zv=row(zm);zv[:,0]=0;zv[:,-1]=L;rv=mc(Rs,[np.broadcast_to(ti[:,None],zv.shape),(zv-Z0)/ds-.5],order=1,mode='grid-wrap')
    global RING
    if b==0:RING=(rv[:,0]+rv[:,-1])/2;np.save('ring.npy',RING)
    else:RING=np.load('ring.npy')
    print('ends differ by',float(np.abs(rv[:,0]-RING).max()),float(np.abs(rv[:,-1]-RING).max()));rv[:,0]=RING;rv[:,-1]=RING
    qr=np.round(np.clip(rv/7,0,1)*65535).astype(np.int64);uz=np.linspace(0,L,MU+1)[None];qz=np.round(np.clip((zv-uz)/6+.5,0,1)*65535).astype(np.int64)
    # the same mesh the page builds, with its normals
    tv=ti/nt*TAU+np.pi/nt;cxv=np.interp(zv,Z,CX);V=np.stack([cxv+np.cos(tv)[:,None]*rv,np.sin(tv)[:,None]*rv,zv],-1);V2=np.concatenate([V[-1:],V,V[:1]],0)
    dt=V2[2:]-V2[:-2];dz_=np.gradient(V,axis=1);N=nrm(np.cross(dt,dz_));ctr=np.stack([cxv-V[...,0],-V[...,1],0*zv],-1);N*=np.sign((N*ctr).sum(-1,keepdims=True)+1e-9);
    if b==0:
        d_=V[:,1]-(V[:,MU-1]-np.array((0,0,L)));n_=nrm(np.cross(dt[:,0],d_));np.save('ringn.npy',n_*np.sign((n_*ctr[:,0]).sum(-1,keepdims=True)+1e-9))
    rn=np.load('ringn.npy');N[:,0]=rn;N[:,-1]=rn
    # fine relief: what is left after the mesh
    Rf=R*(1-F)+G(R,(4,4),mode=('wrap','nearest'))*F;rt=pick(Rf,zt);cxt=np.interp(zt,Z,CX);H=np.stack([cxt+C_*rt,S_*rt,zt],-1);H2=np.concatenate([H[-1:],H,H[:1]],0);nh=nrm(np.cross(H2[2:]-H2[:-2],np.gradient(H,axis=1)));ct=np.stack([cxt-H[...,0],-H[...,1],0*zt],-1);nh*=np.sign((nh*ct).sum(-1,keepdims=True)+1e-9)
    ga=np.broadcast_to((np.arange(nt)/nt*MT)[:,None],zt.shape);gb=np.broadcast_to(np.clip((np.arange(TU)+.5-MG)/(TU-2*MG),0,1)[None]*MU,zt.shape);Nl=np.concatenate([N,N[:1]],0);Nt=nrm(np.stack([mc(Nl[...,i],[ga,gb],order=1) for i in range(3)],-1))
    B=np.stack([-np.broadcast_to(S_,zt.shape),np.broadcast_to(C_,zt.shape),0*zt],-1);B=nrm(B-Nt*(B*Nt).sum(-1,keepdims=True));Ta=np.cross(B,Nt);dn=np.maximum((nh*Nt).sum(-1),.12);sa=-(nh*Ta).sum(-1)/dn;sb=-(nh*B).sum(-1)/dn
    enc8=lambda v:np.clip(np.round((np.clip(v/1.6,-1,1)*.5+.5)*255),0,255).astype(np.uint8)
    Image.fromarray(np.stack([enc8(sa),enc8(sb),(np.clip(pick(ao,zt),0,1)*255).astype(np.uint8)],-1)).save(OUT+f'relief{b}.jpg',quality=72,subsampling=0,optimize=True,progressive=True)
    At=np.stack([pick(A[...,i],zt) for i in range(3)],-1);Image.fromarray((np.clip(At,0,1)**(1/2.2)*255).astype(np.uint8)).resize((512,1024),Image.LANCZOS).save(OUT+f'stone{b}.jpg',quality=84,optimize=True,progressive=True)
    # what each light can reach
    MS=512;us=(np.arange(MS)+.5)/MS;ia=((np.arange(MS)+.5)/MS*nt).astype(int);zq=at(us)[ia];rq=pick(R,at(us))[ia]-.06;cq=np.interp(zq,Z,CX);gx=(cq+C_[ia]*rq).ravel().astype(float);gy=(S_[ia]*rq).ravel().astype(float);gz_=zq.ravel().astype(float)
    P,Nn,Cc,A_,Fc=[np.float32([[0,-80,0],[.01,-80,0],[0,-80,.01]]),np.float32([[0,1,0]]*3),np.zeros((3,3),np.float32)+.1,np.ones(3,np.float32),np.array([[0,1,2]])] if b==10 else [pr[f'{q}{b}'] for q in 'PNCAF'];q=(P+Nn*.05).astype(float);X,Y_,Zq=[np.concatenate([a,q[:,i]]) for i,a in enumerate((gx,gy,gz_))];Rr=R.astype(float)[::2,::2];cxs=CX.astype(float)[::2];f0=fl['flames'][0]['p'];f1=[f0[0],f0[1],f0[2]+L]
    vis=[reach(Rr,balls,cxs,X,Y_,Zq,k) for k in(ppts(p),tpts(f0),tpts(f1))];t=sm(Zq,4.2,6.8);vp=vis[0]*sm(np.minimum(Zq,L-Zq),.0,2.4);vt=vis[1]*(1-t)+vis[2]*t;M=MS*MS
    if b==10:import mouth;vp,day=mouth.light(Rr,balls,cxs,X,Y_,Zq,M,MS,f1)
    sh=lambda v:np.round(G(v[:M].reshape(MS,MS),.8,mode=('wrap','nearest'))*255).astype(np.uint8);Image.fromarray(np.stack([sh(vp),sh(vt),sh(day) if b==10 else (pick(wet,at(us))[ia]*255).astype(np.uint8)],-1)).save(OUT+f'reach{b}.jpg',quality=80,subsampling=0,optimize=True)
    # floor heights for feet: every 10 cm
    gxs=np.arange(-6.4,6.41,.1);gzs=np.arange(0,L+.01,.1);fg=np.full((len(gzs),len(gxs)),9.);a=np.arange(nt//2,nt)
    for i,z in enumerate(gzs):
        k=int(np.clip((z-Z0)/ds,0,nz-1));xx=CX[k]+C_[a,0]*Rs[a,k];yy=S_[a,0]*Rs[a,k];o=np.argsort(xx);v=np.interp(gxs,xx[o],yy[o],left=9,right=9);fg[i]=v
    if b==0:np.save('fl0.npy',(fg[0]+fg[-1])/2)
    fg[0]=fg[-1]=np.load('fl0.npy');qf=np.round(np.where(fg>5,65535,np.clip((fg+3)/5,0,.999)*65000)).astype(np.int64)
    def wall(z,y,side):
        k=int((z-Z0)/ds);cs=C_[:,0]*side>.15;yy=(S_[:,0]*R[:,k])[cs];xx=(CX[k]+C_[:,0]*R[:,k])[cs];o=np.argsort(yy);return float(np.interp(y,yy[o],xx[o]))
    eg=[dict(k=k,p=[round(wall(z,y,sd),3),y,z],side=sd,w=w) for k,rb,z,sd,y,w in EGGS if rb==b]
    ex={};
    for name in('hand','elephant'):
        q_=[(z,sd,y,sz) for n_,rb,z,sd,y,sz,_ in CARVE if n_==name and rb==b]
        if q_:ex[name+'s']=[[round(wall(z,y,sd),3),y,z,sz] for z,sd,y,sz in q_]
    lo=P.min(0);sc=(P.max(0)-lo)/65535;pp=np.round((P-lo)/sc).astype('<u2');nn=np.round(Nn*127).astype(np.int8);cc=np.round(np.clip(Cc,0,1)**.5*255).astype(np.uint8);vv=np.round(np.stack([vp[M:],vt[M:],A_],1).clip(0,1)*255).astype(np.uint8);f=Fc.astype(np.int64).ravel();fd=np.diff(np.r_[0,f])&65535
    two=lambda a:[(a&255).astype(np.uint8).tobytes(),((a>>8)&255).astype(np.uint8).tobytes()];d1=lambda a:np.diff(np.concatenate([np.zeros((a.shape[0],1),np.int64),a],1),axis=1)&65535
    body=b''.join(two(d1(qr))+two(d1(qz))+two(d1(qf))+two(pp.astype(np.int64).T)+[nn.T.tobytes(),cc.T.tobytes(),vv.T.tobytes()]+two(fd)+[np.round(rn*127).astype(np.int8).T.tobytes()])
    hd=dict(b=b,L=L,mu=MU,mt=MT,nt=nt,K=[[round(float(v),4) for v in r] for r in K],margin=MG/TU,floor=[len(gzs),len(gxs),-6.4,.1],prop=dict(n=len(P),f=len(f),lo=[round(float(v),4) for v in lo],sc=[float(v) for v in sc]),flames=fl['flames'],spot=fl['spot'],eggs=eg,extra=ex,pool=pool and {k:pool[k] for k in('x','z','rx','rz')},
      balls=[[round(float(v),2) for v in (q[0],q[2],max(q[3],q[5]))] for q in balls if q[3]>.2 and q[1]-q[4]<-.8])
    hb=json.dumps(hd,separators=(',',':')).encode();hb+=b' '*((-len(hb))%4);z=zlib.compress(body,9);open(OUT+f'room{b}.bin','wb').write(b'ROOM'+struct.pack('<I',len(hb))+hb+z)
    log('room',b,'reach',[round(float(v.mean()),2) for v in vis],{k:os.path.getsize(OUT+k+str(b)+e)//1000 for k,e in(('room','.bin'),('relief','.jpg'),('stone','.jpg'),('reach','.jpg'))},'longest stretch',round(float(w.max()),2))
MOUTH=dict(key='mouth',pos=[.2,.1,10.6],yaw=0.,w=1.,h=1.)
if __name__=='__main__':
    for b in ([int(a) for a in sys.argv[1:]] or range(NB)):room(b)
