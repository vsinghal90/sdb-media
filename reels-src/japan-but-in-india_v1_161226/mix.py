# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Prakash) over ducked Pixabay music + hook whoosh, T s
import subprocess
T=36.0
V=[('hook',0.10),('bento',4.85),('tea',9.75),('omakase',14.75),('mott',23.65),('end',30.3)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P14-luminous-mandala-chrisdjyogi-pixabay421423.mp3',0),'B':(TR+'P17-indian-classical-ipsitaverse-pixabay386537.mp3',0),
     'C':(TR+'P26-festive-flute-tabla-dholak-kalsstockmedia-pixabay463138.mp3',0),'D':(TR+'P07-countryside-flute-tabla-birds-desifreemusic-pixabay359055.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])+['-i','build/whoosh.wav']
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  n=len(V)
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-20,volume='if({duck},0.2,0.75)':eval=frame,afade=t=in:d=0.05,afade=t=out:st={T-0.8}:d=0.8[m];{vf};[{n+1}]volume=0.6[w];"
      f"[m]{''.join(f'[v{j}]' for j in range(n))}[w]amix=inputs={n+2}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
