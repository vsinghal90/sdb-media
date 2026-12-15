# Usage: python3 cut/prep_clips.py [W] [keys...] -> build/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# Each segment uses the Wan clip src/ai/<k>_wan.mp4 if it exists, else the still src/ai/<still>.png with a slow push-in (+ real Mixkit steam on hot shots).
# One shared warm home-kitchen grade (owner rule 28 Nov) + soft top darkening behind text (cut/textdark.png).
import subprocess,sys,os,json
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
S=json.load(open('cut/segments.json'))
# key: (still or clip, clip start, steam overlay?, push-in focus y)
SRC={'hook1':('hookman',0,1,.45),'hook2':('src/stock/c006_dal_flow.mp4',0.5,0,.5),'up':('city',0,0,.5),'air':('src/stock/mixkit_182_bubbles.mp4',2.0,0,.5),
 'boil':('thermo',0,1,.55),'slow':('grain',0,1,.5),'leh':('leh',0,0,.5),'water':('tap',0,0,.5),'fix1':('soak',0,0,.5),'fix2':('whistle',0,1,.4),
 'end':('src/stock/c001_dal_rice_flow.mp4',0,0,.5)}
GR="colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02"
os.makedirs('build',exist_ok=True)
for k,(a,b) in S.items():
  if len(sys.argv)>2 and k not in sys.argv[2:]: continue
  f,st,steam,fy=SRC[k]; ln=b-a+0.1; out=f'build/seg_{k}.mp4'
  if not f.endswith('.mp4'):
    wan=f'src/ai/{f}_wan.mp4'
    if os.path.exists(wan): f=wan
    else:
      png=f'src/ai/{f}.png'
      if not os.path.exists(png): print('MISSING',k,png); continue
      fr=int(ln*30)
      fc=(f"[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1.0+0.07*on/{fr}':x='iw/2-iw/zoom/2':y='ih*{fy}-ih/zoom/2':d={fr}:s={W}x{H}:fps=30,{GR}[p];")
      ins=['-loop','1','-i',png,'-i','cut/textdark.png']
      if steam:
        ins+=['-ss','2','-t',str(ln),'-i','src/stock/steam_mixkit_1960.mp4']
        fc+=f"[2]crop=ih*9/16:ih,scale={W}:{H},format=gbrp,colorlevels=rimin=.3:gimin=.3:bimin=.3,colorchannelmixer=rr=.35:gg=.35:bb=.35[s];[p]format=gbrp[pp];[pp][s]blend=all_mode=screen,format=yuv420p[p2];"
      else: fc+="[p]null[p2];"
      fc+=f"[1]scale={W}:{H}[d];[p2][d]overlay=0:0[v]"
      subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-t',str(ln),'-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
      print(k,'still ok',flush=True); continue
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
  sp=max(1.0,ln/max(0.1,d-st)); pts=f"setpts={sp:.3f}*PTS," if sp>1.001 else ''
  crop="crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'(iw-min(iw,ih*9/16))/2':0"
  if 'flow' in f: crop="crop=iw*0.86:ih*0.86:iw*0.07:0"   # Flow sparkle mark bottom centre
  vf=f"{pts}{crop},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,fps=30,{GR}"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-i',f,'-i','cut/textdark.png','-filter_complex',f'[0]{vf}[v];[1]scale={W}:{H}[d];[v][d]overlay=0:0,trim=0:{ln}','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
  print(k,'clip ok',flush=True)
