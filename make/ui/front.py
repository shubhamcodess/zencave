"""the picture shown when the address is shared, the logo for the README, and a sketch of the front page. python3 front.py"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G
H=os.path.dirname(os.path.abspath(__file__))+'/../';P=os.environ.get('PAGE',H+'../');L=lambda f:np.asarray(Image.open(P+f).convert('RGB')).astype(float)/255
un=lambda c:-np.log(1-np.minimum(c,.985)**1.8)/3;show=lambda x:(1-np.exp(-3*np.maximum(x,0)))**(1/1.8)
def scene(k,W,Hh,cx=.5,cy=.5,zoom=1.):
    a=Image.open(f'{P}gate/{k}-sky.webp').convert('RGB');b=Image.open(f'{P}gate/{k}-fire.webp').convert('RGB').resize(a.size,Image.BICUBIC);s=max(W/a.width,Hh/a.height)*zoom;w,h=W/s,Hh/s;x=(a.width-w)*cx;y=(a.height-h)*cy;box=(x,y,x+w,y+h);f=lambda i:np.asarray(i.resize((W,Hh),Image.LANCZOS,box=box)).astype(float)/255
    return show(un(f(a))+un(f(b))*1.12)
def put(im,f,w,x,y,col=(1,1,1),sh=1.):
    m=Image.open(P+'look/'+f);h=int(w*m.height/m.width);a=np.zeros(im.shape[:2]);q=np.asarray(m.resize((int(w),h),Image.LANCZOS))[...,3]/255.;x=int(x-w/2);y=int(y);a[y:y+h,x:x+int(w)]=q;d=np.clip(G(a,7)*1.3+G(a,2)*.5,0,1)[...,None]*sh*.62;im=im*(1-d);return im*(1-a[...,None])+np.array(col)*a[...,None],h
def ember(im,x,y,r):
    yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]];d=np.hypot((xx-x),(yy-y)*1.1)/r;im=im+np.exp(-(d/5)**2)[...,None]*np.array([1,.42,.1])*.42;a=np.clip((1.05-d)*r/1.5,0,1)[...,None];return im*(1-a)+np.array([1,.80,.46])*a
def text(im,s,size,x,y,col,it=False):
    from fontTools.ttLib import TTFont;f='/tmp/_cave%d.ttf'%it
    if not os.path.exists(f):t=TTFont(P+'look/'+('fell-italic' if it else 'fell')+'.woff2');t.flavor=None;t.save(f)
    F=ImageFont.truetype(f,size);w=F.getlength(s);m=Image.new('L',(im.shape[1],im.shape[0]));ImageDraw.Draw(m).text((x-w/2,y),s,font=F,fill=255);a=np.asarray(m)/255.;d=np.clip(G(a,9)*1.6+G(a,3)*.7,0,1)[...,None]*.75;im=im*(1-d);return im*(1-a[...,None])+np.array(col)*a[...,None]
def door(im,x,top,vh,words=True):
    mw=np.clip(.17*vh,92,150);im,h=put(im,'mark.webp',mw,x,top);im=ember(im,x+mw*(-.016),top+h*.88,mw*.05);y=top+h+np.clip(.024*vh,12,22);im,h=put(im,'word.webp',np.clip(.38*vh,208,320),x,y);y+=h+np.clip(.018*vh,9,16)
    if words:s=int(np.clip(.027*vh,18,23));im=text(im,'Something in the dark is still painting.',s,x,y,(.94,.89,.78),True);y+=s*1.25+np.clip(.044*vh,16,40)+9;s=int(np.clip(.034*vh,23,29));im=text(im,'Come in',s,x,y,(1,.91,.77))
    return im
save=lambda im,f,**k:Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(f,**k)
if __name__=='__main__':
    im=scene('wide',1200,630,.5,.62,1.02);mw=150;im,h=put(im,'mark.webp',178,600,150);im=ember(im,597,150+h*.88,9);im,_=put(im,'word.webp',430,600,150+h+26);save(im,P+'look/share.jpg',quality=86,optimize=True)
    im=np.zeros((420,840,3))+np.array([.045,.042,.05]);yy,xx=np.mgrid[0:420,0:840];im+=np.exp(-((xx-420)/210.)**2-((yy-235)/120.)**2)[...,None]*np.array([.34,.14,.03]);im,h=put(im,'mark.webp',210,420,50,(.93,.88,.79));im=ember(im,417,50+h*.88,11);im,_=put(im,'word.webp',460,420,50+h+34,(.93,.88,.79));save(im,H+'shots/readme-logo.png',optimize=True)
    for n,k,W,Hh in(('d','wide',1440,810),('p','tall',390,844)):
        vh=Hh;T=np.clip(.17*vh,92,150)*.904+np.clip(.024*vh,12,22)+np.clip(.38*vh,208,320)*.15+np.clip(.018*vh,9,16)+np.clip(.027*vh,18,23)*1.25+np.clip(.044*vh,16,40)+max(54,np.clip(.034*vh,23,29)*1.15+21);save(door(scene(k,W,Hh,.5,.5,1.035),W/2,Hh/2-T/2,vh),H+f'shots/front_{n}.png')
