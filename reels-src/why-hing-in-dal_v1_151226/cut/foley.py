# Usage: python3 cut/foley.py -> /tmp/chai/foley.wav: each segment's own clip sound (Veo/Flow boil bubbles, splash, pour), cut to the same timeline as the picture
import json,subprocess,os
S=json.load(open('cut/segments.json'))
ins=[];fc=''
for j,(k,(a,b,sp)) in enumerate(S.items()):
  spd=sp.get('speed',1.0); ln=b-a
  ins+=['-ss',str(sp.get('fol_st',sp['st'])),'-t',f'{ln*spd+0.2:.2f}','-i',sp.get('fol_clip',sp['clip'])]  # fol_clip: silent AI clips (Wan) borrow another clip's sound
  fc+=f"[{j}]aformat=channel_layouts=stereo:sample_rates=48000,atempo={max(0.5,spd)},atrim=0:{ln:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={ln-0.05:.3f}:d=0.05[a{j}];"
n=len(S)
fc+=''.join(f'[a{j}]' for j in range(n))+f'concat=n={n}:v=0:a=1,highpass=f=120,loudnorm=I=-30:TP=-8[o]'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-ar','48000',os.environ.get('FOL','/tmp/chai/foley.wav')],check=True)
print('ok')
