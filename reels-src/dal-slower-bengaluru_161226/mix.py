# Usage: python3 mix.py -> build/mix-<id>.mp3 (33.6 s): Pixabay track + Shivani voice; voice ~14 dB over music (owner 3 Dec: never buried)
import subprocess,os
T=33.6
V=[('hook',0.05),('up',3.5),('air',6.8),('boil',9.5),('slow',12.95),('leh',17.15),('water',20.4),('fix',25.05),('end',29.3)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
MUS={'A':('music/P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',29.0),
     'B':('music/P13-dilli-ki-dhoop-kaazoom-pixabay636567.mp3',2.6),
     'C':('music/P16-sarod-flute-raga-bineleyas-pixabay149964.mp3',4.0),
     'D':('music/P07-countryside-flute-tabla-birds-desifreemusic-pixabay359055.mp3',0.0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.12:.2f})' for k,s in V)
os.makedirs('build',exist_ok=True)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]volume=1.25,adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({duck},0.14,0.5)':eval=frame,afade=t=in:d=0.15,afade=t=out:st={T-0.8}:d=0.8[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
