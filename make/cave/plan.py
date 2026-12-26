"""Where everything in the cave is. The cave is ten rooms, each cut to begin and end with exactly the same few metres of passage,
so any room can follow any other and the walk never has to end. z runs along a room (0 to 11 m), y up, x right."""
import numpy as np, math, json
L=11.;PAD=266*L/1128;WATER=-1.66
KEYS=['campfire','starry','monsoon','waterfall','lilies','kambara','tea','ghat','maple','lamps'];NB=len(KEYS)
SIDE=[-1,1,-1,1,-1,1,-1,1,-1,1];W_=[3.04,3.3,2.9,3.3,3.4,3.1,3.3,3.6,3.4,3.5]
RH=[3.0,3.5,2.9,3.6,3.7,3.1,3.4,4.0,3.3,3.9];PZ=[6.3,6.1,6.2,6.2,6.1,6.0,6.3,6.1,6.2,5.2];RW=[4.05,4.2,4.0,4.15,4.45,4.1,4.2,4.35,4.2,4.2]
# the passage every room shares: centre line, half width, roof, floor, at places from -PAD to L+PAD
JO=[(-PAD-1.9,1.1,2.4,2.7,1.52),(-1.9,1.70,1.95,2.55,1.5),(0.,0.,1.42,2.30,1.46),(1.9,-1.70,1.95,2.55,1.5)]
def knots(b):
    s=SIDE[b];K=[(z,x,w,h,f) for z,x,w,h,f in JO];z=PZ[b]
    K+=[(z-.5,s*.62,RW[b],RH[b],1.56)]
    if b==NB-1:K+=[(8.05,.55,3.05,2.75,1.5)]           # the last room is wide at the end: a pillar stands there, with a way round on each side
    K+=[(L-1.9,1.70,1.95,2.55,1.5),(L,0.,1.42,2.30,1.46),(L+1.9,-1.70,1.95,2.55,1.5),(L+PAD+1.9,-1.1,2.4,2.7,1.52)]
    return np.array(K,np.float64)
def lerp(K,z,c):
    i=int(np.clip(np.searchsorted(K[:,0],z)-1,0,len(K)-2));t=np.clip((z-K[i,0])/(K[i+1,0]-K[i,0]),0,1);t=t*t*(3-2*t);return K[i,c]+(K[i+1,c]-K[i,c])*t
PAINT=[]
for b in range(NB):
    s=SIDE[b];K=knots(b);w=W_[b];x=lerp(K,PZ[b],1)+s*(lerp(K,PZ[b],2)-1.02);PAINT.append(dict(key=KEYS[b],pos=[round(float(x),3),.36,PZ[b]],yaw=round(-s*1.12,3),w=w,h=round(w/1.6,3)))
TORCH=dict(z=1.75,side=-1,y=.62)
POOL=dict(bay=4,x=1.95,z=5.7,rx=1.95,rz=2.5)
PILLAR=dict(bay=NB-1,x=.62,z=8.1,r=.62)
# carvings: motif, room, z, side, height, size, kind (1 cut into the stone, 0 red earth)
CARVE=[('hand',0,2.9,1,.25,.42,0),('hand',0,3.35,1,.05,.40,0),('hand',0,3.7,1,.42,.42,0),('hunters',0,6.6,1,.15,1.7,0),('spiral',0,8.7,1,.75,.9,1),
 ('sun',1,7.6,-1,.75,1.0,1),('moons',1,3.4,1,.95,1.5,1),
 ('elephant',2,6.4,1,.30,1.9,0),('rain',2,3.2,-1,.6,1.0,1),('hand',2,9.0,-1,.25,.42,0),
 ('fish',3,4.2,-1,.15,1.1,1),('wave',3,8.0,-1,.05,1.4,1),
 ('lotus',4,3.6,1,.7,1.3,1),('bird',4,8.9,-1,.6,1.0,1),
 ('deer',5,4.0,-1,.30,1.5,1),('hunters',5,7.7,-1,.15,1.6,0),
 ('tree',6,4.6,1,.45,1.7,1),('dance',6,8.0,1,.1,1.9,0),
 ('sun',7,8.4,-1,.65,1.25,1),('lotus',7,3.4,-1,.45,1.1,0),
 ('bird',8,7.4,1,.75,1.1,1),('rings',8,3.6,1,.35,1.0,1),
 ('spiral',9,3.3,-1,.5,1.1,1),('hand',9,6.9,-1,.05,.42,0),('hand',9,7.35,-1,.25,.40,0)]
# things to find that open something. mark: which picture in marks.png; room, z, side, height, width
EGGS=[('handle',1,5.3,-1,.26,3.0),('groundwork',2,8.3,1,.20,1.25),('paper',3,6.1,-1,.28,1.25),('prompt',5,5.9,-1,.24,1.2),('tally',6,6.3,1,.50,1.3),('compass',7,5.6,-1,.30,1.25),('porch',8,5.6,1,.22,1.25),('eye',9,5.1,-1,.32,1.25)]
if __name__=='__main__':
    for p in PAINT:print(p)
