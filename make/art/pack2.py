"""Makes the small files the page downloads. For each painting:
1. neighbouring pixels share a slot when nobody could tell them apart in any setting or moment (checked in 24 lit states);
2. slots nobody uses any more are dropped, the rest are put in an order that compresses well;
3. the map goes through a small adaptive binary coder, the tables through deflate.
File: b'SLOT', u32 header length, header (json), u32 map length, map, tables (deflate)."""
import numpy as np,json,base64,zlib,sys,struct,math,subprocess,time
from numba import njit
import os;D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def spec(key,j):
    n=j['n']
    if key=='campfire':return[('A',3,2),('F',3,2),('D',3,2),('m',1,2),('ph',1,2),('ix',1,2),('x',1,2),('y',1,2),('ty',1,1)],[('WA',j['nw'],72,3),('WF',j['nw'],72,3),('L',j['nf'],40,4)]
    if key=='waterfall':return[('A',3,2),('D',3,2),('m',1,2),('ph',1,2),('ix',1,2),('ty',1,1)],[('WA',j['nw'],216,3),('WD',j['nw'],216,3),('B',j['nf'],32,4),('Q',j['nf'],32,4)]
    return[(k,3,2) for k,_ in j['layers']]+[('m',1,2),('ph',1,2),('ix',1,2),('ty',1,1)],[(l['name'],l['n'],l['C'],l['ty']) for l in j['loops']]
@njit(cache=True)
def merge(M,F,TY,T1,T2):
    """F: slots x states x 3 as seen (0..255). A pixel takes the slot of the pixel to its left, above, or diagonal if it is close enough to its own"""
    H,W=M.shape;O=M.copy();S=F.shape[1];cnt=0
    for y in range(H):
        for x in range(W):
            a=M[y,x];best=1e9;b=a
            for c in range(4):
                if c==0:
                    if x==0:continue
                    q=O[y,x-1]
                elif c==1:
                    if y==0:continue
                    q=O[y-1,x]
                elif c==2:
                    if y==0 or x==0:continue
                    q=O[y-1,x-1]
                else:
                    if y==0 or x==W-1:continue
                    q=O[y-1,x+1]
                if q==a:best=0.;b=a;break
                if TY[q]!=TY[a]:continue
                s=0.;mx=0.;lim=T1*T1*S
                for i in range(S):
                    dr=float(F[a,i,0])-F[q,i,0];dg=float(F[a,i,1])-F[q,i,1];db=float(F[a,i,2])-F[q,i,2];l=.30*dr+.59*dg+.11*db;e=l*l*1.6+.10*(dr-l)**2+.05*(db-l)**2
                    s+=e
                    if e>mx:mx=e
                    if s>lim or mx>T2*T2:break
                if s<=lim and mx<=T2*T2 and s+c*.02*lim<best:best=s+c*.02*lim;b=q
            O[y,x]=b
            if b!=a:cnt+=1
    return O,cnt
# ---- the coder: 32 bit range, 12 bit probabilities, two speeds averaged
@njit(cache=True)
def encode(M,bits):
    H,W=M.shape;out=np.zeros(H*W*3+64,np.uint8);n=0;low=np.uint64(0);rng=np.uint64(0xffffffff)
    PF=np.full((3*625,2),32768,np.int64);PH=np.full((1<<12,2),32768,np.int64);PL=np.full((17*(1<<8),2),32768,np.int64);PT=np.full((4096,2),32768,np.int64)
    fl=np.zeros((H+1,W+2),np.int64);st=np.zeros(4,np.uint64);st[1]=rng;buf=[0];pos=np.zeros(1,np.int64);lits=0
    def put(P,i,b):
        p=(P[i,0]+P[i,1])>>1;r=st[1];s=np.uint64((int(r)>>16)*p);s=s if s>0 else np.uint64(1)
        if b:st[1]=s
        else:st[0]=st[0]+s;st[1]=r-s
        if b:P[i,0]+=(65535-P[i,0])>>4;P[i,1]+=(65535-P[i,1])>>7
        else:P[i,0]-=P[i,0]>>4;P[i,1]-=P[i,1]>>7
        if P[i,0]<64:P[i,0]=64
        if P[i,1]<64:P[i,1]=64
        if P[i,0]>65472:P[i,0]=65472
        if P[i,1]>65472:P[i,1]=65472
        # carry
        if st[0]>np.uint64(0xffffffff):
            k=pos[0]-1
            while out[k]==255:out[k]=0;k-=1
            out[k]+=1;st[0]=st[0]&np.uint64(0xffffffff)
        while st[1]<np.uint64(1<<24):
            out[pos[0]]=np.uint8(int(st[0])>>24);pos[0]+=1;st[0]=(st[0]<<np.uint64(8))&np.uint64(0xffffffff);st[1]=st[1]<<np.uint64(8)
    last=0
    for y in range(H):
        for x in range(W):
            a=M[y,x];l=M[y,x-1] if x else -1;u=M[y-1,x] if y else -1;d=M[y-1,x-1] if y and x else -1;e=M[y-1,x+1] if y and x<W-1 else -1
            # what the neighbours did: 0 left 1 up 2 diagonal 3 other diagonal 4 new
            c=fl[y+1,x]*125+fl[y,x+1]*25+fl[y,x+2]*5+(1 if l==u else 0)+(2 if l==d else 0)
            f=0 if a==l else 1 if a==u else 2 if a==d else 3 if a==e else 4;fl[y+1,x+1]=f
            put(PF,c,1 if f==0 else 0)
            if f:
                put(PF,625+c,1 if f==4 else 0)
                if f<4:
                    put(PT,c%125*3,1 if f==1 else 0)
                    if f>1:put(PT,c%125*3+1,1 if f==2 else 0)
                else:
                    # a new number: how far from the number above or left, sign and size, then the low bits
                    p=u if u>=0 else l if l>=0 else 0;g=l if l>=0 else p;p=(p+g)>>1;v=a-p;z=(v<<1) if v>=0 else ((-v<<1)-1);k=0;w=z+1
                    while (w>>(k+1))>0:k+=1
                    ctx=min(15,last)*20
                    for i in range(k):put(PH,ctx+i,1)
                    put(PH,ctx+k,0)
                    t=1
                    for i in range(k-1,-1,-1):
                        b=(w>>i)&1;q=k-1-i
                        if q<4:put(PL,k*256+t,b);t=t*2+b
                        else:put(PL,k*256+200+min(i,20),b)
                    last=k;lits+=1
    for i in range(5):
        out[pos[0]]=np.uint8(int(st[0])>>24);pos[0]+=1;st[0]=(st[0]<<np.uint64(8))&np.uint64(0xffffffff)
    return out[:pos[0]].copy(),lits
def planes(a):a=a.astype('<u2');return[(a>>8).astype(np.uint8),(a&255).astype(np.uint8)]
def delta(a):b=a.copy();b[1:]=a[1:]-a[:-1];return b
def run(key,T1=3.2,T2=9.):
    t0=time.time();j=json.load(open(D+f'packs/{key}.json'));raw=zlib.decompress(base64.b64decode(j.pop('data')));n=j['n'];H,W=j['H'],j['W'];cols,tabs=spec(key,j);o=2*H*W;C={}
    for nm,k,b in cols:
        a=np.frombuffer(raw,np.uint8 if b==1 else '<u2',n*k,o);o+=n*k*b;C[nm]=a.reshape(n,k) if k>1 else a
    L={}
    for nm,c,w,ty in tabs:L[nm]=np.frombuffer(raw,np.uint8,c*w,o).reshape(c,w);o+=c*w
    assert o==len(raw),(o,len(raw));M=np.frombuffer(open(f'../out/map_{key}.bin','rb').read(),'<u2').reshape(H,W).astype(np.int32);F=np.frombuffer(open(f'../out/states_{key}.bin','rb').read(),np.uint8).reshape(-1,n,3).transpose(1,0,2).copy();ty=C['ty'].astype(np.int64)
    O,cnt=merge(M,F,ty,T1,T2);err=F[O].astype(np.float32)-F[M];mse=(err**2).mean((0,1,3));ps=10*np.log10(255**2/np.maximum(mse,1e-6))
    used=np.unique(O);fm=F.mean(1)@np.array([.3,.59,.11]);f2=F[used].reshape(len(used),-1).astype(np.float32)
    # order: by kind, then along the strongest direction of change, brightest last
    od=used[np.lexsort((fm[used],ty[used]))];rk=np.full(n,-1,np.int64);rk[od]=np.arange(len(od));N=rk[O].astype(np.int64);m=len(od)
    enc,l=encode(N,16)
    parts=[];meta=[]
    for nm,k,b in cols:
        a=C[nm][od]
        if nm=='ix' :
            a=a.astype(np.int64).copy();typ=ty[od]
            done={}
            for tn,c,w,tt in tabs:
                if tt in done:continue
                s_=typ==tt;u,inv=np.unique(a[s_],return_inverse=True);a[s_]=inv;done[tt]=u
            KEEP=done
        if b==1:parts.append(delta(a.astype(np.uint8)))
        else:
            q=(a.astype(np.int64)&~15) if nm not in('ix','x','y') else a
            if nm in('A','F','D') or k==3:
                for ch in range(3):hi,lo=planes(q[:,ch]);parts+=[delta(hi),lo]
            else:hi,lo=planes(q);parts+=[delta(hi),lo]
    nn={}
    for nm,c,w,tt in tabs:
        a=L[nm][KEEP[tt]];nn[nm]=len(a);qs=dict(lamps=3,waterfall=3).get(key,1);a=(np.minimum(255,(a.astype(int)+qs//2)//qs*qs)).astype(np.uint8);b=a.copy();step=3 if w in(72,216) else 1;b[:,step:]=a[:,step:]-a[:,:-step];parts.append(b.T.copy())
    if 'loops' in j:
        for l_ in j['loops']:l_['n']=nn[l_['name']]
    if 'nw' in j:j['nw']=nn['WA']
    if 'nf' in j:j['nf']=nn['L' if key=='campfire' else 'B']
    j['n']=m;j['key']=key;j['cols']=[[nm,k,b] for nm,k,b in cols];j['tabs']=[[nm,nn[nm],w] for nm,c,w,tt in tabs]
    hd=json.dumps(j,separators=(',',':')).encode();hd+=b' '*((-len(hd))%4);body=zlib.compress(b''.join(p.tobytes() for p in parts),9);out=b'SLOT'+struct.pack('<I',len(hd))+hd+struct.pack('<I',len(enc))+enc.tobytes()+body
    open(D+f'../paint/{key}.bin','wb').write(out);np.save(f'../out/chk_{key}.npy',N.astype(np.uint16));print(key,'slots',n,'->',m,'same as a neighbour',round(1-l/(H*W),3),'map',len(enc),'tables',len(body),'total',round(len(out)/1e6,2),'MB  psnr worst',round(ps.min(),1),'median',round(float(np.median(ps)),1),round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:run(k)
