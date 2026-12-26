from kit import *
z=np.load('out/starry.npz');N,S,V,M,P=[z[k] for k in('N','S','V','M','P')]
p=Pack(dict(N=N,S=S,V=V),[(N+S+V,1.),(S,.55),(V,.4)]);sk=M>.03;p.wave(sk,M,P,34000,0,.9,1);p.wave(~sk,M*0,P*0,12000,0);p.save('starry')
