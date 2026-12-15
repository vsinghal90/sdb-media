# Usage: python3 final.py [mix letter] -> final/last-roti-pov_v1-music<L>_111226.mp4 (1080x1920 30fps) + cover (hook frame)
import subprocess,os,sys,json
L=sys.argv[1] if len(sys.argv)>1 else 'A'
S=[(k,v[0],v[1]) for k,v in json.load(open('cut/segments.json')).items()]
ins=[];fc=''
for j,(k,a,b) in enumerate(S):
  ins+=['-i',f'b1080/seg_{k}.mp4']; fc+=f'[{j}]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,setsar=1[s{j}];'
n=len(S)
fc+=''.join(f'[s{j}]' for j in range(n))+f'concat=n={n}:v=1:a=0[bg];[{n}]format=rgba[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p[v]'
os.makedirs('final',exist_ok=True); out=f'final/last-roti-pov_v2d-music{L}_121226.mp4'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-framerate','30','-i','ov/o_%04d.png','-i',f'build/mix-{L}2.mp3','-filter_complex',fc,'-map','[v]','-map',f'{n+1}:a','-c:v','libx264','-crf','18','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','34.0','-movflags','+faststart',out],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.2','-i',out,'-frames:v','1','-q:v','2',out.replace('.mp4','_cover.jpg')],check=True)
print(out)
