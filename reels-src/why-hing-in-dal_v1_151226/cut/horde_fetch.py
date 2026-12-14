# python3 cut/horde_fetch.py <log> -> polls the Horde job ids listed in the log (lines "key 202 {"id":...}") and saves src/ai/<key>.png
import sys,re,time,json,requests,os
jobs={m.group(1):m.group(2) for m in re.finditer(r'^(\w+) 202 \{"id":"([^"]+)"',open(sys.argv[1]).read(),re.M)}
jobs={k:j for k,j in jobs.items() if not os.path.exists(f'src/ai/{k}.png')}
t0=time.time()
while jobs and time.time()-t0<5400:
  for k,j in list(jobs.items()):
    try: s=requests.get(f'https://aihorde.net/api/v2/generate/status/{j}',timeout=30).json()
    except Exception: continue
    if s.get('faulted') or s.get('message'): print(k,'gone',s.get('message'),flush=True); jobs.pop(k)
    elif s.get('done'):
      open(f'src/ai/{k}.png','wb').write(requests.get(s['generations'][0]['img'],timeout=60).content); print(k,'ok',flush=True); jobs.pop(k)
  time.sleep(20)
