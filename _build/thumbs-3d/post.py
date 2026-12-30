import sys
from PIL import Image,ImageFilter,ImageChops,ImageEnhance
import numpy as np, subprocess, os
src,out,W=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=Image.open(src).convert('RGB'); w,h=im.size
a=np.asarray(im).astype(float)/255
lum=a.max(2,keepdims=True); br=a*np.clip((lum-.72)/.28,0,1)
b=Image.fromarray((br*255).astype('uint8')); g=np.zeros_like(a)
for s,k in((.004,.30),(.014,.26),(.04,.22)): g+=k*np.asarray(b.filter(ImageFilter.GaussianBlur(w*s))).astype(float)/255
a=1-(1-a)*(1-np.clip(g,0,1))
y,x=np.mgrid[0:h,0:w]; d=np.hypot((x/w-.5)*1.05,(y/h-.52)*.95); a*=(1-.75*np.clip(d-.36,0,1)**1.15)[...,None]
im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
L=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo.png')).convert('RGBA'); lw=int(w*.17); L=L.resize((lw,L.height*lw//L.width),Image.LANCZOS)
sh=Image.new('RGBA',im.size); p=(int(w*.03),int(h*.045)); m=Image.new('L',im.size); m.paste(L.split()[3],p); m=m.filter(ImageFilter.GaussianBlur(w*.008)).point(lambda v:min(255,v*2))
im.paste((2,5,18),(0,0),m); im.paste(L,p,L)
if W!=w: im=im.resize((W,W*9//16),Image.LANCZOS)
im.save(out,quality=85,optimize=True,progressive=True) if out.endswith('jpg') else im.save(out)
