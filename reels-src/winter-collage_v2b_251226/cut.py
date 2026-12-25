import numpy as np,cv2
from PIL import Image
D="/mnt/project-files/food items images (digital)/Meals/"
for k,f in {'aloo':'Aloo','paneer':'Paneer','sattu':'Sattu','pyaz':'Aloo-Pyaz'}.items():
    im=np.array(Image.open(D+f+' Paratha Meal.png').convert('RGB'))
    bg=np.median(im[:40].reshape(-1,3),0);d=np.abs(im.astype(int)-bg).max(2).astype(np.uint8)
    m=(cv2.GaussianBlur(d,(0,0),1)>7).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25)))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=cv2.contourArea)
    a=np.zeros(m.shape,np.uint8);cv2.drawContours(a,[c],-1,255,-1)
    big=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    r=17 if k=='sattu' else 41
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r));big=cv2.morphologyEx(big,cv2.MORPH_OPEN,e)
    big=(cv2.GaussianBlur(big,(0,0),6)>127).astype(np.uint8)*255
    big=cv2.erode(big,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    a=cv2.resize(big,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA)
    o=Image.fromarray(np.dstack([im,a]));bb=o.getchannel('A').getbbox();print(k,bb);o.crop(bb).save(k+'.png')
o=Image.new('RGB',(1840,1500),(60,35,25))
for i,k in enumerate(['aloo','paneer','sattu','pyaz']):
    p=Image.open(k+'.png');p.thumbnail((900,730));o.paste(p,((i%2)*920+8,(i//2)*750+8),p)
o.save('cuts.jpg',quality=92)
import glob
o=Image.new('RGB',(7*260,360))
for i,f in enumerate(sorted(glob.glob('wood_*.jpg'))):
    try: p=Image.open(f).convert('RGB');p.thumbnail((255,355));o.paste(p,(i*260,0));print(i,f)
    except Exception as x: print(i,f,x)
o.save('woods.jpg')
