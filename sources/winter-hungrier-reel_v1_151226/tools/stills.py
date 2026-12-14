# Usage: python3 tools/stills.py [keys...] -> ai/<key>.png via free chain (pollinations zimage, horde zimage)
import sys,os,json,concurrent.futures as cf
os.environ['NK_ROUTE_STATE']='/tmp/nk_state.json'; os.environ['NK_ROUTE_LOG']='/tmp/nk_log.jsonl'
sys.path.insert(0,os.path.dirname(__file__)); import nk_picture as nk
P=dict(l.rstrip('\n').split('\t',1) for l in open('src/stills.tsv') if '\t' in l)
ks=sys.argv[1:] or list(P)
def go(k):
  try: return k,nk.make(P[k],f'ai/{k}.png',routes=['pollinations_zimage','horde_zimage'])
  except Exception as e: return k,str(e)[:300]
with cf.ThreadPoolExecutor(3) as ex:
  for k,r in ex.map(go,ks): print(k,r,flush=True)
