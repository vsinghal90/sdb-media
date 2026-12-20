# Usage: python3 mix.py -> build/mix-<id>.mp3: Gnani Harshad voice over ducked Pixabay music, T s
import subprocess
T=28.5
V=[('hook',0.15),('science',2.75),('one',5.95),('new',9.75),('two',12.95),('dull',16.75),('twist',20.55),('swap',24.05)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',2),'B':(TR+'P14-luminous-mandala-chrisdjyogi-pixabay421423.mp3',2),
     'C':(TR+'P32-indian-morning-pixabay361383.mp3',1),'D':(TR+'P28-fast-fusion-tabla-flute-kalsstockmedia-pixabay282675.mp3',2)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-20,volume='if({duck},0.22,0.75)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.8}:d=0.8[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
