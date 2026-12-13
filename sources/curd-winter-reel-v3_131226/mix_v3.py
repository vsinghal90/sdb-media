# Usage: python3 mix_v3.py -> build/v3/mix-<id>.mp3 (v3 13 Dec: new "three ways" line, clearer why line), 40.4 s
import subprocess
T=40.4
V=[('hook',0.05),('why',4.15),('three',8.7),('fix1',11.55),('starter',16.95),('fix2',19.9),('fix3',24.4),('bulb',29.8),('pay',33.2),('end',36.75)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])) for k,_ in V}
for k,s in V: print(k,s,round(s+DUR[k],2))
TR='/mnt/project-files/music-library/trending/'
MUS={'A':('music/A-48b-dahi-jamao-lofi_v3.wav',0),'B':(TR+'T74-a-very-happy-christmas-mixkit.mp3',0),'C':(TR+'T75-chillax-mixkit.mp3',0),'D':(TR+'T76-night-sky-hip-hop-mixkit.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V if k!='pay')
pay=f'between(t,{33.1:.2f},{33.2+DUR["pay"]+0.1:.2f})'
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({pay},0.1,if({duck},0.3,0.8))':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.6}:d=0.6[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/v3/mix-{i}.mp3'],check=True)
  print(i,'ok')
