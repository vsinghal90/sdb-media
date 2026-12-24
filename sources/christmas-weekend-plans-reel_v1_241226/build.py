# Usage: python3 build.py [out] -> christmas-weekend-plans-reel_v1_241226.html (preview with music picker)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'christmas-weekend-plans-reel_v1_241226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
SEGD=os.environ.get('SEGD','build')
h=open(os.path.join(H,'reel.template.html')).read()
S=json.load(open(os.path.join(H,'cut/segments.json')))
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d(SEGD+"/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in S),
     'SEGS':json.dumps({k:[v[0],v[1]] for k,v in S.items()})}
M=[('A','Festive flute, tabla & dholak (Pixabay P26)','upbeat, celebratory, real instruments (listen check 8/10); my pick: playful long-weekend energy'),
   ('B','Christmas Away from Home (Mixkit 926)','warm bansuri + tabla + guitar (9/10), softer and cosier'),
   ('C','Fast and Happy Indian (Pixabay P11)','bouncy bansuri and tabla, fastest of the three')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
