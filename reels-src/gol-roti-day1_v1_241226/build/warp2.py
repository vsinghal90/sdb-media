# warp2.py in out : track the roti blob each frame and bend its outline into a wobbly "map" shape (outward lobes only, pan untouched)
import sys,subprocess,numpy as np,cv2
i,o=sys.argv[1:3]; W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
prev=(530,1065)
def track(f):
  global prev
  hsv=cv2.cvtColor(f,cv2.COLOR_RGB2HSV)
  m=(hsv[...,2]>105).astype(np.uint8)
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
  n,lab,st,cen=cv2.connectedComponentsWithStats(m)
  best=None
  for k in range(1,n):
    if st[k,0]>5 and st[k,0]+st[k,2]<1075 and 30000<st[k,4]<300000 and 600<cen[k][1]<1500:
      d=np.hypot(cen[k][0]-prev[0],cen[k][1]-prev[1])
      if best is None or d<best[0]: best=(d,k)
  if best is None: return None
  k=best[1]; x,y,w,h=st[k,:4]; prev=tuple(cen[k]); return cen[k][0],cen[k][1],w/2,h/2
dec=subprocess.Popen(['ffmpeg','-v','error','-i',i,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
S=(530,1065,320,118); n=0; log=[]
while True:
  b=dec.stdout.read(W*H*3)
  if len(b)<W*H*3: break
  f=np.frombuffer(b,np.uint8).reshape(H,W,3)
  t=track(f)
  if t: S=t if S is None else tuple(0.7*np.array(S)+0.3*np.array(t))
  cx,cy,ax,ay=S; ax*=0.97; ay*=0.97; log.append((round(cx),round(cy),round(ax),round(ay)))
  u=(xx-cx)/ax; v=(yy-cy)/ay; rho=np.sqrt(u*u+v*v)+1e-6; th=np.arctan2(v,u)
  A=np.clip(0.30*np.sin(2*th+0.6)+0.22*np.sin(3*th-1.1)+0.14*np.sin(5*th+2.0)+0.06,0,0.42)*np.where(np.sin(th)>0.3,0.4,1.0)
  g=1+A*np.clip((1.9-rho)/0.6,0,1)**1.5*np.clip(rho/0.6,0,1)
  mx=(cx+u/g*ax).astype(np.float32); my=(cy+v/g*ay).astype(np.float32)
  M=np.clip((1.0-rho/g)/0.06,0,1)[...,None]
  w=cv2.remap(f,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  enc.stdin.write((w*M+f*(1-M)).astype(np.uint8).tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n,log[::15])
