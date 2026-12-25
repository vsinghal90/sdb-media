# mix.py: voices (Gnani Shivani narrator, Lakshmi mummy) over ducked Pixabay P32 Indian Morning + whoosh/thud on the NAKSHA reveal -> mix.mp3
import json,subprocess
J=json.load(open('timeline.json')); T=J['T']; TL=J['TL']
MUS='/mnt/project-files/music-library/trending/P32-indian-morning-pixabay361383.mp3'
ma=[x for x in TL if x[0]=='map'][0][1]
SFX=[('whoosh.wav',ma+1.35),('thud.wav',ma+1.55)]
duck='+'.join(f'between(t,{a-0.1:.2f},{b+0.15:.2f})' for k,a,b in TL)
ins=['-i',MUS]+sum([['-i',f'v_{k}.wav'] for k,a,b in TL],[])+sum([['-i',p] for p,_ in SFX],[])
allv=[(a,j+1) for j,(k,a,b) in enumerate(TL)]+[(s,len(TL)+1+j) for j,(p,s) in enumerate(SFX)]
vf=';'.join(f'[{n}]aformat=channel_layouts=stereo,adelay={int(s*1000)}|{int(s*1000)}[v{n}]' for s,n in allv)
fc=(f"[0]atrim=0:{T},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo,loudnorm=I=-20,volume='if({duck},0.22,0.8)':eval=frame,afade=t=in:d=0.1,afade=t=out:st={T-1.0}:d=1.0[m];{vf};"
    f"[m]{''.join(f'[v{n}]' for s,n in allv)}amix=inputs={len(allv)+1}:normalize=0,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ac','2','-b:a','192k','mix.mp3'],check=True); print('ok',T)
