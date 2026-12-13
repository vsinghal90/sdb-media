# STYLE: lo-fi piano + vinyl (felt piano, soft boom-bap drums, vinyl crackle, warm sub bass, tape wobble). Own kit, no santoor/tabla.
# Original cosy-winter score for the "Curd won't set in winter" reel (3 Dec 2026), F major, 80 BPM. Owned, no licence. Replaces v1 (santoor kit, owner 3 Dec: scores sound too similar).
# v3 retime (13 Dec): same score, cues moved to the v3 voice (new "teen tareeke" line at 8.7, "pehla tarika" 11.55, "doosra" 19.9, "teesra" 24.4, oven hit 27.15, end 36.75), 40.4 s.
# Hook 0: lone detuned piano + crackle (cold room). why 4.15: drums ease in. Fix hits: low piano octave + rim on "pehla" 8.95, "doosra" 16.85, "teesra" 21.05.
# fix3 "ye koi nahi batata": drums drop out, filtered reverse-swell, warm chord hit at 23.1 (oven light on). bulb 26.0: high twinkle arpeggio. pay 29.4: piano only, near silent; swell 32.6; end 32.95 full beat, fade by 36.6.
# Usage: python3 sdb-music-48b-dahi-jamao.py out.wav
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; OUT=40.4; N=int((OUT+0.5)*SR); rng=np.random.default_rng(4802)
S=dict(why=4.15,fix1=11.55,fix2=19.9,fix3=24.4,hit=27.15,bulb=29.8,pay=33.2,swell=36.4,end=36.75)
BEAT=60/80
def buf(): return np.zeros(N)
def add(b,x,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(x)); 
    if i<N: b[i:j]+=g*x[:j-i]
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def hz(m): return 440*2**((m-69)/12)
def piano(m,d=2.5):
    t=np.arange(int(d*SR))/SR; f=hz(m)*(1+0.002*np.sin(2*np.pi*0.7*t))  # tape wobble
    ph=2*np.pi*np.cumsum(f)/SR
    x=sum(a*np.sin(k*ph)*np.exp(-t*(1.6+k*0.9)) for k,a in [(1,1),(2,.45),(3,.2),(4,.08)])
    x+=0.6*np.sin(ph*1.003)*np.exp(-t*1.8)  # detune
    return lp(x*np.minimum(1,t/0.004),3200)
def chord(ms,t0,g=0.12,d=3.0,strum=0.018):
    for k,m in enumerate(ms): add(keys,piano(m,d),t0+k*strum,g)
def kick():
    t=np.arange(int(.35*SR))/SR; return np.sin(2*np.pi*(45+70*np.exp(-t*30))*t)*np.exp(-t*9)
def snare():
    t=np.arange(int(.25*SR))/SR; return lp(rng.standard_normal(len(t)),3500)*np.exp(-t*18)*0.7+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.3
def hat():
    t=np.arange(int(.06*SR))/SR; return hp(rng.standard_normal(len(t)),7000)*np.exp(-t*60)
def rim():
    t=np.arange(int(.08*SR))/SR; return np.sin(2*np.pi*1700*t)*np.exp(-t*70)
def sub(m,d):
    t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*hz(m)*t)*np.minimum(1,t/0.02)*np.exp(-t*0.8)
def swell(d):
    t=np.arange(int(d*SR))/SR; return lp(rng.standard_normal(len(t)),1500)*(t/d)**2
keys,drums,bass,fx=buf(),buf(),buf(),buf()
def beat(t0,t1,lvl=1.0,swing=0.06):
    for q,tb in enumerate(np.arange(t0,t1-0.01,BEAT)):
        if q%4 in (0,2): add(drums,kick(),tb,0.5*lvl)
        if q%4==2 and q%8==6: add(drums,kick(),tb+BEAT*0.75,0.3*lvl)
        if q%2: add(drums,snare(),tb,0.32*lvl)
        add(drums,hat(),tb,0.10*lvl); add(drums,hat(),tb+BEAT/2+swing,0.07*lvl)
# progression: Fmaj7 - Em7 - Dm9 - Cmaj7 (warm lo-fi), 2 beats each
PROG=[[53,57,60,64],[52,55,59,62],[50,53,57,60,64],[48,52,55,59]]
ROOT=[41,40,38,36]
def comp(t0,t1,g=0.10):
    for k,tt in enumerate(np.arange(t0,t1-0.05,BEAT*2)):
        chord(PROG[k%4],tt,g,BEAT*2.6); add(bass,sub(ROOT[k%4]-12+12,BEAT*2),tt,0.35)
# hook: lone piano, cold
for k,m in enumerate([72,69,67,64,65]): add(keys,piano(m,2.0),0.1+k*0.75,0.11)
# why: chords + drums ease in
comp(S['why'],S['fix1'],0.09); beat(S['why']+BEAT*4,S['fix1'],0.5)
# fixes
comp(S['fix1'],S['fix3'],0.10); beat(S['fix1'],S['fix3'],0.85)
for s in ['fix1','fix2','fix3']:
    add(keys,piano(41,2.5),S[s],0.22); add(keys,piano(53,2.5),S[s],0.15); add(drums,rim(),S[s],0.25)
# fix3: drop out, swell, warm hit
add(fx,swell(S['hit']-S['fix3']-0.4),S['fix3']+0.4,0.12)
chord([53,57,60,64,69],S['hit'],0.16,3.5,0.03); add(bass,sub(29,3),S['hit'],0.5); add(drums,kick(),S['hit'],0.6)
comp(S['hit']+BEAT*2,S['pay'],0.09); beat(S['hit']+BEAT*2,S['pay']-0.2,0.7)
# bulb twinkle
for k,tt in enumerate(np.arange(S['bulb'],S['pay']-0.2,BEAT/2)): add(keys,piano([77,81,84,88][k%4],1.2),tt,0.05)
# pay: piano only, very soft
chord([53,57,60,64],S['pay'],0.06,3.2)
add(fx,swell(0.6),S['swell']-0.6,0.14)
# end: full beat, melody
comp(S['end'],OUT,0.10); beat(S['end'],OUT-0.4,1.0)
for k,(dt,m) in enumerate([(0,72),(.75,74),(1.5,76),(2.25,77),(3.0,76)]): add(keys,piano(m,1.6),S['end']+dt,0.12)
# vinyl crackle all through
cr=np.zeros(N); idx=rng.integers(0,N,int(OUT*25)); cr[idx]=rng.uniform(-1,1,len(idx)); cr=hp(cr,1500)*0.5+lp(rng.standard_normal(N),800)*0.01
def rev(x,decay,mix):
    n=int(decay*SR); ir=lp(rng.standard_normal(n)*np.exp(-np.arange(n)/SR/(decay/5)),5000); ir/=np.sqrt((ir**2).sum())
    return x+mix*fftconvolve(x,ir)[:len(x)]
K=rev(keys,2.2,0.35); D=lp(drums,6000)
L=K+0.9*D+0.8*bass+fx+0.6*cr; R=np.roll(K,int(.012*SR))+0.9*D+0.8*bass+fx+0.6*np.roll(cr,333)
st=hp(np.stack([L,R]),28).T; st=lp(st.T,9000).T  # lo-fi top roll-off
st/=np.abs(st).max(); st=np.tanh(st*1.2)/np.tanh(1.2)
t=np.arange(N)/SR; st*=np.clip((OUT-t)/0.8,0,1)[:,None]*0.94
with wave.open(sys.argv[1],'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((st*32767).astype('<i2').tobytes())
print('ok',S)
