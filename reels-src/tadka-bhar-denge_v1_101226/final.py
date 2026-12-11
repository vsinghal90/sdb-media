# Usage: python3 final.py <overlay_dir> <music id> -> final/tadka-bhar-denge_v1-music<id>_111226.mp4 (1080x1920, 30 fps): 1080 segments + text overlay + mix
import subprocess,os,sys
OV,M=sys.argv[1],sys.argv[2]
S=[('hook',0,4.3),('p1',4.3,5.6),('f1',5.6,7.0),('tadka',7.0,8.6),('p2',8.6,9.9),('f2',9.9,10.9),('ghee',10.9,12.0),('p4',12.0,13.8),('f4',13.8,15.1),('thali',15.1,17.1),('end',17.1,22.1)]
ins=[];fc=''
for j,(k,a,b) in enumerate(S):
  ins+=['-i',f'b1080/seg_{k}.mp4']; fc+=f'[{j}]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,setsar=1[s{j}];'
n=len(S)
fc+=''.join(f'[s{j}]' for j in range(n))+f'concat=n={n}:v=1:a=0[bg];[{n}]format=rgba[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p[v]'
os.makedirs('final',exist_ok=True)
out=f'final/tadka-bhar-denge_v1-music{M}_111226.mp4'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-framerate','30','-i',f'{OV}/o_%04d.png','-i',f'build/mix-{M}.mp3','-filter_complex',fc,'-map','[v]','-map',f'{n+1}:a','-c:v','libx264','-crf','19','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','22.1','-movflags','+faststart',out],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.2','-i',out,'-frames:v','1','-q:v','2','final/cover.jpg'],check=True)
print(out)
