import numpy as np,json
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
# paratha: real photo, traced ellipses (same trace as food-library/replate.py)
src=Image.open('aloo-paratha-meal.webp').convert('RGBA');print(src.size)
E=[[540.1,469.1,207.2,200.2],[722.84,451.63,174.6,183.9]]
S=3;m=Image.new('L',(src.width*S,src.height*S),0);d=ImageDraw.Draw(m)
for cx,cy,rx,ry in E:d.ellipse([S*(cx-rx),S*(cy-ry),S*(cx+rx),S*(cy+ry)],fill=255)
hi=Image.open('/mnt/project-files/food items images (digital)/Meals/Aloo Paratha Meal.png').convert('RGB');print('hi',hi.size)
im=src.resize(m.size,Image.LANCZOS);im.putalpha(m);im.crop(m.getbbox()).save('cut/paratha.png')
def keep(name,box,fn,minsz=.02,out=None,w=900):
    im=Image.open(f'st/{name}.jpg').convert('RGB').crop(box);a=np.array(im).astype(int);k=fn(a);k=nd.binary_opening(k,iterations=1)
    l,n=nd.label(k);s=nd.sum(k,l,range(1,n+1));k=np.isin(l,1+np.where(s>s.max()*minsz)[0]);k=nd.binary_erosion(k)
    if 'dhan' not in out:k=nd.binary_fill_holes(k)
    al=Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1));im=im.convert('RGBA');im.putalpha(al);b=al.getbbox();im=im.crop(b);im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);im.save(f'cut/{out}.png');print(out,im.size)
green=lambda a:(a[...,1]-a[...,2]>25)&(a[...,1]>70)
g2=lambda a:(a[...,1]-a[...,2]>18)&(a[...,1]>a[...,0]+4)
W,H=Image.open('st/5956198.jpg').size;print(W,H)
keep('5956198',(0,0,W,H),green,.3,'chilli1');keep('5956196',(0,0,W,H),green,.3,'chilli2',300)
W,H=Image.open('st/4113888.jpg').size;keep('4113888',(0,int(H*.14),int(W*.5),H),g2,.01,'dhaniya')
W,H=Image.open('st/6037886.jpg').size
keep('6037886',(int(W*.3),int(H*.2),int(W*.56),int(H*.62)),lambda a:(a[...,0]-a[...,2]>30),.3,'aloo1')
keep('6037886',(int(W*.08),int(H*.4),int(W*.325),int(H*.72)),lambda a:(a[...,0]-a[...,2]>30),.3,'aloo2')
W=Image.new('RGB',(1500,900),'#777')
import glob
for i,f in enumerate(sorted(glob.glob('cut/*.png'))):
    q=Image.open(f);q.thumbnail((480,430));W.paste(q,(i%3*500,i//3*450),q)
W.save('cutsheet.jpg')
