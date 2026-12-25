import sys,json,urllib.request,concurrent.futures as cf
L=json.load(open('lines.json'))
def go(k):
  v,t=L[k]
  b=json.dumps({"model":"gnani-timbre-3","prompt":t,"voice":v}).encode()
  r=urllib.request.Request("https://node.curvet.in/api/v1/playground/audio",data=b,headers={"Content-Type":"application/json","Authorization":"Bearer x"})
  d=json.load(urllib.request.urlopen(r,timeout=120))
  u=d.get('audioUrl') or d.get('data',{}).get('audioUrl')
  urllib.request.urlretrieve(u,f'raw/{k}_{v.lower()}.mp3'); return k,v,'ok'
with cf.ThreadPoolExecutor(8) as ex:
  for r in ex.map(lambda k: (lambda: go(k))() if True else None, sys.argv[1:] or list(L)): print(r)
