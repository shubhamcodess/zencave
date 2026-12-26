# unpacks the page's pictures so that the off-screen tests can read them without a browser
import json,glob,os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))+'/';P=H+'../../';O=H+'../raw/';os.makedirs(O,exist_ok=True)
for f in glob.glob(P+'*/*.jpg')+glob.glob(P+'*/*.webp'):
    n=os.path.basename(f).rsplit('.',1)[0];o=O+n+'.rgb'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f):im=Image.open(f).convert('RGB');json.dump(im.size,open(O+n+'.json','w'));open(o,'wb').write(im.tobytes())
