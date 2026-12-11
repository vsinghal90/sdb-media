# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Shivani + Lakshmi for mom) over ducked Pixabay music, T s
import subprocess
T=34.0
V=[('hook',0.05),('me',5.35),('bhaiya',8.55),('mom',12.3),('papa',14.2),('alone',16.7),('midnight',20.8),('picked',23.7),('roll',25.8),('end',29.7)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P09-sarangi-moon-turningpages-pixabay627833.mp3',3),'B':(TR+'P33-joyful-violin-indian-classical-composerabhishek-pixabay440426.mp3',1),
     'C':(TR+'P30-mumbai-monsoon-reverie-kissan4-pixabay567569.mp3',1),'D':(TR+'P16-sarod-flute-raga-bineleyas-pixabay149964.mp3',4)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-20,volume='if({duck},0.2,0.75)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.6}:d=0.6[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
