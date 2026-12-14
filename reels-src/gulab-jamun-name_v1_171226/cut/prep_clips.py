# Usage: python3 cut/prep_clips.py [W] [keys...] -> build/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# Gulab jamun name reel: ChatGPT stills (SDB profile, locked home-kitchen look) with slow push-ins + Mixkit rose clips (38386, 40294).
# "sepia":1 = old-world tone for the history beat. One warm home-kitchen grade + soft top darkening behind text (textdark.png).
import subprocess,sys,os,json
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
S=json.load(open('cut/segments.json'))
G0="colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02"
SEP=",eq=saturation=0.5:contrast=1.06:brightness=-0.03,colorbalance=rs=.08:gs=.03:bs=-.08:rm=.06:bm=-.06,vignette=PI/3.0"
def run(ins,fc,out,ln):
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-t',f'{ln:.2f}','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
only=sys.argv[2:]
for k,(a,b,spec) in S.items():
  if only and k not in only: continue
  ln=b-a+0.1; out=f"{os.environ.get('OD','build')}/seg_{k}.mp4"
  if 'clip' in spec:
    cx=spec.get('cx',0.5)
    crop=f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ih*9/16,iw*{cx}-ih*9/32))':0"
    fc=f"[0]{crop},scale={W}:{H}:flags=lanczos,fps=30,{G0},eq=brightness=-0.03[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]"
    run(['-ss',str(spec['st']),'-t',str(ln+0.2),'-i',spec['clip'],'-i',spec.get('dark','textdark.png')],fc,out,ln)
  else:
    g=G0+(SEP if spec.get('sepia') else ',vignette=PI/4.5')
    z0,z1,fx,fy=spec['zoom']; fr=int(ln*30)
    v=(f"[0]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='{z0}+{z1-z0}*on/{fr}':"
       f"x='max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))':d={fr}:s={W}x{H}:fps=30,{g}[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]")
    run(['-loop','1','-i',spec['img'],'-i','textdark.png'],v,out,ln)
  print(k,'ok',flush=True)
