# python3 cut/getstills.py <minutes>: makes every missing still in cut/stills3.sh; tries HF Z-Image, else AI Horde (Z-Image-Turbo, max 3 jobs at once); stops after <minutes>
import sys,re,shlex,subprocess,time,os,requests
END=time.time()+60*float(sys.argv[1])
K="Indian home kitchen with white glossy subway tiles, light wooden counter, steel gas stove, warm soft daylight from a window on the left. "
todo={}
for line in open('cut/stills3.sh'):
  a=shlex.split(line)
  if 'cut/zimg.py' in a: i=a.index('cut/zimg.py'); todo[a[i+1]]=(a[i+2],len(a)>i+3)
todo={k:v for k,v in todo.items() if not os.path.exists(f'src/ai/{k}.png')}
H={'apikey':'0000000000','Client-Agent':'sdb-hing:1:anon','Content-Type':'application/json'}
import json
JF='chk/horde_jobs.json'
jobs=json.load(open(JF)) if os.path.exists(JF) else {}
while todo and time.time()<END:
  for k,(p,nolook) in list(todo.items()):
    if k in jobs: continue
    r=subprocess.run(['timeout','100' if not os.environ.get('NOHF') else '0.01','python3','cut/zimg.py',k,p]+(['nolook'] if nolook else []),capture_output=True,text=True)
    if ' ok' in r.stdout: print(k,'hf ok',flush=True); todo.pop(k); continue
    if len(jobs)<3:
      pr=('Photoreal vertical smartphone photo, realistic textures, natural light, 4k. All people are Indian. ')+('' if nolook else K)+p+' No text, no logo, no watermark.'
      b={'prompt':pr,'params':{'width':768,'height':1344,'steps':9,'cfg_scale':1,'sampler_name':'k_euler','n':1},'models':['Z-Image-Turbo'],'nsfw':False,'censor_nsfw':True,'r2':True,'slow_workers':True}
      rr=requests.post('https://aihorde.net/api/v2/generate/async',headers=H,json=b,timeout=60)
      if rr.status_code==202: jobs[k]=rr.json()['id']; print(k,'horde queued',flush=True)
    break  # one HF try per round
  for k,j in list(jobs.items()):
    try: c=requests.get(f'https://aihorde.net/api/v2/generate/check/{j}',timeout=30).json()
    except Exception: continue
    if c.get('rc')=='RequestNotFound' or c.get('faulted'): print(k,'horde lost',c.get('rc'),flush=True); jobs.pop(k); continue
    if not c.get('done'): continue
    s=requests.get(f'https://aihorde.net/api/v2/generate/status/{j}',timeout=30).json()
    if s.get('generations'):
      open(f'src/ai/{k}.png','wb').write(requests.get(s['generations'][0]['img'],timeout=60).content); print(k,'horde ok',flush=True); jobs.pop(k); todo.pop(k,None)
    else: print(k,'status',str(s)[:120],flush=True)
  json.dump(jobs,open(JF,'w'))
  time.sleep(30)
print('left',list(todo))
