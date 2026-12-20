# Usage: python3 build.py [out] -> friends-tiffin-reel_v1_151226.html (preview with music picker)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'friends-tiffin-reel_v1_151226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
S=json.load(open(os.path.join(H,'cut/segments.json')))
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d("build/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in S)}
rep['SEGS']=json.dumps({k:[v[0],v[1]] for k,v in S.items()})
rep['TOTAL']='28.5'
rep['NOTE']=("Light reel for Sun 20 Dec, 11:00 IST, adapted from your saved reel \"Stop staring at someone else's burger\". "
 "She stares at her colleague's rajma chawal; the narrator (Gnani Harshad) gives two real reasons a friend's tiffin tastes better "
 "(your brain tires of a taste you eat daily; your nose gets used to your own food's smell since morning); twist: he's staring at hers too, so they swap. "
 "Ends on FRIEND'S TIFFIN so the replay loops into the hook. Clips: 2 Gemini Veo clips (office, morning kitchen) + 2 Flow stills with camera moves; all AI, so AI label ON. "
 "Indian people and settings, no logo, no order line, no dish of ours.")
M=[('A','Flute and Tabla New Tune (Pixabay, kalsstockmedia)','bansuri, tabla and sitar, joyful ~90 BPM: playful office-comedy feel. My top pick. Free Pixabay licence, no Content ID'),
   ('B','Luminous Mandala (Pixabay, ChrisDjYogi)','raga groove with playful tabla and soft hums. Free Pixabay licence, no Content ID'),
   ('C','Indian Morning (Pixabay)','flute and light percussion, playful ~96 BPM. Free Pixabay licence, no Content ID'),
   ('D','Fast Indian Fusion (Pixabay, kalsstockmedia)','sitar, flute and tabla, cheerful ~110 BPM. Free Pixabay licence, no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h.replace('${','')
open(OUT,'w').write(h);print(OUT,len(h))
