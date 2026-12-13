# Usage: python3 cut/prep_clips_v3.py [W] -> build/seg_<k>.mp4 (W x W*16/9, muted; default 720)
# Mixkit free-licence stock (720p landscape -> 9:16 crop at cx) + free Wan 2.2 AI clips (480x832, made from Z-Image stills in the locked home-kitchen look).
# One shared warm home-kitchen grade (owner rule 28 Nov) + soft top darkening behind text (cut/textdark.png).
import subprocess,sys,os
W=int(sys.argv[1]) if len(sys.argv)>1 else 720; H=W*16//9; Q='24' if W<1000 else '17'
# v2 (4 Dec, owner: 'keep all videos indian', snow looked foreign): every shot is an Indian kitchen/home clip, no foreign stock.
# key: (file, start, length, centre x)
# v3 (13 Dec, owner: 'wo' and bare 'pehla' unclear): new 'three' shot for "teen pakke tareeke" + retimed to the v3 voice (40.4 s).
SEG={'hook1':('src/ai/g_runny.mp4',0.3,2.2,.5),'hook2':('src/ai/g_runny.mp4',2.5,1.9,.5),
 'why1':('STILL',0,2.25,.5),'why2':('src/ai/c_window.mp4',0.0,2.25,.5),'three':('STILLW2',0,2.85,.5),
 'fix1':('src/ai/c3.mp4',0.0,5.4,.5),'starter':('src/ai/g_starter.mp4',1.5,2.95,.5),'fix2':('src/ai/g_towel.mp4',1.0,4.5,.5),
 'fix3':('src/ai/g_oven.mp4',0.5,5.35,.5),'bulb':('src/ai/g_oven.mp4',6.0,3.4,.5),'pay':('src/ai/g_thick.mp4',3.0,3.55,.5),
 'end':('src/ai/g_runny.mp4',5.0,3.8,.5)}
# Gemini Veo clips (720x1280, 10 s): crop away the sparkle mark bottom right (keep top-left 90%, centred)
for k,(f,st,ln,cx) in SEG.items():
  if len(sys.argv)>2 and k not in sys.argv[2:]: continue
  if f=='STILL':
    # why1: our AI chai-kulhad still (Z-Image, locked kitchen look) with a slow push-in + real Mixkit steam (1960) screened on top
    fr=int((ln+0.1)*30)
    fc=(f"[0]scale=2160:3840,zoompan=z='1.0+0.06*on/{fr}':x='iw/2-iw/zoom/2':y='ih*0.55-ih/zoom/2':d={fr}:s={W}x{H}:fps=30[p];"
        f"[1]crop=ih*9/16:ih,scale={W}:{H},format=gbrp,colorlevels=rimin=.3:gimin=.3:bimin=.3,colorchannelmixer=rr=.35:gg=.35:bb=.35[s];[p]format=gbrp[pp];[pp][s]blend=all_mode=screen,format=yuv420p[v0];"
        f"[2]scale={W}:{H}[d];[v0][d]overlay=0:0[v]")
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i','src/ai/w1.png','-ss','2','-t',str(ln+0.1),'-i','src/stock/steam_mixkit_1960.mp4','-i','cut/textdark.png','-filter_complex',fc,'-map','[v]','-t',str(ln+0.1),'-an','-c:v','libx264','-crf',Q,'-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'build/v3/seg_{k}.mp4'],check=True)
    print(k,'ok',flush=True); continue
  if f=='STILLW2':
    # three: our Z-Image still of a bowl of milk waiting on the counter (locked kitchen look), slow push-in; g_chai/g_thick are near-twins so not reused here
    fr=int((ln+0.1)*30)
    fc=(f"[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1.0+0.07*on/{fr}':x='iw*0.5-iw/zoom/2':y='ih*0.62-ih/zoom/2':d={fr}:s={W}x{H}:fps=30,"
        f"colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02[p];[1]scale={W}:{H}[d];[p][d]overlay=0:0[v]")
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i','src/ai/w2.png','-i','cut/textdark.png','-filter_complex',fc,'-map','[v]','-t',str(ln+0.1),'-an','-c:v','libx264','-crf',Q,'-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'build/v3/seg_{k}.mp4'],check=True)
    print(k,'ok',flush=True); continue
  if not os.path.exists(f): print('MISSING',k,f); continue
  if 'g_starter' in f: crop="crop=iw*0.55:ih*0.55:iw*0.22:ih*0.05"   # keep the bowl, cut the tripod Veo drew under it
  elif 'g_oven' in f: crop="crop=iw*0.68:ih*0.68:iw*0.29:ih*0.12"   # zoom past a tripod at lower left
  elif '/g_' in f: crop="crop=iw*0.9:ih*0.9:iw*0.05:0"
  else: crop=f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':'max(0,min(iw-ih*9/16,iw*{cx}-ih*9/32))':0"
  # AI clips are 5 s: slow them slightly when a longer slot needs it
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
  sp=max(1.0,(ln+0.1)/max(0.1,d-st)); pts=f"setpts={sp:.3f}*PTS," if sp>1.001 else ''
  push=f"zoompan=z='1+0.0012*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps=30," if 'g_oven' in f else ''  # v3: slow push-in, the oven shot is near-still (freezedetect)
  vf=(f"{pts}{crop},scale={W}:{H}:flags=lanczos,{push}unsharp=5:5:0.7,fps=30,"
      f"colorbalance=rs=.03:gs=.01:bs=-.04:rm=.03:bm=-.03,eq=saturation=1.05:contrast=1.03:gamma=1.02")
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-i',f,'-i','cut/textdark.png','-filter_complex',f'[0]{vf}[v];[1]scale={W}:{H}[d];[v][d]overlay=0:0,trim=0:{ln+0.1}','-an','-c:v','libx264','-crf',Q,'-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'build/v3/seg_{k}.mp4'],check=True)
  print(k,'ok',flush=True)
