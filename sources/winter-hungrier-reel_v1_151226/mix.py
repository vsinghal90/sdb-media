# Usage: python3 mix.py [ids] -> build/mix-<id>.mp3 (43.0 s; voice Gnani Harshad, music ducked under every line, near-silent under the payoff "tip")
import subprocess,sys
T=43.0
V=[('hook',0.05),('r1_v2',3.9),('r1b',9.25),('r2',12.1),('r2b',16.05),('r3',21.3),('r3b',27.15),('tip',30.35),('tip2',35.9),('end',38.55)]
DUR={k:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/v1/{k}.wav'])) for k,_ in V}
TR='/mnt/project-files/music-library/trending/'
# (file, start offset in track)
MUS={'A':(TR+'P13-dilli-ki-dhoop-kaazoom-pixabay636567.mp3',0),'B':(TR+'P15-flute-tabla-new-tune-kalsstockmedia-pixabay277266.mp3',0),
     'C':(TR+'P16-sarod-flute-raga-bineleyas-pixabay149964.mp3',0),'D':(TR+'P08-santoor-sunrise-turningpages-pixabay627837.mp3',0)}
duck='+'.join(f'between(t,{s-0.1:.2f},{s+DUR[k]+0.15:.2f})' for k,s in V if k!='tip')
pay=f'between(t,{30.25:.2f},{30.35+DUR["tip"]+0.1:.2f})'
if __name__=='__main__':
  for k,s in V: print(k,s,round(s+DUR[k],2))
  for i,(f,st) in MUS.items():
    if len(sys.argv)>1 and i not in sys.argv[1:]: continue
    ins=['-i',f]+sum([['-i',f'voice/v1/{k}.wav'] for k,_ in V],[])
    vf=';'.join(f'[{j+1}]adelay={int(s*1000)}|{int(s*1000)}[v{j}]' for j,(k,s) in enumerate(V))
    fc=(f"[0]atrim={st}:{st+T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,volume='if({pay},0.12,if({duck},0.3,0.8))':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-0.8}:d=0.8[m];{vf};"
        f"[m]{''.join(f'[v{j}]' for j in range(len(V)))}amix=inputs={len(V)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','160k',f'build/mix-{i}.mp3'],check=True)
    print(i,'ok')
