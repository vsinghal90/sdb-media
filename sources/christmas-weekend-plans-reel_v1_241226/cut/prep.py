# Usage: python3 cut/prep.py [W] -> build/seg_<k>.mp4 (W x W*16/9, muted, 30 fps): crop 9:16, mark removed (Gemini sparkle / Flow "Veo"), warm grade, soft top darkening for text
import subprocess,sys,json,os
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
OD=os.environ.get('OD','build'); os.makedirs(OD,exist_ok=True)
S=json.load(open('cut/segments.json'))
GR="colorbalance=rs=.02:bs=-.02,eq=saturation=1.04:contrast=1.03"
for k,(a,b,sp) in S.items():
  ln=b-a+0.15
  w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',sp['clip']]).decode().split(','))
  pre=''
  if sp.get('wm')=='g': pre=f"delogo=x={int(565*w/720)}:y={int(1125*w/720)}:w={int(75*w/720)}:h={int(75*w/720)},"
  if sp.get('wm')=='f': pre=f"delogo=x={int(985*w/1080)}:y={int(1850*w/1080)}:w={int(85*w/1080)}:h={int(55*w/1080)},"
  crop=sp.get('crop') or "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)'"
  fc=f"[0]{pre}{crop},scale={W}:{H}:flags=lanczos,fps=30,{GR},setsar=1[v0];[1]scale={W}:{H}[d];[v0][d]overlay=0:0[v]"
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sp['st']),'-t',f'{ln+0.2:.2f}','-i',sp['clip'],'-i','cut/textdark.png','-filter_complex',fc,'-map','[v]','-t',f'{ln:.2f}','-an','-c:v','libx264','-crf',Q,'-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f'{OD}/seg_{k}.mp4'],check=True)
  print(k,'ok',flush=True)
