# Usage: python3 cut/prep_clips.py [W] -> build/seg_<k>.mp4 (W x W*16/9, muted, 30 fps; default 720)
# Tadka bhar denge v1 (10 Dec 2026). Sources:
#  src/uncle.mp4, src/dal.mp4 (Flow Omni 1.2 Flash 720p, Ashish's Google), src/tadka.mp4 (Flow Omni 360p) - AI, label ON
#  photos/roti_dry.png (HF Z-Image), photos/ghee_roti.png + photos/khichdi_plain.png (Gemini Nano Banana, SDB profile) - AI stills, slow push-in
#  achaar = our real "Mixed Veg Pickle" photo; thali = our real Roti & Rice Meal (Veg Thali) tray on the locked kitchen counter plate
#  p4 = locked kitchen wall plate (empty counter), evening grade
import subprocess,sys,os
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
GR="colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02"
EVE="eq=brightness=-0.06:gamma=0.88:saturation=0.9,colorbalance=rs=.07:gs=.02:bs=-.07,vignette=PI/3.6"
P='/mnt/project-files/'
def zc(z): return f"scale=iw*{z}:ih*{z}:flags=lanczos,crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:0"   # zoom kept to the top: drops the Flow sparkle at the bottom
CLIP={ # key: (src, start, length, zoom, speed, grade)
 'hook':('src/dal.mp4',0.0,4.3,1.12,1.0,GR),
 'p1':('src/dal.mp4',2.5,1.3,1.35,1.0,GR),
 'f1':('src/uncle.mp4',0.0,1.4,1.12,1.0,GR),
 'tadka':('src/tadka.mp4',1.6,1.6,1.12,1.0,GR),
 'f2':('src/uncle.mp4',1.2,1.0,1.25,1.0,GR),
 'f3':('src/uncle.mp4',2.2,1.1,1.12,1.0,GR),
 'f4':('src/uncle.mp4',3.3,1.3,1.25,1.0,GR),
 'end':('src/uncle.mp4',0.0,5.0,1.12,1.0,GR)}
STILL={ # key: (image, length, z0, z1, cx, cy, grade)  slow push-in
 'p2':('photos/roti_dry.png',1.3,1.0,1.12,.5,.62,GR),
 'ghee':('photos/ghee_roti.png',1.1,1.14,1.24,.5,.35,GR),
 'p3':('photos/khichdi_plain.png',1.1,1.0,1.12,.5,.72,GR),
 'achaar':(P+'food items images (digital)/Sides/Mixed Veg Pickle.webp',1.1,1.0,1.1,.47,.42,GR),
 'p4':(P+'sdb/kitchen-look/wall.png',1.8,1.0,1.08,.5,.6,EVE),
 'thali':('photos/thali_counter.png',2.0,1.4,1.6,.53,.53,GR)}
only=sys.argv[2:] 
for k,(f,st,ln,z,sp,gr) in CLIP.items():
  if only and k not in only: continue
  vf=f"{zc(z)},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,fps=30,{gr}"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t',str(ln+0.1),'-i',f,'-i','cut/textdark.png','-filter_complex',f'[0]{vf}[v];[1]scale={W}:{H}[d];[v][d]overlay=0:0','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f'build/seg_{k}.mp4'],check=True); print(k,'ok',flush=True)
for k,(f,ln,z0,z1,cx,cy,gr) in STILL.items():
  if only and k not in only: continue
  n=int(ln*30)+3
  # cover-crop to 9:16 around (cx,cy), then smooth push-in z0->z1 (oversampled 2x to avoid zoompan jitter)
  vf=(f"scale='if(gt(a,9/16),-2,{2*W})':'if(gt(a,9/16),{2*H},-2)':flags=lanczos,crop={2*W}:{2*H}:'(iw-{2*W})*{cx}':'(ih-{2*H})*{cy}',"
      f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d={n}:s={W}x{H}:fps=30,{gr}")
  subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-t',str(ln+0.2),'-i',f,'-i','cut/textdark.png','-filter_complex',f'[0]{vf}[v];[1]scale={W}:{H}[d];[v][d]overlay=0:0','-t',str(ln+0.1),'-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f'build/seg_{k}.mp4'],check=True); print(k,'ok',flush=True)
