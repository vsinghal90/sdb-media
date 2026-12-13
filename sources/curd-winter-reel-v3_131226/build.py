# Usage: python3 build.py [out] -> curd-wont-set-reel_v1_031226.html (preview with music picker beside the reel)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'curd-wont-set-reel_v1_031226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
SEGD=os.environ.get('SEGD','build')
h=open(os.path.join(H,os.environ.get('TPL','reel.template.html'))).read()
B=['hook1','hook2','why1','why2','three','fix1','starter','fix2','fix3','bulb','pay','end']
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d(SEGD+"/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in B if os.path.exists(os.path.join(H,SEGD+"/seg_%s.mp4"%k)))}
M=[('A','Dahi Jamao, lo-fi (original score)','our own lo-fi piano + vinyl score cut to this reel: a lone piano on the cold hook, a soft beat comes in, a low hit on each fix, drops out on "nobody tells you this", warm chord when the oven light comes on, piano only under the payoff'),
   ('B','A Very Happy Christmas (Mixkit, T74)','warm acoustic, cosy December feel; free licence, never used'),
   ('C','Chillax (Mixkit, T75)','relaxed, cosy groove; free licence, never used'),
   ('D','Night Sky Hip Hop (Mixkit, T76)','upbeat acoustic hip hop; free licence, never used')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d(os.environ.get('MIXD','build')+'/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h
open(OUT,'w').write(h);print(OUT,len(h))
