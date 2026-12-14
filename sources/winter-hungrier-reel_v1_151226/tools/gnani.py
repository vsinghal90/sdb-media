# Usage: python3 tools/gnani.py <voice> <outdir> [ids...] -> raw Gnani Timbre 3 takes (Curvet, free)
import sys,json,urllib.request,concurrent.futures as cf
v,od=sys.argv[1:3]; L=json.load(open('voice/lines.json')); ids=sys.argv[3:] or list(L)
def go(k):
  for a in range(3):
    try:
      r=urllib.request.Request('https://node.curvet.in/api/v1/playground/audio',json.dumps({'model':'gnani-timbre-3','prompt':L[k],'voice':v}).encode(),{'Content-Type':'application/json'})
      d=json.load(urllib.request.urlopen(r,timeout=120)); u=d.get('audioUrl') or d.get('data',{}).get('audioUrl')
      open(f'{od}/{k}.src','wb').write(urllib.request.urlopen(u,timeout=60).read()); return k,'ok'
    except Exception as e: err=str(e)[:200]
  return k,err
with cf.ThreadPoolExecutor(4) as ex:
  for r in ex.map(go,ids): print(*r)
