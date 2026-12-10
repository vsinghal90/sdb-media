# Usage: python3 mix.py -> build/mix-<id>.mp3: narrator (Gnani Yashraj) + fixer uncle (Gnani Avinash) over ducked Pixabay music, 22.1 s tadka bhar denge reel. Voice ~14 dB over music (0.14 under voice).
import subprocess
T=22.1
V=[('hook',0.08),('p1',4.35),('f1',5.7),('p2',8.65),('f2',9.95),('p4',12.05),('f4',13.85),('endu',17.2),('endn',19.45)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
L='/mnt/project-files/music-library/trending/'
MUS={'A':(L+'P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',6),'B':(L+'P06-harmonium-bollywood-saseendran-pixabay377575.mp3',2),'C':(L+'P32-indian-morning-pixabay361383.mp3',4),'D':(L+'P28-fast-fusion-tabla-flute-kalsstockmedia-pixabay282675.mp3',8)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)},volume=1.25[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({duck},0.14,0.55)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.7}:d=0.7[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
