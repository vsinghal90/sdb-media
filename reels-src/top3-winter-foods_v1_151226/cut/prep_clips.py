# Usage: python3 cut/prep_clips.py [W] -> build/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# Every segment moves: Mixkit free-licence stock (182 bubbling water, 20031 + 8425 milk pours, 32101 real steam) and
# AI kitchen stills in the locked SDB kitchen look (src/ai, Z-Image Turbo) with slow push-ins + real Mixkit steam (32101) screened on.
# A real stock clip dropped in src/real/<k>.mp4 (with start in REAL) replaces that segment's AI still.
# One shared warm home-kitchen grade (owner rule 28 Nov) + soft top darkening behind text (cut/textdark.png).
import subprocess,sys,os,json
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
S=json.load(open('cut/segments.json'))
GRADE="colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02"
REAL=json.load(open('cut/real.json')) if os.path.exists('cut/real.json') else {}
def run(ins,fc,out,ln):
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-t',f'{ln:.2f}','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
only=sys.argv[2:] 
for k,(a,b,spec) in S.items():
  if only and k not in only: continue
  ln=b-a+0.1; out=f"{os.environ.get('OD','build')}/seg_{k}.mp4"
  if k in REAL: spec={'clip':REAL[k]['file'],'st':REAL[k]['st'],'cx':REAL[k].get('cx',0.5)}
  if 'clip' in spec:
    cx=spec.get('cx',0.5)
    crop=f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ih*9/16,iw*{cx}-ih*9/32))':0"
    sp=spec.get('speed',1.0)
    fc=f"[0]{crop},scale={W}:{H}:flags=lanczos,setpts=PTS/{sp},fps=30,{GRADE}[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]"
    run(['-ss',str(spec['st']),'-t',str(ln*sp+0.2),'-i',spec['clip'],'-i','cut/textdark.png'],fc,out,ln)
  else:
    z0,z1,fx,fy=spec['zoom']; fr=int(ln*30)
    v=(f"[0]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='{z0}+{z1-z0}*on/{fr}':"
       f"x='max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))':d={fr}:s={W}x{H}:fps=30,{GRADE}")
    st=spec.get('steam',0.3)
    fc=(v+"[p];"f"[1]crop=ih*9/16:ih:iw*0.4:0,scale={W}:{H},format=gbrp,colorlevels=rimin=.05:gimin=.05:bimin=.05,colorchannelmixer=rr={st}:gg={st}:bb={st}[s];"
        f"[p]format=gbrp[pp];[pp][s]blend=all_mode=screen,format=yuv420p[v0];[2]scale={W}:{H}[d];[v0][d]overlay=0:0[v]")
    run(['-loop','1','-i',spec['img'],'-ss',str(spec.get('sst',0.5)),'-t',str(ln),'-i','src/stock/32101.mp4','-i','cut/textdark.png'],fc,out,ln)
  print(k,'ok',flush=True)
