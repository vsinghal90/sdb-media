# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Avinash, tightened) over ducked music, 35.6 s
import subprocess
T=29.5
V=[('hook',0.1),('n3',3.05),('w3',5.75),('n2',10.05),('w2',12.45),('n1',16.35),('w1',19.95),('end',25.0)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',0),'B':(TR+'P07-countryside-flute-tabla-birds-desifreemusic-pixabay359055.mp3',4),'C':(TR+'P17-indian-classical-ipsitaverse-pixabay386537.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({duck},0.16,0.6)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.6}:d=0.6[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
