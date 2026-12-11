# Usage: python3 build.py [out] -> last-roti-pov-reel_v1_111226.html (preview with music picker)
import base64,json,os,sys
H=os.path.dirname(os.path.abspath(__file__))
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(H,'last-roti-pov-reel_v1_111226.html')
d=lambda f,m:'data:%s;base64,'%m+base64.b64encode(open(os.path.join(H,f),'rb').read()).decode()
h=open(os.path.join(H,'reel.template.html')).read()
S=json.load(open(os.path.join(H,'cut/segments.json')))
rep={'VIDS':''.join(f'<video id="v_{k}" class="vid" muted playsinline preload="auto" src="{d("build/seg_%s.mp4"%k,"video/mp4")}"></video>' for k in S)}
rep['SEGS']=json.dumps({k:[v[0],v[1]] for k,v in S.items()})
rep['TOTAL']='34.0'
rep['NOTE']=("Light POV reel for Sat 12 Dec, 11:00 IST, from your saved reel \"Nobody sees us\". Hook from the plan (83). The last roti in the steel dabba tells the story (voice Gnani Shivani, Mom's line Gnani Lakshmi): "
 "everyone wants the garam one, it sits alone after dinner, then at midnight it becomes the ghee-cheeni roll hero. Ends on LAST ROTI so the replay loops into the hook. "
 "Clips: 4 Google Flow clips + 3 AI kitchen stills (all AI, so AI label ON) + 1 Pexels roti-on-flame clip. All Indian people, same home-kitchen look. No logo, no end card, no dish of ours.")
M=[('A','Sarangi Moon (Pixabay, Turning_Pages)','sarangi and sitar on a gentle groove: sad-funny, fits a roti feeling left out, then lifts. My top pick. Free Pixabay licence, no Content ID'),
   ('B','Joyful Violin, Indian Classical (Pixabay, composerabhishek)','emotional violin that turns uplifting: more filmi drama for the roti. Free Pixabay licence, no Content ID'),
   ('C','Mumbai Monsoon Reverie (Pixabay, kissan4)','warm sitar, tabla and flute, cosy home feel. Free Pixabay licence, no Content ID'),
   ('D','Sarod and Flute Raga (Pixabay, bineleyas)','sarod and bansuri raga, calm and soulful. Free Pixabay licence, no Content ID')]
rep['MUS']=json.dumps([{'id':i,'name':n,'note':t,'src':d('build/mix-%s.mp3'%i,'audio/mpeg')} for i,n,t in M])
rep['PLAYFAIR']=d('build/playfair-700-latin.woff2','font/woff2')
for k,v in rep.items(): h=h.replace('{{%s}}'%k,v)
assert '{{' not in h.replace('${','')
open(OUT,'w').write(h);print(OUT,len(h))
