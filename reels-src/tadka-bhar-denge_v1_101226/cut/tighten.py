# python3 cut/tighten.py: chosen raw Gnani takes (narrator Yashraj, fixer uncle Avinash) -> voice/<k>.wav; shrink pauses, trim ends, atempo 1.1, -16 LUFS
import subprocess,re
PICK={'hook':'hook_yashraj','p1':'p1_yashraj','p2':'p2_yashraj','p3':'p3_yashraj','p4':'p4_yashraj','endn':'endn_yashraj','f1':'f1_avinash','f2':'f2_avinash','f3':'f3_avinash','f4':'f4_avinash','endu':'endu_avinash'}
CAP={'hook':0.28,'endu':0.35}
for k,r in PICK.items():
  f=f'voice/raw/{r}.mp3'
  o=subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=n=-40dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
  st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
  dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
  cap=CAP.get(k,0.18); keep=[]; cur=0.0
  for s,e in zip(st,en+[dur]*(len(st)-len(en))):
    if s<=0.01: cur=max(cur,e-0.03); continue
    if e>=dur-0.01: keep.append((cur,s+0.06)); cur=None; break
    if e-s>cap: keep.append((cur,s+cap/2)); cur=e-cap/2
  if cur is not None: keep.append((cur,dur))
  fc=''.join(f'[0]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}];' for i,(a,b) in enumerate(keep))
  fc+=''.join(f'[a{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1,atempo=1.1,loudnorm=I=-16:TP=-1.5,aresample=48000[o]'
  subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-filter_complex',fc,'-map','[o]',f'voice/{k}.wav'],check=True)
  print(k,round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav'])),2))
