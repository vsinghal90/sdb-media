# Usage: OUTD=build/v1 python3 cut_prep.py [W] [keys] -> OUTD/seg_<k>.mp4 (W x W*16/9, 30 fps, muted)
# Moving stills (owner chose "free route only" 16 Dec): slow push-in/pan on Z-Image stills, real Mixkit steam screened on hot shots;
# + reused own clips: Wan foggy-window clip and Z-Image kulhad still (curd reel), Pexels gajar halwa kadhai photo (gajar halwa reel).
import subprocess,sys,os,json
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='22' if W<1000 else '17'
os.makedirs(os.environ.get('OUTD','build/v1'),exist_ok=True)
S=json.load(open('cut/segments.json'))
ex=lambda f:os.path.exists(f)
G="colorbalance=rs=.03:gs=.01:bs=-.03:rm=.02:bm=-.02,eq=saturation=1.04:contrast=1.03"
for k,(a,b,src,z0,z1,cx,cy,steam) in S.items():
  if len(sys.argv)>2 and k not in sys.argv[2:]: continue
  if isinstance(src,list): src=next((s for s in src if ex(s)),src[-1])
  ln=b-a+0.1; fr=int(ln*30)+1; out=os.environ.get('OUTD','build/v1')+f'/seg_{k}.mp4'
  if src.endswith('.mp4'):
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    st=z0; sp=max(1.0,ln/max(.1,d-st))
    vf=f"setpts={sp:.3f}*PTS,crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale={W}:{H}:flags=lanczos,fps=30,zoompan=z='1+0.0015*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps=30,{G}"
    ins=['-ss',str(st),'-i',src]; fc=f'[0]{vf}[p]'
  else:
    vf=(f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
        f"zoompan=z='{z0}+({z1}-{z0})*on/{fr}':x='iw*{cx}-iw/zoom/2':y='ih*{cy}-ih/zoom/2':d={fr}:s={W}x{H}:fps=30,{G}")
    ins=['-loop','1','-i',src]; fc=f'[0]{vf}[p]'
  if steam:
    ins+=['-ss','1','-t',str(ln),'-i','src/reuse/steam_mixkit_1960.mp4']
    fc+=(f";[1]crop=ih*9/16:ih,scale={W}:{H},format=gbrp,colorlevels=rimin=.3:gimin=.3:bimin=.3,colorchannelmixer=rr={steam}:gg={steam}:bb={steam}[s];"
         f"[p]format=gbrp[pp];[pp][s]blend=all_mode=screen,format=yuv420p[p]")
  ins+=['-i','cut/textdark.png']; n=ins.count('-i')-1
  fc+=f";[{n}]scale={W}:{H}[d];[p][d]overlay=0:0,trim=0:{ln}[v]"
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-t',str(ln),'-an','-c:v','libx264','-crf',Q,'-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
  print(k,src,flush=True)
