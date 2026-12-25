# cut.py: tempo voices, place lines, cut 9:16 segments (no audio) -> ~/roti/build/seg_*.mp4, timeline.json
import subprocess,json
R='/root/roti'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
V=[('hook','hook2',1.10),('ready','ready',1.06),('roll','roll',1.06),('map','map',1.06),('tawa','tawa',1.0),('mom','mom',1.0),('retry','retry',1.06),('end','end5',1.0)]
t=0.15; TL=[]
for k,src,tp in V:
  o=f'{R}/build/v_{k}.wav'
  subprocess.run(['ffmpeg','-v','error','-y','-i',f'{R}/voice/{src}.wav','-af',f'atempo={tp}','-ar','48000',o],check=True)
  d=dur(o); TL.append([k,round(t,2),round(t+d,2)]); t+=d+(0.45 if k in('hook','ready','map') else 0.3)
T=round(TL[-1][2]+1.4,2)
# segment boundaries: each shot spans from its line start (first from 0) to next line start
b=[0]+[x[1]-0.15 for x in TL[1:]]+[T]
# clip, src start, crop x-centre (fraction), zoom
C={'hook':('3696029.mp4',0.0,0.55),'ready':('3696030.mp4',0.6,0.52),'roll':('5674717.mp4',1.0,0.42),'map':('9346248.mp4',4.0,0.5),
   'tawa':('9346255.mp4',3.6,0.5),'mom':('4326533.mp4',2.0,0.55),'retry':('5674717.mp4',6.0,0.55),'end':('9346248.mp4',7.2,0.5)}
for i,(k,a,_) in enumerate(TL):
  f,ss,cx=C[k]; L=b[i+1]-b[i]
  w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'{R}/hi/{f}']).decode().split(','))
  z=0.78 if f=='5674717.mp4' else 1.0
  if w>h:
    ch=int(h*z)//2*2; cw=int(ch*9/16)//2*2; x=int(max(0,min(w-cw,cx*w-cw/2)))
    vf=f'crop={cw}:{ch}:{x}:{h-ch},'
  else: vf=''
  srcd=dur(f'{R}/hi/{f}'); speed=1.0
  if ss+L>srcd: speed=(srcd-ss-0.05)/L   # slow down if clip too short
  vf+=f"scale=1080:1920:flags=lanczos,setpts={1/speed if speed<1 else 1}*(PTS-STARTPTS),fps=30,eq=saturation=1.05:gamma=1.02,colorbalance=rm=0.03:bm=-0.03,trim=duration={L:.3f},setpts=PTS-STARTPTS"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f'{R}/hi/{f}','-an','-vf',vf,'-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',f'{R}/build/seg_{i}_{k}.mp4'],check=True)
  print(k,a,_,'shot',round(b[i],2),round(b[i+1],2),'speed',round(speed,2))
json.dump({'TL':TL,'B':b,'T':T},open(f'{R}/build/timeline.json','w'))
print('T',T)
