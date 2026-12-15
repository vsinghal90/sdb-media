# Usage: python3 cut/prep_clips.py [W] [keys...] -> build/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# AI clips in the locked SDB kitchen look: src/ai/boil.mp4 (Gemini Veo, Vaibhav's profile), flow1_ginger.mp4 + flow2_milk.mp4 (Google Flow).
# Each segment = a crop window (z = zoom >= 1.06 so the small corner AI sparkle mark is cropped out, cx/cy = centre), optional speed and slow push-in (zp).
# One shared warm home-kitchen grade (owner rule 28 Nov) + soft top darkening behind text (cut/textdark.png).
import subprocess,sys,os,json
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
S=json.load(open('cut/segments.json'))
GRADE="colorbalance=rs=.02:gs=.01:bs=-.03,eq=saturation=1.04:contrast=1.03"
only=sys.argv[2:]
for k,(a,b,sp) in S.items():
  if only and k not in only: continue
  ln=b-a+0.1; out=f"{os.environ.get('OD','build')}/seg_{k}.mp4"
  z=max(sp.get('zmin',1.18),sp.get('z',1.18)); cx=sp.get('cx',0.5); cy=min(sp.get('cy',0.45),0.87-0.5/z) # cy clamp keeps the AI sparkle (bottom-right corner) out of frame
  spd=sp.get('speed',1.0); zp=sp.get('zp',0.04); fr=int(ln*30)
  if 'img' in sp:  # still with a slow push/pull (Ken Burns) until a Wan clip replaces it
    z0,z1=sp['z0'],sp['z1']; cx,cy=sp.get('cx',.5),sp.get('cy',.5)
    zp=f"zoompan=z='{z0}+({z1}-{z0})*on/{fr}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))':d={fr+3}:s={W}x{H}:fps=30"
    fc=f"[0]{'gblur=sigma=1.6,' if sp.get('blur') else ''}scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},{zp},{GRADE}[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',sp['img'],'-i','cut/textdark.png','-filter_complex',fc,'-map','[v]','-t',f'{ln:.2f}','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
    print(k,'img ok',flush=True); continue
  # upscale 2x, then animated crop via zoompan-like crop expressions
  pre=(f"crop=ih*9/16:ih:iw*{sp['lx']}-ih*9/32:0," if 'lx' in sp else '') # lx = centre x for landscape sources (cut 9:16 first)
  crop=(pre+f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
        f"zoompan=z='{z}+{zp}*on/{fr}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))':d=1:s={W}x{H}:fps=30")
  fc=f"[0]setpts=PTS/{spd},fps=30,{crop},{GRADE}[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sp['st']),'-t',f'{ln*spd+0.3:.2f}','-i',sp['clip'],'-i','cut/textdark.png','-filter_complex',fc,'-map','[v]','-t',f'{ln:.2f}','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True)
  print(k,'ok',flush=True)
