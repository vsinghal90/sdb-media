# Usage: python3 final_mirchi.py <overlay_dir> -> final/india-had-no-mirchi_v1_151226.mp4 (1080x1920 30fps, music A P16)
import subprocess,os,sys,json
OV=sys.argv[1]
S=[(s['k'],s['a'],s['b']) for s in json.load(open('cut/shots.json'))]
ins=[];fc=''
for j,(k,a,b) in enumerate(S):
  ins+=['-i',f'b1080/seg_{k}.mp4']; fc+=f'[{j}]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,setsar=1[s{j}];'
n=len(S)
fc+=''.join(f'[s{j}]' for j in range(n))+f'concat=n={n}:v=1:a=0[bg];[{n}]format=rgba[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p[v]'
os.makedirs('final',exist_ok=True)
out='final/india-had-no-mirchi_v1_151226.mp4'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-framerate','30','-i',f'{OV}/o_%04d.png','-i','build/mixc-A.mp3','-filter_complex',fc,'-map','[v]','-map',f'{n+1}:a','-c:v','libx264','-crf','18','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','34.0','-movflags','+faststart',out],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','0.5','-i',out,'-frames:v','1','-q:v','2','final/india-had-no-mirchi_v1_151226_cover.jpg'],check=True)
print(out)
