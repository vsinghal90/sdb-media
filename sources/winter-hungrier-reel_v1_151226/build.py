# Usage: SEGD=build/v1 python3 build.py <out.html> -> preview page with the music picker beside the reel
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'winter-hungrier-reel_v1.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
SEGD=os.environ.get('SEGD','build/v1')
h=open(os.path.join(H,'reel.template.html')).read()
B=['hook1','hook2','r1a','r1c','r1b','r2','r2a','r2c','r3a','r3c','r3b','tip1','tips','tip2','end']
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d(SEGD+"/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in B if os.path.exists(os.path.join(H,SEGD+"/seg_%s.mp4"%k)))}
M=[('A','Dilli ki Dhoop, kaazoom (Pixabay P13)','sitar and tabla lo-fi about 80 BPM; the title means Delhi winter sun; never used'),
   ('B','Flute and Tabla New Tune, kalsstockmedia (Pixabay P15)','bansuri, tabla and sitar, joyful about 90 BPM; never used'),
   ('C','Sarod and Flute Raga, bineleyas (Pixabay P16)','sarod, bansuri and tabla, warm and curious; never used'),
   ('D','Santoor Sunrise, Turning_Pages (Pixabay P08)','santoor and sitar, calm sunny morning; never used')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
