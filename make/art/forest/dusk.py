# a third layer of light for the campfire painting: the last of the sunset. Added when the visitor turns the night back.
import numpy as np
from paint import W,H,X,Y,G,cl,sm,c3,noise,enc,map_coordinates
from PIL import Image
z=np.load('layers.npz');A,fA,cov,occ,wm=[z[k] for k in('A','fA','cov','occ','wm')]
c=np.load('comp.npz');BA,BF,isw=c['BA'],c['BF'],c['isw']
v=Y/620;sky=(c3(.0035,.0085,.024)*(1-cl(v))[...,None]+c3(.020,.056,.085)*cl(v)[...,None]**1.4)+np.exp(-((X-800)/420)**2-((Y-590)/170)**2)[...,None]*c3(.022,.046,.052)
r=cl(A.mean(-1)/sky.mean(-1),0,1.5)
side=np.exp(-((X-930)/620)**2)*.75+.35
cloud=noise(420,46,301,5,.55);cloud=sm(cloud,.46,.72)*sm(Y,60,260)*(1-sm(Y,430,540))
g=lambda c,y,h:c3(*c)*np.exp(-((Y-y)/h)**2)[...,None]
D=(g((.62,.205,.060),592,74)+g((.30,.090,.075),500,120)+g((.105,.045,.095),330,170)+g((.020,.026,.075),90,260))*side[...,None]
D+=(cloud*side)[...,None]*(g((.34,.105,.075),440,150)+g((.10,.05,.10),240,140))
D*=(r**.92)[...,None]
gr=sm(Y,604,640)[...,None];D=D*(1-gr)+A*(c3(1.7,1.0,1.15)+c3(3.4,1.2,.5)*np.exp(-((Y-640)/70)**2)[...,None])*gr
D=np.stack([G(D[...,i],.6) for i in range(3)],-1)
sy=np.clip(770-np.maximum(Y-772,0)*2.15+6*np.sin(Y*.5+X*.01),0,H-1);b=np.stack([G(D[...,i],(3,7)) for i in range(3)],-1)
R=np.stack([map_coordinates(b[...,i],[sy,X],order=1) for i in range(3)],-1)*.5
D=np.where(isw[...,None],R,D)
k=(1-cov)[...,None];D=D*k+fA*c3(1.5,.9,1.0)
np.save('dusk.npy',D.astype(np.float32))
if __name__=='__main__':
    # split the still air light into cold sky and lantern warmth
    amb=np.minimum(BA,np.stack([BA[...,2]*.62,BA[...,2]*1.15,BA[...,2]],-1));warm=BA-amb
    o=[enc(amb*n+warm+BF+D*d) for n,d in((1.35,1.),(1.,0.),(.42,0.))]
    Image.fromarray((np.concatenate([q[::2,::2] for q in o],1)*255).astype(np.uint8)).save('dusk.jpg')
