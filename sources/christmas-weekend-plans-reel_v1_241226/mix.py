# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Yashraj) over ducked music, 29.5 s
import subprocess
T=29.5
V=[('hook',0.05),('gym',4.0),('party',8.9),('diet',14.5),('goa',19.8),('end',25.0)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P26-festive-flute-tabla-dholak-kalsstockmedia-pixabay463138.mp3',12),'B':('/home/user/xmas/music/mk926.mp3',31),'C':(TR+'P11-fast-happy-indian-tabla-flute-kalsstockmedia-pixabay231318.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({duck},0.22,0.7)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.8}:d=0.8[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
