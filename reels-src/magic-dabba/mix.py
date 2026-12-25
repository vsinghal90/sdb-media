# Sounds, voice and music for the magic dabba reel. 30 fps frame numbers match scene.py
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;END=364;N=int(END/30*SR);q=np.random.default_rng(3)
def load(f,af='anull',ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True,stdin=subprocess.DEVNULL).stdout,np.float32).astype(float)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def add(t,x,f,g=1):
    i=int(f/30*SR);n=min(len(x),N-i)
    if n>0:t[i:i+n]+=g*x[:n]
def metal(f0,dur,br=1,seed=0):  # struck steel: inharmonic ringing modes
    r=np.random.default_rng(seed);t=np.arange(int(dur*SR))/SR;y=0
    for k,m in enumerate((1,1.59,2.14,2.65,3.16,3.9,4.7,5.6)):y=y+np.sin(2*np.pi*f0*m*(1+r.normal()*.01)*t+r.uniform(0,6))*np.exp(-t*(5+k*4)/dur*1.1)*br**k/(1+.5*k)
    return y/np.abs(y).max()
def thump(f0,dur=.16):
    t=np.arange(int(dur*SR))/SR;return np.sin(2*np.pi*(f0*t+f0*.03*(1-np.exp(-t*40))))*np.exp(-t*28)
def click(dur=.03,a=1500,b=9000):
    n=int(dur*SR);return bp(q.normal(size=n),a,b)*np.exp(-np.arange(n)/SR*180)
sfx=np.zeros(N)
n=int(.85*SR);p=bp(q.normal(size=n),900,5200)*np.minimum(1,np.arange(n)/2000)*np.clip((n-np.arange(n))/9000,0,1);p*=1+.5*np.interp(np.arange(n),np.arange(0,n,900),q.normal(size=len(range(0,n,900))));add(sfx,p,0,.16)
def hit(f,g,f0=310,th=120,seed=1):add(sfx,thump(th),f,.75*g);add(sfx,metal(f0,.45,.72,seed),f,.30*g);add(sfx,click(),f,.4*g)
hit(40,1,290,115,1);hit(46,.95,330,125,2);hit(44,.22,290,150,3);hit(50,.2,330,150,4)
hit(60,.42,620,300,5);hit(64,.38,700,320,6);add(sfx,bp(q.normal(size=7000),2500,9000)*np.exp(-np.arange(7000)/1800),80,.12);hit(80,.12,800,300,7)
for f in (96,100):
    n=int(.36*SR);add(sfx,bp(q.normal(size=n),2500,8500)*np.hanning(n),f,.10)
hit(118,.5,520,180,8);hit(120,1.05,430,95,9);add(sfx,metal(980,.7,.8,10),120,.22)
def rattle(a,b,step,g):
    f=a;k=0
    while f<b:
        hit(f,g*q.uniform(.6,1),q.uniform(280,420),q.uniform(110,170),20+k)
        if q.random()<.8:hit(f+q.uniform(.8,2),g*.45*q.uniform(.5,1),q.uniform(380,640),q.uniform(180,300),60+k)
        f+=step;k+=1
rattle(140,180,4,.75);rattle(188,199,2,.33)
add(sfx,metal(1250,1.3,.85,11)*np.minimum(1,np.arange(int(1.3*SR))/900),202,.26);n=int(.5*SR);add(sfx,bp(q.normal(size=n),500,4500)*np.hanning(n)**1.5,202,.16)
t=np.arange(int(1.5*SR))/SR  # small reveal chime
for k,fr in enumerate((1174.7,1480,1760,2349.3)):add(sfx,np.sin(2*np.pi*fr*t)*np.exp(-t*4)+.3*np.sin(4*np.pi*fr*t)*np.exp(-t*7),219+k*1.6,.055)
V=np.zeros(N);act=np.zeros(N)
def say(k,f,tempo,g=1):
    x=load(f'vo/Harshad_{k}.wav',f'atempo={tempo}');add(V,x,f,g);i=int(f/30*SR);act[max(0,i-int(.08*SR)):i+len(x)]=1;print(k,f,'->',round(f+len(x)/SR*30,1))
say('hook3',2,1.0);say('daalo2',82,1.0);say('dhakkan',117,1.12);say('hilao',148,1.0)
say('lo',209,1.08);say('kahan',290,1.08)
OFF=.021+36*60/88.05;M=load('aud/P23.mp3','atempo=1.0222',ss=OFF,t=END/30*1.03+.3)[:N]
duck=np.convolve(act,np.hanning(int(.22*SR))/np.hanning(int(.22*SR)).sum(),'same')
env=1-.62*duck;f=np.arange(N)/SR*30;env*=np.interp(f,[179,182,201,204],[1,.12,.12,1]);env*=np.interp(f,[0,1,END-10,END],[.6,1,1,.35])
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean())
M*=.13/rms(M);V*=.16/rms(V)
mix=M*env+V*1.0+sfx*.55
np.savez('stems.npz',m=M*env,v=V,s=sfx*.55)
wavfile.write('pre.wav',SR,(np.tanh(mix*.9)*.95*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i','pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','mix.wav'],stdin=subprocess.DEVNULL)
