# Usage: VER=v1 NOTE="..." python3 build.py <out.html> -> preview with music picker beside the reel (segments from build/seg_<k>.mp4)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
SEGD=os.environ.get('SEGD','build'); S=json.load(open(os.path.join(H,'cut/segments.json')))
h=open(os.path.join(H,'cut/reel.template.html')).read()
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d(SEGD+"/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in S if os.path.exists(os.path.join(H,SEGD+"/seg_%s.mp4"%k)))}
M=[('A','Flute and Tabla New Tune (Pixabay P15, kalsstockmedia)','bansuri + tabla + sitar, bright and curious; real instruments, no Content ID'),
   ('B','Dilli ki Dhoop (Pixabay P13, kaazoom)','sitar-tabla lo-fi ~80 BPM, calm explainer feel; no Content ID'),
   ('C','Indian Sarod and Flute Raga (Pixabay P16, bineleyas)','sarod + bansuri + soft tabla, warm and thoughtful; no Content ID'),
   ('D','Countryside Vibe, flute + tabla + birds (Pixabay P07, DesiFreeMusic)','gentle morning folk, light and homely; no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('cut/playfair-700-latin.woff2','font/woff2'); rep['SEGS']=json.dumps(S)
rep['VER']=os.environ.get('VER','v1'); rep['NOTE']=os.environ.get('NOTE','')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
