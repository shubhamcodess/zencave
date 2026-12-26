import os,sys,numpy as np;H=os.path.dirname(os.path.abspath(__file__))+'/'
from PIL import Image
for k in sys.argv[1:]:Image.frombytes('RGB',(1600,1000),open(H+f'../raw/full_{k}.rgb','rb').read()).resize((1024,512),Image.LANCZOS).save(H+f'../../paint/{k}.jpg',quality=84)
