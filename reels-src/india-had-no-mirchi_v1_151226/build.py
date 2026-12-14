# Usage: VER=v1 NOTE="..." SEGD=build/seg python3 build.py out.html -> preview with music picker (India had no mirchi)
import base64,json,os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1]
SEG=os.environ.get('SEGD','build/seg')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
SH=json.load(open(os.path.join(H,'cut/shots.json')))
os.makedirs(os.path.join(H,'build/poster'),exist_ok=True)
for s in SH: subprocess.run(['ffmpeg','-v','error','-y','-ss','0.05','-i',f'{SEG}/seg_{s["k"]}.mp4','-frames:v','1','-vf','scale=360:-2','-q:v','6',f'build/poster/{s["k"]}.jpg'],check=True,cwd=H)
rep={'VIDS':''.join(f'<video id="v_{s["k"]}" class="vid" muted playsinline preload="auto" poster="{d("build/poster/%s.jpg"%s["k"],"image/jpeg")}" src="{d(f"{SEG}/seg_%s.mp4"%s["k"],"video/mp4")}"></video>' for s in SH)}
rep['SEGS']=json.dumps({s['k']:[s['a'],s['b']] for s in SH})
rep['TOTAL']='34.0'
M=[('A','Sarod and flute raga (Pixabay P16)','real sarod and bansuri raga, calm, old-world feel for the history; never used; no Content ID'),
   ('B','Dilli ki Dhoop (Pixabay P13)','sitar and tabla lo-fi, easy and modern; never used; no Content ID'),
   ('C','Flute and tabla new tune (Pixabay P15)','bansuri, tabla and sitar, joyful; never used; no Content ID'),
   ('D','Indian classical (Pixabay P17)','sitar, flute, tabla and strings, more energetic; never used; no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mixc-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
rep['VER']=os.environ.get('VER','v1'); rep['NOTE']=os.environ.get('NOTE','')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
