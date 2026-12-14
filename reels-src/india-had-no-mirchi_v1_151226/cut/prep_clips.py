# Usage: python3 cut/prep_clips.py [W] [keys...] -> $OD/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# Past beats (ship -> British push, ~1600-1800s) get an old-film look: sepia + Mixkit 26656 film grain + vignette. Colour returns at "by the 1860s".
# Video clips: Pexels (free licence) aloo paratha clips, AI clip of our aloo paratha (Canva, from our photo). Stills: free Pexels India photos / AI stills with slow push-in or pan.
import subprocess,sys,os,json
OD=os.environ.get('OD','build'); os.makedirs(OD,exist_ok=True)
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
WARM="colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02"
OLD="colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.08:brightness=-0.03,vignette=PI/4.5"
SH=json.load(open('cut/shots.json'))
def grade(old): return OLD if old else WARM
def finish(fc,old,ins,ln,k):
  n=len([x for x in ins if x=='-i'])
  ins=ins+['-i','cut/textdark.png']
  di=n
  if old: fc+=";[v0]noise=alls=14:allf=t,format=yuv420p[v1]"
  else: fc+=";[v0]null[v1]"
  fc+=f";[{di}]scale={W}:{H}[d];[v1][d]overlay=0:0[v]"
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-t',str(ln+0.1),'-an','-c:v','libx264','-crf',Q,'-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'{OD}/seg_{k}.mp4'],check=True)
  print(k,'ok',flush=True)
only=sys.argv[2:]
for s in SH:
  k=s['k']; ln=s['b']-s['a']; old=s.get('old',False)
  if only and k not in only: continue
  if s['type']=='clip':
    st=s.get('st',0); cx=s.get('cx',0.5); sp=s.get('speed',1.0)
    crop=f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ih*9/16,iw*{cx}-ih*9/32))':0"
    z=s.get('zoom',1.0)
    fc=f"[0]setpts=PTS/{sp},{crop},scale={int(W*z)}:{int(H*z)}:flags=lanczos,crop={W}:{H},unsharp=5:5:0.6,fps=30,{grade(old)}[v0]"
    finish(fc,old,['-ss',str(st),'-t',str((ln+0.2)*sp),'-i',s['src']],ln,k)
  else:
    fr=int((ln+0.1)*30); mode=s.get('mode','zoom'); pr=s.get('p',[1.0,1.08,0.5,0.5])
    if mode=='zoom':
      z0,z1,fx,fy=pr
      v=(f"[0]scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='{z0}+{z1-z0}*on/{fr}':x='max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))':d={fr}:s={W}x{H}:fps=30")
    else:
      a,b=pr
      v=(f"[0]scale=-2:{int(H*1.05)},loop=loop=-1:size=1,fps=30,crop={W}:{H}:x='(iw-{W})*({a}+({b}-{a})*t/{ln+0.1})':y=(ih-{H})/2,trim=duration={ln+0.1},setpts=PTS-STARTPTS")
    v+=","+grade(old)
    ins=['-loop','1','-i',s['src']]
    if s.get('steam'):
      ins+=['-ss','2','-t',str(ln+0.1),'-i','src/steam_mixkit_1960.mp4']
      fc=(v+"[p];"f"[1]crop=ih*9/16:ih,scale={W}:{H},format=gbrp,colorlevels=rimin=.3:gimin=.3:bimin=.3,colorchannelmixer=rr=.3:gg=.3:bb=.3[s];[p]format=gbrp[pp];[pp][s]blend=all_mode=screen,format=yuv420p[v0]")
    else: fc=v+"[v0]"
    finish(fc,old,ins,ln,k)
