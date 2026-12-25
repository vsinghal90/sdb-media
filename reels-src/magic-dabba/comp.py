# Assembles rendered frames, stock clips and text into 1080x1920. python3 comp.py out.mp4 | python3 comp.py stills 10,50,...
import numpy as np,subprocess,sys,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H,END=1080,1920,424
from functools import lru_cache
rd=lambda f:f'r1b/{f:04d}.jpg' if 86<=f<=111 and os.path.exists(f'r1b/{f:04d}.jpg') else f'r1/{f:04d}.jpg'
plate=None
@lru_cache(4)
def base(f):
    im=Image.open(rd(f)).convert('RGB')
    if 126<=f<=183 or 240<=f<=261:
        if True:
            p=Image.open(rd(125)).convert('RGB');m=Image.new('L',im.size,0);h=im.height;ImageDraw.Draw(m).rectangle([0,int(h*.24)+6,im.width,int(h*.83)-8],fill=255);p.paste(im,(0,0),m.filter(ImageFilter.GaussianBlur(3)));im=p
    return im
def src(f):  # map timeline frame to rendered frame (nothing moves in the gaps)
    if f<=83:return f
    if f<85:return 84 if os.path.exists(rd(84)) else 83
    if f<=125:return f
    if f<139:return 130
    if f<180:return f
    if 240<=f<248:return 130
    if 248<=f<=281:return f
    return None
def cam(im,z,cx=.5,cy=.555,sharp=60):
    w,h=im.size;cw,ch=w/z,h/z;x=min(max(cx*w-cw*cx,0),w-cw);y=min(max(cy*h-ch*cy,0),h-ch)
    o=im.resize((W,H),Image.LANCZOS,box=(x,y,x+cw,y+ch));return o.filter(ImageFilter.UnsharpMask(2,sharp,2)) if sharp else o
FT='pf900.ttf';CR=(255,248,240);RED=(234,67,53);GR=(52,168,83);BR=(78,52,46)
@lru_cache(64)
def text(key):
    L=TX[key];o=Image.new('RGBA',(W,H),(0,0,0,0));sh=Image.new('L',(W,H),0);y=L[0]
    d=ImageDraw.Draw(o);ds=ImageDraw.Draw(sh)
    for s,z,c,ul in L[1]:
        f=ImageFont.truetype(FT,z);st=max(7,z//11);w=d.textlength(s,font=f)
        while w>900:z-=2;f=ImageFont.truetype(FT,z);w=d.textlength(s,font=f)
        ds.text((540,y+5),s,font=f,fill=255,anchor='mt',stroke_width=st+2);b=d.textbbox((540,y),s,font=f,anchor='mt')
        d.text((540,y),s,font=f,fill=c,anchor='mt',stroke_width=st,stroke_fill=BR);y=b[3]+int(z*.30)
        if ul:
            hw=w*.36;d.rounded_rectangle([540-hw-4,y-14,540+hw+4,y+4],9,fill=BR);d.rounded_rectangle([540-hw,y-10,540,y],5,fill=GR);d.rounded_rectangle([540,y-10,540+hw,y],5,fill=RED);y+=int(z*.26)
    s2=Image.new('RGBA',(W,H),(20,10,5,0));s2.putalpha(sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.75)));s2.alpha_composite(o);return s2
TX={'hook':(262,[('Kaash',84,CR,0),('Aloo Paratha',132,RED,1),('itna aasan hota!',88,CR,0)]),
'daalo':(330,[('Sab daalo!',116,CR,0)]),'dhakkan':(330,[('Dhakkan band!',116,CR,0)]),'hilao':(330,[('Aur hilao!',124,CR,0)]),
'bharo':(330,[('Bharo!',150,CR,0)]),'dabao':(330,[('Dabao!',150,CR,0)]),'seko':(330,[('Seko!',150,CR,0)]),
'lo':(240,[('Lo ji!',78,CR,0),('Garma garam',98,CR,0),('Aloo Paratha!',122,RED,1)]),
'kahan':(280,[('Par  yeh  dabba',92,CR,0),('milta kahan hai?',112,CR,1)])}
SEG=[('hook',0,80),('daalo',82,112),('dhakkan',117,144),('hilao',147,180),('bharo',180,200),('dabao',200,220),('seko',220,240),('lo',272,346),('kahan',348,END+1)]
CL={'bharo':('paratha-rewind_06-stuffing_pexels-35161733.mp4',8.0,180),'dabao':('st/v35161740.mp4',16.0,200),'seko':('st/v35161736.mp4',1.8,220)}
clips={}
def clip(k,i):
    if k not in clips:
        f,ss,_=CL[k];raw=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-an','-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920'+(':(iw-ow)*0.66:0' if k=='seko' else '')+',eq=contrast=1.05:saturation=1.12:brightness=-0.03,colorbalance=rm=.03:bm=-.03','-frames:v','20','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,stdin=subprocess.DEVNULL).stdout
        clips[k]=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    c=clips[k];return Image.fromarray(c[min(i,len(c)-1)])
YO={'bharo':640,'dabao':520,'seko':520}
def porthole(k,i,f):  # the lid turns into a window: the real making of the paratha seen inside the closed dabba
    zoom=1.035-.035*(f-180)/60;b=cam(base(130),zoom)
    amp=7;dx=amp*math.sin(f*2.1);dy=amp*.6*math.sin(f*2.9+1);cx,cy=540,PC*1.0;R=int(386*zoom*max(.06,min(ease((f-179)/6),1-(max(0,f-234)/6)**2)))
    c=clip(k,i);q=c.crop((0,YO[k],1080,YO[k]+1080)).resize((2*R+8,2*R+8),Image.LANCZOS)
    m=Image.new('L',(4*R+16,4*R+16),0);ImageDraw.Draw(m).ellipse([8,8,4*R+8,4*R+8],fill=255);m=m.resize(q.size,Image.LANCZOS)
    n=q.size[0];ys,xs=np.mgrid[0:n,0:n];d=np.hypot(xs-n/2,ys-n/2)/R;sh=np.clip(1-.75*np.clip((d-.86)/.14,0,1)**1.6-.22*np.clip((.35-(ys-n/2)/R*-1-d*.2),0,0),0,1)
    q=Image.fromarray((np.asarray(q)*sh[...,None]).astype('uint8'))
    im=b.copy();im.paste(q,(cx-n//2,int(cy)-n//2),m)
    return im.transform(im.size,Image.AFFINE,(1,0,dx,0,1,dy),Image.BICUBIC).crop((8,8,W-8,H-8)).resize((W,H),Image.LANCZOS)
ease=lambda u:1-(1-min(max(u,0),1))**3
PC=1050
def field(s,seed):
    r=np.random.default_rng(seed).normal(size=(96,54));o=0
    for a,g in ((3,1),(6,.6),(13,.35)):
        q=np.random.default_rng(seed+a).random((a*3,a));o=o+g*np.asarray(Image.fromarray((q*255).astype('uint8')).resize((270,960),Image.BICUBIC),float)/255
    return o/1.95
A,B=field(0,5),field(0,9)
def steam(im,f,amt,cx,cy):  # soft drifting vapour, quarter size
    t=f-268;a=np.roll(A,-int(t*3.2),0)[:480];b=np.roll(B,-int(t*2.1),0)[:480];b=np.roll(b,int(6*math.sin(t/17)),1)
    v=np.clip((a*b-.23)*4.6,0,1);ys,xs=np.mgrid[0:480,0:270];m=np.exp(-(((xs-cx/4)/66)**2+((ys-cy/4)/85)**2)**1.4)
    al=Image.fromarray((v*m*255*amt).astype('uint8')).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(5));im.paste(Image.new('RGB',(W,H),(250,246,240)),(0,0),al);return im
HI=Image.open('r2/0320.jpg').convert('RGB') if os.path.exists('r2/0320.jpg') else None
ease=lambda u:1-(1-min(max(u,0),1))**3
CUT=60  # the 180-239 clip section was cut: reviewers found it confusing
def frame(g):
    f=g if g<180 else g+CUT
    f=min(f,END-1)
    if 180<=f<240:
        k=('bharo','dabao','seko')[(f-180)//20];im=porthole(k,(f-180)%20,f)
    else:
        zoom=1+.035*min(f,180)/180 if f<180 else 1.0+.012*(f-240)/22 if f<262 else 1.012+.115*ease((f-262)/88)
        if f<346:
            s=src(f);im=cam(base(s),zoom) if s is not None else cam(HI,zoom,sharp=50)
            if s is not None and 276<=f<=281:im=Image.blend(im,cam(HI,zoom,sharp=50),(f-275)/7) if f>=279 else im
            if 240<=f<262:  # the closed dabba trembles harder and harder before it opens
                a=2+7*((f-240)/22)**1.5;im=im.transform(im.size,Image.AFFINE,(1,0,a*math.sin(f*2.4),0,1,a*.6*math.sin(f*3.1)),Image.BICUBIC).crop((10,10,W-10,H-10)).resize((W,H),Image.LANCZOS)
            if f>=270:im=steam(im,f,.95*min(1,(f-270)/18),540,1000)
        else:
            u=(f-346)/(END-346);im=cam(HI,1.42+.09*u,.53,.535,70);im=steam(im,f,.6,540,940)
    for k,a,b in SEG:
        if a<=f<b:
            t=text(k);n=f-a
            if k!='hook' and n<4:
                s=(.86,.96,1.03,1.01)[n];t2=t.resize((int(W*s),int(H*s)),Image.BICUBIC);q=Image.new('RGBA',(W,H),(0,0,0,0));q.paste(t2,(int(540*(1-s)),int(400*(1-s))));t=q
            im=im.convert('RGBA');im.alpha_composite(t);im=im.convert('RGB')
    return im
if __name__=='__main__':
    if sys.argv[1]=='stills':
        fs=[int(x) for x in sys.argv[2].split(',')];s=Image.new('RGB',(400*min(5,len(fs)),711*math.ceil(len(fs)/5)))
        for i,f in enumerate(fs):s.paste(frame(f).resize((400,711),Image.LANCZOS),(i%5*400,i//5*711))
        s.save('stills.jpg',quality=92)
    else:
        from concurrent.futures import ThreadPoolExecutor
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-vf','noise=alls=4:allf=t,scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
        with ThreadPoolExecutor(4) as ex:
            for a in range(0,END-CUT,16):
                for im in ex.map(frame,range(a,min(a+16,END-CUT))):p.stdin.write(im.tobytes())
        p.stdin.close();p.wait()
