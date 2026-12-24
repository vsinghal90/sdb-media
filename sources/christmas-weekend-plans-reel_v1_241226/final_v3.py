# Usage: python3 final.py -> final/christmas-weekend-plans-reel_v3_241226.mp4 (1080x1920 30 fps, 29.5 s) + cover (hook frame)
import subprocess,json,os
S=[(k,v[0],v[1]) for k,v in json.load(open('cut/segments.json')).items()]
ins=[];fc=''
for j,(k,a,b) in enumerate(S):
  ins+=['-i',f'b1080/seg_{k}.mp4']; fc+=f'[{j}]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,setsar=1[s{j}];'
n=len(S)
fc+=''.join(f'[s{j}]' for j in range(n))+f'concat=n={n}:v=1:a=0[bg];[{n}]format=rgba[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p[v]'
os.makedirs('final',exist_ok=True); out='final/christmas-weekend-plans-reel_v3_241226.mp4'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-framerate','30','-i','ov/o_%04d.png','-i','build/mix-A.mp3','-filter_complex',fc,'-map','[v]','-map',f'{n+1}:a','-c:v','libx264','-crf','19','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','29.5','-movflags','+faststart',out],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.2','-i',out,'-frames:v','1','-q:v','2','final/christmas-weekend-plans-reel_v3_241226-cover.jpg'],check=True)
print(out)
