# compose.py: burn centred brand text (Playfair 700, brown outline) over base.mp4 -> textvid.mp4
import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/root/roti'; W,H=1080,1920; FPS=30
J=json.load(open(f'{R}/build/timeline.json')); TL={k:(a,b) for k,a,b in J['TL']}; T=J['T']
FONT=f'{R}/playfair700.ttf'
INK=(255,248,240); RED=(234,67,53); GRN=(127,216,150); BRN=(78,52,46)
def line(parts,size,stroke):
  # parts: [(text,colour)] on one line -> RGBA image
  f=ImageFont.truetype(FONT,size); sp=f.getlength(' ')
  ws=[f.getlength(t) for t,_ in parts]; w=int(sum(ws)+sp*(len(parts)-1)+stroke*2+8); h=int(size*1.3+stroke*2)
  im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); x=stroke+4
  for (t,c),wd in zip(parts,ws):
    d.text((x+2,stroke+4),t,font=f,fill=(0,0,0,150),stroke_width=stroke,stroke_fill=(0,0,0,150))
    d.text((x,stroke),t,font=f,fill=c,stroke_width=stroke,stroke_fill=BRN); x+=wd+sp
  return im
def P(s,c=INK): return [(w,c) for w in s.split()] if c else None
# each block: key -> list of (parts,size,stroke,show_at_offset_from_line_start,is_key)
B={
 'hook':[([('DAY',RED),('1/100',RED)],170,14,0.0,1),([('Aaj',INK),('roti',INK),('GOL',GRN),('banakar',INK)],80,11,0.0,0),([('hi',INK),('rahungi!',INK)],80,11,0.0,0)],
 'ready':[(P('Aata ready. Belan ready.'),72,11,0.0,0),(P('Confidence?'),72,11,1.9,0),([('FULL!',RED)],170,14,2.7,1)],
 'roll':[(P('Bas'),78,11,0.0,0),([('HALKE',RED),('HAATH',RED)],128,14,0.3,1),(P('se belna hai...'),72,11,0.9,0)],
 'map':[(P('Ye roti hai... ya'),74,11,0.0,0),(P('kisi desh ka'),74,11,1.0,0),([('NAKSHA?',RED)],160,14,1.6,1)],
 'tawa':[(P('Aur phooli bhi'),80,11,0.0,0),([('NAHI!',RED)],180,14,0.6,1)],
 'mom':[([('Mummy',GRN),('ne',INK),('video',INK),('call',INK),('pe',INK),('kaha:',INK)],64,10,0.0,0),([('BEECH',RED),('SE',RED),('KINARE',RED)],112,14,0.4,1),
        (P('ki taraf belo,'),70,11,1.5,0),([('aur',INK),('roti',INK),('ghumate',GRN),('raho',GRN)],70,11,2.9,0)],
 'retry':[(P('Theek hai mummy...'),74,11,0.0,0),([('EK',RED),('BAAR',RED),('AUR!',RED)],132,14,0.7,1)],
 'end':[(P('Bas'),80,11,0.0,0),([('99',RED),('DIN',RED)],190,14,0.25,1),(P('baaki!'),88,11,0.9,0)],
}
L={k:[(line(p,s,st),o,kk) for p,s,st,o,kk in v] for k,v in B.items()}
TOP=300
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
seg_end={k:J['B'][i+1] for i,k in enumerate(TL)}
dec=subprocess.Popen(['ffmpeg','-v','error','-i',f'{R}/build/base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',f'{R}/build/textvid.mp4'],stdin=subprocess.PIPE)
n=0
while True:
  b=dec.stdout.read(W*H*3)
  if len(b)<W*H*3: break
  t=n/FPS; fr=Image.frombuffer('RGB',(W,H),b).copy()
  for k,(a,e) in TL.items():
    start=0 if k=='hook' else a-0.05
    if not (start<=t<seg_end[k]): continue
    y=TOP
    for im,o,kk in L[k]:
      st=(0 if k=='hook' else a)+o
      if t>=st or (k=='hook'):
        p=1 if k=='hook' and kk==0 else ease((t-st)/0.22)
        sc=(0.8+0.2*p) if kk else 1
        if k=='hook' and kk: sc=1.12-0.12*ease(t/0.35)
        im2=im.copy() if sc==1 else im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.BILINEAR)
        al=im2.split()[3].point(lambda v,q=min(1,(t-st)/0.12 if k!='hook' else 1):int(v*q))
        im2.putalpha(al); fr.alpha_composite if False else None
        fr.paste(im2,(int(540-im2.width/2),int(y+(im.height-im2.height)/2)),im2)
      y+=im.height-8
  enc.stdin.write(fr.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n)
