# Usage: python3 build.py [out] -> why-hing-in-dal-reel_v1_151226.html (preview with music picker beside the reel)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'why-hing-in-dal-reel_v1_151226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
S=json.load(open(os.path.join(H,'cut/segments.json')))
TOT=json.load(open(os.path.join(H,'cut/timeline.json')))['_total']
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d("build/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in S)}
rep['SEGS']=json.dumps({k:[v[0],v[1]] for k,v in S.items()})
rep['TOTAL']=str(TOT)
rep['NOTE']=os.environ.get('NOTE',"Explainer for Fri 18 Dec, 19:00 IST. Hinglish voice (Gnani Vasudha), Roman Hinglish key words on screen, ends on the hook's own words so the replay loops. No logo, no end card, no dish of ours.")
M=[('A','Indian Sarod & Flute Enchanting Raga (Pixabay, bineleyas)','sarod, bansuri and tabla: a raga feel that suits a story about where hing comes from; free Pixabay licence, no Content ID'),
   ('B','Dilli ki Dhoop (Pixabay, kaazoom)','sitar and tabla lo-fi, calm and warm, sits low under the voice; free Pixabay licence, no Content ID'),
   ('C','Traditional Countryside Vibe (Pixabay, DesiFreeMusic)','flute, tabla and morning birds: a farm and mandi feel; free Pixabay licence, no Content ID'),
   ('D','Indian_classical (Pixabay, ipsitaverse)','sitar, flute, tabla and strings, the most energetic pick; free Pixabay licence, no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h.replace('${','')
open(OUT,'w').write(h);print(OUT,len(h))
