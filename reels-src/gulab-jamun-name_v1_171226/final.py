# Usage: python3 final.py <overlay dir> -> final/gulab-jamun-name_v1-music'+M+'_171226.mp4 (1080x1920, 30 fps): 1080 segments cut to the timeline + text overlay + mix A
import subprocess,os,sys
OV=sys.argv[1]; M=sys.argv[2] if len(sys.argv)>2 else 'A'
S=[('hook1', 0, 1.5), ('hook2', 1.5, 3.4), ('where1', 3.4, 4.75), ('gul1', 4.75, 7.35), ('gul2', 7.35, 10.0), ('rose1', 10.0, 12.15), ('rose2', 12.15, 14.4), ('jamun1', 14.4, 15.75), ('jamun2', 15.75, 17.05), ('size1', 17.05, 19.05), ('size2', 19.05, 21.25), ('roots1', 21.25, 23.85), ('roots2', 23.85, 26.6), ('khoya1', 26.6, 28.95), ('khoya2', 28.95, 31.0), ('end1', 31.0, 35.5)]
ins=[];fc=''
for j,(k,a,b) in enumerate(S):
  ins+=['-i',f'b1080/seg_{k}.mp4']; fc+=f'[{j}]trim=0:{b-a:.3f},setpts=PTS-STARTPTS,fps=30,setsar=1[s{j}];'
n=len(S)
fc+=''.join(f'[s{j}]' for j in range(n))+f'concat=n={n}:v=1:a=0[bg];[{n}]format=rgba[ov];[bg][ov]overlay=0:0:format=auto,format=yuv420p[v]'
os.makedirs('final',exist_ok=True)
out=f'final/gulab-jamun-name_v1-music{M}_171226.mp4'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-framerate','30','-i',f'{OV}/o_%04d.png','-i',f'build/mix-{M}.mp3','-filter_complex',fc,'-map','[v]','-map',f'{n+1}:a','-c:v','libx264','-crf','18','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','35.5','-movflags','+faststart',out],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.0','-i',out,'-frames:v','1','-q:v','2','final/cover.jpg'],check=True)
print(out)
