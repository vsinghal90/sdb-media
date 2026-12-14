# Usage: python3 build.py [out] -> gulab-jamun-name-reel_v1_151226.html (preview with music picker beside the reel)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'gulab-jamun-name-reel_v1_151226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
import json
B=list(json.load(open(os.path.join(H,'cut/segments.json'))).keys())
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d("build/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in B)}
M=[('A','Sarod & Flute Raga (Pixabay, P16)','sarod, bansuri and tabla; real instruments (listen check 9/10), Pixabay licence, no Content ID. My pick: old-world Persian-Mughal feel for a name story'),
   ('B','Indian Classical (Pixabay, P17)','sitar, flute, tabla and strings, more energy; real instruments, no Content ID'),
   ('C','Dilli ki Dhoop (Pixabay, P13)','sitar and tabla lo-fi, relaxed ~80 BPM; no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
