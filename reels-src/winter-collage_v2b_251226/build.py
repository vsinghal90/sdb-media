# Four-tile winter collage v2, template 16. Pexels stock clips + our own paratha meal photos (cut in v2/cut.py, cut2.py), no AI.
import subprocess,sys,json,glob,numpy as np,librosa
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from concurrent.futures import ThreadPoolExecutor
S='../src/';W,H,F=1080,1920,30;SEAM=880;G=6
y,sr=librosa.load('P07.mp3',sr=22050,duration=60);oe=librosa.onset.onset_strength(y=y,sr=sr)
_,b=librosa.beat.beat_track(onset_envelope=oe,sr=sr);bt=librosa.frames_to_time(b,sr=sr);i0=int(np.argmin(abs(bt-19.81)))
T0=float(bt[i0]);rel=[float(bt[i0+k]-T0) for k in range(29)]
at=lambda q:int(round(np.interp(q,range(29),rel)*F));N=at(28)
BOX=[(0,0,W//2-G,SEAM-G),(W//2+G,0,W,SEAM-G),(0,SEAM+G,W//2-G,H),(W//2+G,SEAM+G,W,H),(0,0,W,SEAM-G),(0,SEAM+G,W,H)]
# slot: 0 TL,1 TR,2 BL,3 BR. (beat, slot, clip, in-point, cx, cy, zoom, extra grade)
C=.14
ST="eq=gamma=2:contrast=1.1:saturation=1.25"
EV=[(0,0,20034299,20.6,.42,.5,1,''),(0,1,31139725,3.7,.60,.5,1,''),(0,2,8048213,6,.55,.62,1.25,'eq=brightness=0.05:contrast=1.15'),(0,3,10649674,0.3,.5,.62,1.15,''),
(2,0,35327801,12.4,.48,.62,1.2,'eq=contrast=1.35:brightness=-0.09:saturation=1.3'),
(4,0,37649378,2.2,.53,.5,1,'eq=brightness=-0.12:contrast=1.1:saturation=1.2'),(4+C,1,32355849,6.6,.50,.5,1,''),(4+2*C,2,41487557,1.5,.52,.5,1,''),(4+3*C,3,40764758,0.8,.40,.62,1.25,ST),
(6,1,8810918,1.6,.5,.62,1.1,'eq=gamma=1.15'),(7,2,40718395,19.4,.44,.55,1.1,''),
(8,0,40802243,2,.5,.5,1,''),(8+C,1,41340150,3.0,.5,.62,1.3,''),(8+2*C,2,40802251,1.0,.52,.5,1,''),(8+3*C,3,41340152,0.3,.62,.42,1.35,''),
(10,0,37281878,1.2,.62,.62,1.2,''),(11,1,40802243,6.4,.62,.55,1.1,''),
(12,0,34727053,4.8,.5,.5,1,''),(12+C,1,40902579,3.6,.55,.5,1,''),(12+2*C,2,38149587,6.0,.45,.38,1.15,''),(12+3*C,3,10649674,7.6,.5,.5,1,''),
(14,1,10649673,0.4,.5,.5,1,''),(15,3,10649673,6.6,.5,.5,1,''),
(16,4,'aloo',0,0,0,1,''),(16+C,5,'paneer',0,0,0,1,''),(20,4,'sattu',0,0,0,1,''),(20+C,5,'pyaz',0,0,0,1,''),
(24,0,37649378,4.4,.53,.5,1,'eq=brightness=-0.12:contrast=1.1:saturation=1.2'),(24+C,1,41340150,0.9,.5,.62,1.3,''),(24+2*C,2,40902579,5.0,.55,.5,1,''),(24+3*C,3,'aloo-t',0,0,0,1,'')]
# our meals: (turn, tray width, wood x offset). Straight-down photo on a straight-down table, whole tray, gentle push.
TR={'aloo':(0,810,100),'paneer':(0,770,420),'sattu':(0,740,100),'pyaz':(0,790,420),'aloo-t':(90,456,0)}
WD=Image.open('../v2/wood_326311.jpg').convert('RGB');WD=WD.resize((int(WD.width*1300/WD.height),1300))
def tray(k,s,n):
    x0,y0,x1,y1=BOX[s];w,h=x1-x0,y1-y0;Z=2;tn,tw,ox=TR[k]
    b=WD.crop((ox,60,ox+w,60+h)).resize((w*Z,h*Z),Image.LANCZOS)
    p=Image.open(f'../v2/{k.split('-')[0]}.png');p=p.rotate(tn,expand=True) if tn else p
    p=p.resize((tw*Z,int(p.height*tw*Z/p.width)),Image.LANCZOS)
    X=(w*Z-p.width)//2;Y=int((345 if s==4 else 505)*Z-p.height/2)
    for dx,dy,bl,op in ((10,16,9,.62),(26,40,34,.5)):
        m=Image.new('L',b.size,0);m.paste(p.getchannel('A').point(lambda v:int(v*op)),(X+dx,Y+dy));m=m.filter(ImageFilter.GaussianBlur(bl));b.paste((14,7,4),(0,0),m)
    b.paste(p,(X,Y),p);out=[]
    b=Image.fromarray(np.clip(np.asarray(b).astype(np.uint16)*np.array([246,238,226],np.uint16)//255,0,255).astype(np.uint8))
    for i in range(n):
        z=1+.035*i/max(1,n-1);cw,ch=w*Z/z,h*Z/z;l,t=(w*Z-cw)/2,(h*Z-ch)/2
        out.append(np.asarray(b.resize((w,h),Image.BILINEAR,box=(l,t,l+cw,t+ch),reducing_gap=2)))
    return np.stack(out)
def load(j):
    q,s,c,ss,cx,cy,z,g=EV[j];nx=min([e[0] for e in EV if e[1]==s and e[0]>q] or [28.0])
    n=min(N,at(nx)+9)-at(q);x0,y0,x1,y1=BOX[s];w,h=x1-x0,y1-y0
    if isinstance(c,str): return tray(c,s,n)
    vw,vh=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',f'{S}{c}.mp4'],capture_output=True,text=True).stdout.strip().split('x')[:2])
    k=max(w/vw,h/vh)*z;cw,ch=w/k,h/k
    X=min(max(cx*vw-cw/2,0),vw-cw);Y=min(max(cy*vh-ch/2,0),vh-ch)
    vf=f"fps={F},crop={int(cw)}:{int(ch)}:{int(X)}:{int(Y)},scale={w}:{h}:flags=lanczos,colorbalance=rm=.03:bm=-.03"+(','+g if g else '')+",eq=brightness=-0.04"
    import hashlib,os;ck='cache/'+hashlib.md5(repr((c,ss,vf,n)).encode()).hexdigest()+'.npy'
    if os.path.exists(ck): return np.load(ck,mmap_mode='r')
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f'{S}{c}.mp4','-an','-vf',vf,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdin=subprocess.DEVNULL,capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
    if len(a)<n: print('SHORT',c,ss,len(a),n)
    np.save(ck,a);return a
with ThreadPoolExecutor(4) as ex: CL=list(ex.map(load,range(len(EV))))
if not glob.glob('pf.ttf'):
    from fontTools.ttLib import TTFont
    q=TTFont('package/files/playfair-display-latin-900-normal.woff2');q.flavor=None;q.save('pf.ttf')
CR=(255,248,240);BR=(78,52,46);RD=(234,67,53);GR=(52,168,83)
def word(t,sz,col=CR,ow=12,ul=0):
    while ImageFont.truetype('pf.ttf',sz).getlength(t)+2*ow>945: sz-=2
    ft=ImageFont.truetype('pf.ttf',sz);bb=ft.getbbox(t,stroke_width=ow);p=50
    im=Image.new('RGBA',(bb[2]-bb[0]+2*p,bb[3]-bb[1]+2*p));xy=(p-bb[0],p-bb[1])
    ImageDraw.Draw(im).text((xy[0],xy[1]+4),t,font=ft,fill=(20,12,10,255),stroke_width=ow+2,stroke_fill=(20,12,10,255))
    im=im.filter(ImageFilter.GaussianBlur(6));d=ImageDraw.Draw(im);d.text(xy,t,font=ft,fill=col,stroke_width=ow,stroke_fill=BR)
    if ul:
        c=im.width//2;yy=im.height-32;d.rounded_rectangle((c-ul-9,yy,c+ul+9,yy+26),13,fill=BR);d.rectangle((c-ul,yy+7,c,yy+19),fill=GR);d.rectangle((c,yy+7,c+ul,yy+19),fill=RD)
    return im
# sprite, centre y, beat in, beat out, pop
R=[('CHAI','Piyo, thandi ho jayegi!',4),('JALEBI','Haath chipkenge, chalega',8),('MOONGPHALI','Chhilkon ka pahaad banega',12)]
PA=[('Aloo',16),('Paneer',18),('Sattu',20),('Aloo-Pyaz',22)]
TX=[(word('Winter in India',128,ow=14),790,0,4,0),(word('tastes like...',150,RD,14,170),955,0,4,1)]
for k,s,q in R: TX+=[(word(k,{'MOONGPHALI':142}.get(k,205),RD,16),800,q,q+4,1),(word(s,68,ow=11),970,q,q+4,0)]
for k,q in PA: TX+=[(word(k.upper(),200,RD,16),775,q,q+2,1),(word('Paratha',120,ow=14),945,q,q+2,0)]
TX+=[(word('Razai se nikloge',118,ow=14),790,24,28.01,0),(word('kiske liye?',160,RD,15,170),955,24,28.01,1)]
for s in TX: print(s[0].width-100,end=' ')
def frame(g):
    im=Image.new('RGB',(W,H),(248,245,242))
    for s in ((0,1,2,3,4,5) if at(16)<=g<at(24) else (4,5,0,1,2,3) if at(24)<=g<at(24)+20 else (0,1,2,3)):
        L=[j for j,e in enumerate(EV) if e[1]==s and at(e[0])<=g]
        if not L: continue
        j=L[-1];x0,y0,x1,y1=BOX[s]
        f=lambda j:Image.fromarray(CL[j][min(g-at(EV[j][0]),len(CL[j])-1)])
        a=g-at(EV[j][0]);D=7
        if at(16)<=g<at(24+3*C)+D and EV[j][0]>=24-1e-6 and a<D: pass
        elif at(16)+D<=g<at(24+3*C)+D and EV[j][0]<16: continue
        if (len(L)>1 or s>3) and a<D-1:
            if EV[j][0]<24 and len(L)>1: im.paste(f(L[-2]),(x0,y0))
            u=1-(1-(a+1)/D)**2;n=f(j);w=max(2,int((x1-x0)*u));n=n.resize((w,y1-y0),Image.BILINEAR).point(lambda v,u=u:int(v*(.55+.45*u)))
            im.paste(n,(x0 if s in(0,2,4) else x1-w,y0))
        else: im.paste(f(j),(x0,y0))
        if s==5 and g>=at(24): im.paste((248,245,242),(W//2-G,0,W//2+G,H))
    if at(16)<=g<at(24):   # the named meal is bright, the other one steps back
        k=max(i for i in range(4) if at(16+2*i)<=g);u=min(1,(g-at(16+2*k)+1)/5)
        for t,v in ((k%2,1-.4*(1-u) if k%2 else 1),((k+1)%2,1-.4*(u if k%2 else 1))):
            if v<.995 and (k%2 or g>=at(16+2*k+C)): im.paste(im.crop(BOX[4+t]).point(lambda p,v=v:int(p*v)),BOX[4+t][:2])
    for sp,cy,q0,q1,pop in TX:
        if at(q0)<=g<at(q1):
            dt=(g-at(q0))/F;sc=1 if (q0==0 or not pop) else 1+.16*max(0,1-dt/.16)**2
            p=sp if sc<1.004 else sp.resize((int(sp.width*sc),int(sp.height*sc)),Image.BICUBIC)
            im.paste(p,((W-p.width)//2,cy-p.height//2),p)
    return im
if __name__=='__main__':
    json.dump({'T0':T0,'dur':N/F,'rel':rel,'N':N},open('t.json','w'));print(T0,N/F)
    if sys.argv[1]=='sheet':
        G_=[at(q) for q in (.5,2.6,4.8,6.8,7.8,8.8,10.6,12.8,15.8,16.25,17.2,19.2,21.2,23.6,24.3,27.5)]
        o=Image.new('RGB',(8*340,2*604))
        for k,g in enumerate(G_): o.paste(frame(g).resize((338,600)),((k%8)*340,(k//8)*604))
        o.save('L.jpg',quality=85)
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','vid.mp4'],stdin=subprocess.PIPE)
        for g in range(N): p.stdin.write(frame(g).tobytes())
        p.stdin.close();p.wait()
