# python3 cut/horde.py key "subject" ... -> src/ai/<key>.png via free AI Horde (Z-Image-Turbo 768x1344, anonymous), same kitchen-look words as zimg.py
import sys,time,requests
H={'apikey':'0000000000','Client-Agent':'sdb-aloo:1:anon','Content-Type':'application/json'}
LOOK=('Photoreal vertical photograph, realistic textures, natural colour, 4k. All people are Indian. ')
import os;M=os.environ.get('HM','AbsoluteReality');args=sys.argv[1:]; jobs={}
for k,p in zip(args[::2],args[1::2]):
  b={'prompt':LOOK+p+' No text, no logo, no watermark.','params':{'width':576,'height':1024,'steps':28,'cfg_scale':6,'sampler_name':'k_dpmpp_2m','karras':True,'n':1},
     'models':[M],'nsfw':False,'censor_nsfw':True,'r2':True,'slow_workers':True}
  r=requests.post('https://aihorde.net/api/v2/generate/async',headers=H,json=b,timeout=60); print(k,r.status_code,r.text[:120],flush=True)
  if r.status_code==202: jobs[k]=r.json()['id']
  time.sleep(1.2)
t0=time.time()
while jobs and time.time()-t0<1800:
  time.sleep(15)
  for k,j in list(jobs.items()):
    s=requests.get(f'https://aihorde.net/api/v2/generate/status/{j}',timeout=30).json()
    if s.get('faulted'): print(k,'faulted',flush=True); jobs.pop(k)
    elif s.get('done'):
      open(f'src/horde2/{k}.png','wb').write(requests.get(s['generations'][0]['img'],timeout=60).content); print(k,'ok',flush=True); jobs.pop(k)
