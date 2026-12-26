"""Builds the mouth of the cave for one camera and paints it with traced light. python3 scene.py <name> <width> <height> <samples> <mood,...>"""
import sys,time,math,numpy as np,os,pickle
from field import *
from plants import *
import mitsuba as mi
mi.set_variant('llvm_ad_rgb')
from mitsuba import ScalarTransform4f as X4
from views import CAMS
srt=lambda a:np.asarray(a)
fbv=None
@njit(parallel=True,cache=True)
def paint(P,N,A):
    """colour of stone and earth at each point"""
    n=P.shape[0]
    for i in prange(n):
        x,y,z=P[i,0],P[i,1],P[i,2];ny=N[i,1]
        fl=1-sst(y-ground(x,z),.03,.30)
        a=fb(x*.5,y*.5,z*.5,401,4);b=fb(x*1.7,y*2.6,z*1.7,402,4);c=fb(x*7,y*7,z*7,403,3);w=fb(x*1.3,y*.22,z*1.3,404,4);t=(y+x*.16+z*.07+(fb(x*.7,y*.7,z*.7,325,3)-.5)*.9)*2.1;q=vn(math.floor(t)*7.7,9.1,2.2,405)
        R=.150+.06*(a-.5)+.05*(q-.5);G=.137+.055*(a-.5)+.036*(q-.5);B=.120+.045*(a-.5)+.012*(q-.5)
        o=sst(b,.55,.75)*.55;R+=(.20-R)*o;G+=(.135-G)*o;B+=(.082-B)*o
        d=sst(w,.52,.70)*(1-sst(ny,.3,.7))*.72;R*=1-d;G*=1-d;B*=1-d*.92
        l=sst(fb(x*3.1,y*3.1,z*3.1,406,4),.60,.70)*sst(fb(x*.6,y*.6,z*.6,407,2),.45,.6)*.7;R+=(.27-R)*l;G+=(.28-G)*l;B+=(.235-B)*l
        k=.70+.6*c;R*=k;G*=k;B*=k
        # moss where rain rests
        m=sst(ny+.55*(fb(x*2.1,y*2.1,z*2.1,408,4)-.5)+.5*(fb(x*.45,y*.45,z*.45,409,3)-.5),.42,.72)*(1-sst(z,-5.4,-4.3))
        e=fb(x*1.1,3.,z*1.1,410,4);cxp=lk(min(z,-5.),1)+.35*math.sin((z+6)*.32)*sst(-z,6.,12.);pa=1-sst(abs(x-cxp)+(e-.5)*1.3,.75,1.75)
        gr=(.085+.05*(e-.5),.066+.035*(e-.5),.047+.02*(e-.5));g_=.72+.55*c
        R+=(gr[0]*g_-R)*fl;G+=(gr[1]*g_-G)*fl;B+=(gr[2]*g_-B)*fl
        st=0.
        for s in range(len(ST)):
            dx=x-ST[s,0];dz=z-ST[s,1]
            if dx*dx+dz*dz<.30 and y>ground(ST[s,0],ST[s,1])+.045:st=1.
        if st>0:R=.125*k;G=.120*k;B=.112*k;m*=.25
        m*=(1-pa*fl);v=.65+.8*fb(x*13,y*13,z*13,411,2)
        R+=(.046*v-R)*m*.93;G+=(.060*v-G)*m*.93;B+=(.022*v-B)*m*.93
        A[i,0]=max(R,.006);A[i,1]=max(G,.006);A[i,2]=max(B,.006);A[i,3]=m
def ply(f,V,F,C):
    v=np.empty(len(V),dtype=[(a,'<f4') for a in('x','y','z','r','g','b')]);V=np.asarray(V,np.float32);C=np.asarray(C,np.float32)
    for k,a in enumerate('xyz'):v[a]=V[:,k]
    for k,a in enumerate('rgb'):v[a]=C[:,k]
    q=np.empty(len(F),dtype=[('n','u1'),('i','<i4',3)]);q['n']=3;q['i']=F
    with open(f,'wb') as o:o.write(('ply\nformat binary_little_endian 1.0\nelement vertex %d\n'%len(V)+''.join('property float %s\n'%a for a in('x','y','z','r','g','b'))+'element face %d\nproperty list uchar int vertex_indices\nend_header\n'%len(F)).encode());v.tofile(o);q.tofile(o)
ROCK=dict(type='principled',base_color=dict(type='mesh_attribute',name='vertex_color'),roughness=.72,specular=.42)
LEAF=dict(type='principledthin',base_color=dict(type='mesh_attribute',name='vertex_color'),roughness=.5,spec_trans=0.,diff_trans=.55,eta=1.4)
BARK=dict(type='twosided',b=dict(type='principled',base_color=dict(type='mesh_attribute',name='vertex_color'),roughness=.85,specular=.25))
def build(name,W,H):
    c=CAMS[name];t0=time.time();mg=1.04;b=Cam((0,0,0),(0,0,1),1,-1,1);b.__dict__.update(c.__dict__);b.ax=c.ax*mg;b.ay=(c.ay[0]*mg,c.ay[1]*mg);nx,ny=int(W*mg),int(H*mg)
    f=f'out/T_{name}_{nx}_{abs(hash((*c.E,*c.F,c.ax,*c.ay)))%10**8}.npy'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime('field.py'):T=np.load(f)
    else:T=b.march(nx,ny,48.);np.save(f,T)
    D=b.rays(nx,ny);P=b.E+D*T[...,None];n=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0));n=nrm(n);n*=np.sign(-(n*D).sum(-1,keepdims=True));hit=T<47.5;print('stone',round(time.time()-t0),flush=True)
    A=np.zeros((ny*nx,4),np.float32);paint(P.reshape(-1,3).astype(float),n.reshape(-1,3).astype(float),A);A=A.reshape(ny,nx,4)
    i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]],-1);t4=np.stack([T[:-1,:-1],T[:-1,1:],T[1:,:-1],T[1:,1:]],-1);ok=(t4.max(-1)-t4.min(-1)<.035*t4.min(-1)+.05)&(t4.max(-1)<47.5);q=q[ok];F=np.concatenate([q[:,[0,2,1]],q[:,[1,2,3]]]);M=[]
    M.append(('stone',P.reshape(-1,3),F,A[...,:3].reshape(-1,3),ROCK,None))
    if name!='all':
        ply(f'out/{TAG}_stone.ply',P.reshape(-1,3),F,A[...,:3].reshape(-1,3));M=[('stone',0,0,0,ROCK,0)]+[(n_,0,0,0,b_,0) for n_,b_ in(('hill',BARK),('leaf',LEAF),('grass',LEAF),('stem',BARK),('pile',BARK))];pickle.dump((M,T),open(f'out/{TAG}.pkl','wb'));print('built',round(time.time()-t0),flush=True);return c,M,T
    # the hill behind what is seen, so that no light leaks in
    from skimage.measure import marching_cubes
    d=.16;o=(-9.,-2.6,-17.);V=grid(*o,d,115,62,170);V[:,:,int((6.5+17)/d):]=-1.;v,fc,_,_=marching_cubes(np.pad(V+.16,1,constant_values=1.),0.);M.append(('hill',(v-1)*d+np.array(o),fc,np.full((len(v),3),.10),BARK,None))
    g=np.random.default_rng(5);w=T**2/np.clip(-(n*D).sum(-1),.12,1);w[~hit]=0;pix=(2*b.ax/nx)*((b.ay[1]-b.ay[0])/ny);w*=pix*1.0
    def scatter(m,per):
        k=g.random((ny,nx))<w*m*per;return P[k],n[k]
    gy=np.zeros((ny,nx));
    L=Tri();S=Tri();G=Tri();x,y,z=P[...,0],P[...,1],P[...,2];moss=A[...,3];fl=(n[...,1]>.55)&(z<-5.2);N3=lambda s,k,yy=1.:FB(P.reshape(-1,3)*[k,k*yy,k],s).reshape(ny,nx);path=np.abs(x-.6-.35*np.sin((z+6)*.32)*np.clip((-z-6)/6,0,1))
    # grass and moss tufts on the banks
    p,_=scatter(fl&(y<.3),900*np.clip((path-1.32)/1.6,0,1)*np.clip(N3(501,.9)*3.2-1.15,0,1));grass(G,p,g,.17)
    p,_=scatter(fl&(y<.3),260*np.clip((path-.55)/.8,0,1)*np.clip(N3(502,1.6)*3-1.3,0,1));grass(G,p,g,.07)
    p,_=scatter(~fl&(z<-5.0),140*moss*np.clip(N3(507,1.1)*3-1.3,0,1));grass(G,p,g,.13)
    # ferns at the foot of the rock and on its shelves
    r=N3(503,.8);foot=fl&(path>1.35)&(z>-9.2)&(z<-5.6);p,_=scatter(foot,3.4*np.clip(r*3-1.0,0,1));p=p[g.permutation(len(p))][:46]
    for j,a in enumerate(p):fern(L,a-np.array([0,.03,0]),0,g.uniform(.38,.80),900+j,lean=np.array([0,0,-.45]))
    p,k=scatter((n[...,1]>.35)&(y>.9)&(z<-5.0),1.1*np.clip(N3(504,.7)*3-1.1,0,1));k=k[:34]
    for j,a in enumerate(p[:34]):fern(L,a,0,g.uniform(.22,.48),2900+j,lean=np.array([k[j][0],-.2,-.8]))
    p,_=scatter(fl&(path>1.75)&(z<-7.6)&(T>1.7),.8);p=p[:16]
    for j,a in enumerate(p):fern(L,a,0,g.uniform(.35,.65),3900+j)
    # ivy that creeps over the rock, thickest above the mouth
    iv=np.clip((N3(505,.55)-.50+.17*np.exp(-((x-.6)/3.2)**2-((y-3.8)/1.2)**2)-.10*np.clip(-y,0,1))*7,0,1)*(z<-4.95)*(~fl)*(y>-1.0);p,k=scatter(iv,430);m=len(p);a=g.normal(size=(m,3))*.55+np.array([0,-1.,0]);a-=k*(a*k).sum(-1,keepdims=True)*.9
    leaves(L,p+k*g.uniform(.01,.07,(m,1)),a,nrm(k+g.normal(size=(m,3))*.35),.062*g.uniform(.45,1.25,m),np.array([.052,.090,.034])*g.uniform(.5,1.8,(m,1))*np.where(g.random((m,1))<.06,[2.6,1.3,.8],1.)*(1+g.normal(size=(m,3))*.08),IVY)
    # vines that hang over the opening
    deep=(z>-4.55)&(y>-.6)&(abs(x-.7)<2.2)&hit;cols=np.where(deep.any(0))[0];top=np.argmax(deep,0)
    if len(cols):
        for j in range(74):
            u=int(g.choice(cols));v=max(0,top[u]-int(g.integers(1,1+ny//60)));a=P[v,u]+np.array([0,.02,-.05]);e=abs(u-cols.mean())/(len(cols)/2);strand(L,S,a,g.gamma(2.2,.17)*(.55+1.0*e**2)+.08,g,np.array([0,0,-1.]))
    # fallen leaves
    p,k=scatter(fl&(y<0),26*np.clip(N3(506,.8)*2.4-.6,.1,1));m=len(p);a=g.normal(size=(m,3))*[1,.12,1];leaves(L,p+k*.012,a,nrm(k+g.normal(size=(m,3))*.35),.075*g.uniform(.6,1.3,m),np.array([[.30,.15,.045],[.23,.10,.03],[.33,.22,.07],[.13,.075,.035]])[g.integers(0,4,m)]*g.uniform(.6,1.15,(m,1)),OVAL,.5)
    # a small pile of stones somebody left
    from skimage.measure import marching_cubes as mc
    cy=ground(-1.32,-7.15)-.03;Q=Tri()
    for j,(rx,ry) in enumerate([(.27,.095),(.21,.075),(.165,.066),(.115,.052),(.066,.040)]):
        th=np.linspace(0,np.pi,60);ph=np.linspace(0,TAU,120,endpoint=False);u=np.stack([np.sin(th)[:,None]*np.cos(ph),np.cos(th)[:,None]*np.ones(120),np.sin(th)[:,None]*np.sin(ph)],-1);e=1+.30*(FB((u*1.3+j*9).reshape(-1,3),520).reshape(60,120)-.5)+.05*(FB((u*9+j*9).reshape(-1,3),521).reshape(60,120)-.5)
        cy+=ry;q=np.sign(u)*np.abs(u)**[.9,.8,.9]*e[...,None]*[rx,ry,rx*.86];q=q@np.array([[1,.05*np.sin(j*3.),0],[-.05*np.sin(j*3.),1,0],[0,0,1.]]);q+=[-1.32+.018*np.sin(j*2.2),cy,-7.15+.012*np.cos(j*3.1)];cy+=ry*.93
        a,k=np.meshgrid(np.arange(59),np.arange(120),indexing='ij');k2=(k+1)%120;ff=np.concatenate([np.stack([a*120+k,a*120+k2,a*120+k+120],-1).reshape(-1,3),np.stack([a*120+k2,a*120+k2+120,a*120+k+120],-1).reshape(-1,3)]);co=(np.array([.185,.178,.165])*(1-.12*(j%2)))[None]*(.72+.6*FB((q*9).reshape(-1,3),523))[:,None];Q.add(q.reshape(-1,3),ff,co)
    for nm,t,bs in(('leaf',L,LEAF),('grass',G,LEAF),('stem',S,BARK),('pile',Q,BARK)):
        if t.n:M.append((nm,)+t.get()+(bs,None));print(nm,len(M[-1][2]),end=' ')
    for nm,V,F,C,bs,N in M:ply(f'out/world_{nm}.ply',V,F,C)
    M=[(nm,0,0,0,bs,0) for nm,V,F,C,bs,N in M];pickle.dump((M,T),open(f'out/{TAG}.pkl','wb'));print('built',round(time.time()-t0),flush=True);return c,M,T
@njit(parallel=True,cache=True)
def _fb(P,s,O):
    for i in prange(len(P)):O[i]=fb(P[i,0],P[i,1],P[i,2],s,4)
def FB(P,s):
    O=np.zeros(len(P));_fb(np.ascontiguousarray(P,float),s,O);return O
def sky(m):
    """light from outside: a sky, brighter low down behind the visitor, and a moon or a hidden sun. y up; the picture runs 360 degrees"""
    W,H=512,256;v,u=np.meshgrid((np.arange(H)+.5)/H*np.pi,(np.arange(W)+.5)/W*TAU,indexing='ij');d=np.stack([np.sin(v)*np.sin(u),np.cos(v),-np.sin(v)*np.cos(u)],-1)
    o=np.zeros((H,W,3))+np.array(m['zen'])*np.clip(d[...,1:2],0,1)**.6+np.array(m['hor'])*np.exp(-np.abs(d[...,1:2])*3.2);o[d[...,1]<0]*=.12
    for dr,rad,col in m['sun']:
        dr=nrm(np.array(dr,float));a=np.arccos(np.clip(d@dr,-1,1));o+=np.exp(-(a/rad)**2)[...,None]*np.array(col)
    return o.astype(np.float32)
MOOD=dict(
 dusk=dict(zen=(.055,.095,.20),hor=(.09,.10,.16),sun=[((.86,.55,-.42),.10,(26,32,46)),((-.9,.22,-.5),.45,(.34,.20,.14))]),
 mist=dict(zen=(.40,.48,.52),hor=(.25,.30,.30),sun=[((.75,.72,-.35),.30,(11,10.4,8.6))]),
 night=dict(zen=(.018,.034,.080),hor=(.022,.032,.055),sun=[((-.80,.66,-.34),.06,(60,76,104))]))
def render(c,M,W,H,spp,what,mood='dusk',only=None):
    s=dict(type='scene',i=dict(type='path',max_depth=7,rr_depth=4,hide_emitters=what=='warm'))
    if what=='aov':s['i']=dict(type='aov',aovs='al:albedo,nn:sh_normal,dd:depth')
    if what=='sky':s['e']=dict(type='envmap',bitmap=mi.Bitmap(sky(MOOD[mood])),scale=1.)
    if what=='warm':
        for k,(p,r,co) in enumerate(m_ for m_ in [((-1.95,.15,2.75),.26,(105,41,11.5)),((-1.3,.9,3.5),.35,(40,17,5.5))]):s[f'l{k}']=dict(type='sphere',center=list(p),radius=r,b=dict(type='diffuse'),emitter=dict(type='area',radiance=dict(type='rgb',value=list(co))))
    if what=='warm': # the glow that reaches the doorstep: soft, because it comes from many places on the inner wall
        for k in range(7):q=k/7*TAU;o=[.95+.42*math.cos(q),.55+.50*math.sin(q),-3.75+.25*math.sin(2*q)];s[f'w{k}']=dict(type='spot',to_world=X4().look_at(origin=o,target=[.45+.5*math.cos(q),-1.5,-8.6],up=[0,1,0]),intensity=dict(type='rgb',value=[1.75,.69,.20]),cutoff_angle=52.,beam_width=18.)
    if what=='aov':s['e']=dict(type='constant')
    for nm,V,F,C,bs,N in M:
        if only and nm not in only:continue
        s[nm]=dict(type='ply',filename=f'out/{TAG}_{nm}.ply' if nm=='stone' else f'out/world_{nm}.ply',bsdf=bs)
    fov=2*math.degrees(math.atan(c.ax));cy=(c.ay[0]+c.ay[1])/2;hy=(c.ay[1]-c.ay[0])/2
    # a picture with an off-centre horizon: draw it taller, keep the part that is wanted
    top=max(abs(c.ay[0]),abs(c.ay[1]));full=int(round(H*top/hy));off=int(round((top-c.ay[1])/(2*top)*full))
    s['sensor']=dict(type='perspective',fov=fov,fov_axis='x',near_clip=.05,far_clip=200.,to_world=X4().look_at(origin=c.E.tolist(),target=(c.E+c.F).tolist(),up=c.U.tolist()),film=dict(type='hdrfilm',width=W,height=full,crop_offset_x=0,crop_offset_y=min(off,full-H),crop_width=W,crop_height=H,pixel_format='rgba' if what!='aov' else 'rgb',rfilter=dict(type='gaussian')),sampler=dict(type='independent',sample_count=spp))
    im=np.array(mi.render(mi.load_dict(s),spp=spp));return im
def smooth(im,al,nn,dd,it=3,sc=1.4):
    """clean the grain out of traced light, never across an edge: works on the light alone, with the colour of things taken out first"""
    a=np.maximum(al,.02);x=im/a;nn=nrm(nn);lum=lambda q:q.mean(-1);K=[1/16,1/4,3/8,1/4,1/16]
    fire=np.stack([np.roll(x,(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1)]);med=np.percentile(fire,80,0);x=np.minimum(x,med*2.5+.003)
    for k in range(it):
        st=2**k;o=np.zeros_like(x);wt=np.zeros(x.shape[:2]);l0=np.log(lum(x)+1e-3)
        for i in range(-2,3):
            for j in range(-2,3):
                sh=(i*st,j*st);xs=np.roll(x,sh,(0,1));ns=np.roll(nn,sh,(0,1));ds=np.roll(dd,sh,(0,1));w=K[i+2]*K[j+2]*np.clip((nn*ns).sum(-1),0,1)**(60/(1+k))*np.exp(-np.abs(dd-ds)/(.02*dd*st+.02))*np.exp(-np.abs(np.log(lum(xs)+1e-3)-l0)*sc*(1+k*.8));o+=xs*w[...,None];wt+=w
        x=(o+x*1e-3)/(wt[...,None]+1e-3)
    return x*a
if __name__=='__main__':
    name,W,H,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);moods=sys.argv[5].split(',');TAG=f'{name}_{W}'
    if os.environ.get('KEEP'):M,T=pickle.load(open(f'out/{TAG}.pkl','rb'));c=CAMS[name]
    else:c,M,T=build(name,W,H)
    if name=='all':sys.exit()
    t=time.time()
    av=render(c,M,W,H,32,'aov');al,nn,dd=av[...,-7:-4],av[...,-4:-1],av[...,-1];print('aov',av.shape,round(time.time()-t),flush=True);out=dict(al=al,nn=nn,dd=dd,T=T)
    for m in moods+['warm']:
        t=time.time();im=render(c,M,W,H,spp,'warm' if m=='warm' else 'sky',m);out[m]=smooth(im[...,:3],al,nn,dd);out[m+'_a']=im[...,3];print(m,round(time.time()-t),flush=True)
    np.savez(f'out/{name}_{W}.npz',**{k:np.asarray(v,np.float32) for k,v in out.items()})
