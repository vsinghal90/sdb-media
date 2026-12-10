# Usage: python3 cut/parallax.py <name> <secs> <z0> <z1> <cx> <cy> <k0> <k1> <focus> <dx> <dy> [W]
# Depth-parallax camera on one still (st/d/<name>_hd.jpg + _d.jpg) -> build/seg_<name>.mp4 (W x W*16/9, 30 fps, muted).
# Push from zoom z0 to z1 around (cx,cy); depth strength k0->k1 changes during the shot so near things slide against the background.
import sys,subprocess,numpy as np,cv2
n=sys.argv[1]; T,z0,z1,cx,cy,k0,k1,f,dx,dy=map(float,sys.argv[2:12]); W=int(sys.argv[12]) if len(sys.argv)>12 else 720; H=W*16//9
im=cv2.imread(f'st/d/{n}_hd.jpg').astype(np.float32); D=cv2.resize(cv2.imread(f'st/d/{n}_d.jpg',0).astype(np.float32)/255,(1080,1920))
GR=np.array([0.96,1.0,1.05],np.float32)  # warm grade (BGR gains)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=(xx+0.5)/W-0.5; v=(yy+0.5)/H-0.5
ease=lambda x:x*x*(3-2*x)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-vf','setsar=1','-movflags','+faststart',f'build/seg_{n}.mp4'],stdin=subprocess.PIPE)
fr=int(round(T*30))
for i in range(fr):
    a=ease(i/max(fr-1,1)); z=z0+(z1-z0)*a; k=k0+(k1-k0)*a
    bx=(cx+u/z)*1080; by=(cy+v/z)*1920
    d=cv2.remap(D,bx,by,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    mx=bx+(d-f)*k*dx*1080*a; my=by+(d-f)*k*dy*1920*a
    o=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*GR
    p.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(n,'ok',fr)
