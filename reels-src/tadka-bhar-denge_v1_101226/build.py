# Usage: python3 build.py [out] -> tadka-bhar-denge-reel_v1_101226.html (preview with music picker beside the reel)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'tadka-bhar-denge-reel_v1_101226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
B=['hook','p1','f1','tadka','p2','f2','ghee','p4','f4','thali','end']
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d("build/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in B)}
M=[('A','Indian Flute and Tabla New Tune (Pixabay P15)','bansuri, tabla, sitar, joyful; Pixabay licence, no Content ID'),
   ('B','Harmonium Bollywood (Pixabay P06)','energetic live-band harmonium, filmi; Pixabay licence, no Content ID'),
   ('C','Indian Morning (Pixabay P32)','playful flute and percussion; Pixabay licence, no Content ID'),
   ('D','Fast Indian Fusion (Pixabay P28)','sitar, flute, cheerful tabla; Pixabay licence, no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
