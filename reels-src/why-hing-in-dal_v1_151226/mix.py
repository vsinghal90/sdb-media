# Usage: python3 mix.py -> build/mix-<id>.mp3: voice (Gnani Vasudha) over music ducked to 0.14 under voice (owner: voice clearly above music), loudnorm -14
import subprocess,json
TL=json.load(open('cut/timeline.json')); T=TL.pop('_total'); V=list(TL.items())
TR='/mnt/project-files/music-library/trending/'
MUS={'A':(TR+'P16-sarod-flute-raga-bineleyas-pixabay149964.mp3',4),'B':(TR+'P13-dilli-ki-dhoop-kaazoom-pixabay636567.mp3',5),
     'C':(TR+'P07-countryside-flute-tabla-birds-desifreemusic-pixabay359055.mp3',0),'D':(TR+'P17-indian-classical-ipsitaverse-pixabay386537.mp3',0)}
GAIN={'A':1.6,'B':1.0,'C':0.9,'D':0.95}
duck='+'.join(f'between(t,{a-0.1:.2f},{b+0.15:.2f})' for k,(a,b) in V)
for i,(f,st) in MUS.items():
  ins=['-i',f]+sum([['-i',f'voice/{k}.wav'] for k,_ in V],[])
  vf=';'.join(f'[{j+1}]volume=1.25,adelay={int(a*1000)}|{int(a*1000)}[v{j}]' for j,(k,(a,b)) in enumerate(V))
  fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume={GAIN[i]},volume='if({duck},0.14,0.55)':eval=frame,afade=t=in:d=0.3,afade=t=out:st={T-0.8}:d=0.8[m];{vf};"
      f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
  subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
  print(i,'ok')
