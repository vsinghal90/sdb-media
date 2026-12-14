# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Prakash; Mummy = Gnani Lakshmi) over ducked Pixabay music + reveal whoosh/thud, T s
import subprocess
T=25.0
V=[('hook',0.15),('ready',3.55),('roll',7.85),('map',10.35),('tawa',13.2),('mom',15.1),('retry',20.3),('end',22.5)]
SFX=[('build/whoosh.wav',9.85),('build/thud.wav',10.05)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',0),'B':(TR+'P32-indian-morning-pixabay361383.mp3',0),
     'C':(TR+'P28-fast-fusion-tabla-flute-kalsstockmedia-pixabay282675.mp3',0),'D':(TR+'P26-festive-flute-tabla-dholak-kalsstockmedia-pixabay463138.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])+sum([['-i',p] for p,_ in SFX],[])
  allv=[(s,j+1) for j,(k,s) in enumerate(V)]+[(s,len(V)+1+j) for j,(p,s) in enumerate(SFX)]
  vf=';'.join(f'[{n}]adelay={int(s*1000)}|{int(s*1000)}[v{n}]' for s,n in allv)
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-20,volume='if({duck},0.2,0.75)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.6}:d=0.6[m];{vf};"
      f"[m]{''.join(f'[v{n}]' for s,n in allv)}amix=inputs={len(allv)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
