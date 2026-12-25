# white trays: fit the tray outline (4 gently curved sides + rounded corners), keep the spoon
import numpy as np,cv2
from PIL import Image
D="/mnt/project-files/food items images (digital)/Meals/"
for k,f,R in (('sattu','Sattu',100),('pyaz','Aloo-Pyaz',118)):
    im=np.array(Image.open(D+f+' Paratha Meal.png').convert('RGB'));h,w=im.shape[:2]
    bg=np.median(im[:40].reshape(-1,3),0);d=np.abs(im.astype(int)-bg).max(2).astype(np.uint8)
    m=(cv2.GaussianBlur(d,(0,0),1)>5).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25)))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=cv2.contourArea)
    a=np.zeros((h,w),np.uint8);cv2.drawContours(a,[c],-1,1,-1)
    x0,y0,x1,y1=[(400,150,1395,1070),(275,85,1530,1130)][k=='pyaz']
    ys=np.arange(y0+130,y1-130);xs=np.arange(x0+130,x1-130)
    def fit(t,v):
        for _ in range(6):
            p=np.polyfit(t,v,2);r=np.abs(np.polyval(p,t)-v);q=r<=max(2,np.percentile(r,80));t,v=t[q],v[q]
        return p
    L=np.array([np.argmax(a[y,x0-25 if k=='sattu' else 0:])+(x0-25 if k=='sattu' else 0) for y in ys])
    if k=='sattu': q=ys>640;Lf=fit(ys[q],L[q]);Lf=np.array([0,*np.polyfit(ys[q],L[q],1)])
    else: Lf=fit(ys,L)
    Rf=fit(ys,np.array([w-1-np.argmax(a[y,::-1]) for y in ys]));T=fit(xs,np.array([np.argmax(a[:,x]) for x in xs]));B=fit(xs,np.array([h-1-np.argmax(a[::-1,x]) for x in xs]))
    Y,X=np.mgrid[0:2*h,0:2*w]/2;e=4
    M=((X>np.polyval(Lf,Y)+e)&(X<np.polyval(Rf,Y)-e)&(Y>np.polyval(T,X)+e)&(Y<np.polyval(B,X)-e)).astype(np.uint8)*255
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4*R+1,4*R+1)))
    if k=='sattu':
        o=np.array(Image.open('sattu.png').getchannel('A'));s=np.zeros((h,w),np.uint8);s[123:1077,309:1408]=o[:954,:1099]
        poly=np.zeros((h,w),np.uint8);cv2.fillPoly(poly,[np.array([[300,660],[300,600],[415,470],[415,540],[404,555],[359,615],[325,655]])],255)
        M=np.maximum(M,cv2.resize(cv2.min(s,poly),(2*w,2*h)))
    A=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA);o=Image.fromarray(np.dstack([im,A]));bb=o.getchannel('A').getbbox();print(k,bb);o.crop(bb).save(k+'.png')
o=Image.new('RGB',(1840,760),(60,35,25))
for i,k in enumerate(['sattu','pyaz']):
    p=Image.open(k+'.png');p.thumbnail((900,745));o.paste(p,(i*920+8,8),p)
o.save('cuts2.jpg',quality=92)
