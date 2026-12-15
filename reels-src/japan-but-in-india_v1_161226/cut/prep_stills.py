# Usage: python3 cut/prep_stills.py [W] [keys...] -> build/seg_<k>.mp4 from cut/segments.json
# kind 'still': Flow Nano Banana still with slow push/drift (z0->z1, cx0->cx1, cy0->cy1), optional crash zoom at start (crash: seconds)
# kind 'clip' : video clip cut from st, cropped to 9:16 at zoom z
import subprocess,sys,json,os
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='23' if W<1000 else '17'
S=json.load(open('cut/segments.json')); only=sys.argv[2:]
GRADE="colorbalance=rs=.015:gs=.005:bs=-.02,eq=saturation=1.03:contrast=1.03"
for k,(a,b,sp) in S.items():
  if only and k not in only: continue
  ln=b-a+0.1; fr=int(round(ln*30)); out=f"{os.environ.get('OD','build')}/seg_{k}.mp4"
  if sp['kind']=='still':
    z0,z1=sp.get('z0',1.0),sp.get('z1',1.08); cx0,cx1=sp.get('cx0',.5),sp.get('cx1',sp.get('cx0',.5)); cy0,cy1=sp.get('cy0',.5),sp.get('cy1',sp.get('cy0',.5))
    cr=sp.get('crash',0); cz=sp.get('cz',1.7)
    p=f"(on/{fr})"; e=f"(1-pow(1-{p},2))"
    if cr:  # crash from cz to z0 in cr s (ease-out), then slow z0->z1
      cf=int(cr*30); zexpr=f"if(lt(on,{cf}),{cz}-({cz}-{z0})*(1-pow(1-on/{cf},3)),{z0}+({z1}-{z0})*(on-{cf})/{fr-cf})"
    else: zexpr=f"{z0}+({z1}-{z0})*{e}"
    xexpr=f"max(0,min(iw-iw/zoom,iw*({cx0}+({cx1}-{cx0})*{p})-iw/zoom/2))"; yexpr=f"max(0,min(ih-ih/zoom,ih*({cy0}+({cy1}-{cy0})*{p})-ih/zoom/2))"
    vf=f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},zoompan=z='{zexpr}':x='{xexpr}':y='{yexpr}':d={fr}:s={W}x{H}:fps=30,{GRADE}"
    cmd=['ffmpeg','-v','error','-y','-loop','1','-i',sp['src'],'-vf',vf,'-frames:v',str(fr)]
  else:
    z=sp.get('z',1.0); cx=sp.get('cx',.5); cy=sp.get('cy',.5); spd=sp.get('speed',1.0)
    vf=(f"setpts=PTS/{spd},fps=30,scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
        f"zoompan=z='{z}+{sp.get('zp',0.03)}*on/{fr}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))':d=1:s={W}x{H}:fps=30,{GRADE}")
    cmd=['ffmpeg','-v','error','-y','-ss',str(sp['st']),'-t',f'{ln*spd+0.3:.2f}','-i',sp['src'],'-vf',vf,'-t',f'{ln:.2f}']
  subprocess.run(cmd+['-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out],check=True); print(k,'ok',flush=True)
