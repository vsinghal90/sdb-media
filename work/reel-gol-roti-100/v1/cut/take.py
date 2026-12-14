# Usage: python3 cut/take.py <Voice> <out_id> "<line>" -> voice/raw/<out_id>_<voice>.mp3
import sys,json,urllib.request
V,k,line=sys.argv[1:4]
body=json.dumps({"model":"gnani-timbre-3","prompt":line,"voice":V}).encode()
r=json.load(urllib.request.urlopen(urllib.request.Request("https://node.curvet.in/api/v1/playground/audio",data=body,headers={"Content-Type":"application/json"}),timeout=90))
out=f'voice/raw/{k}_{V.lower()}.mp3';open(out,'wb').write(urllib.request.urlopen(r['audioUrl'],timeout=60).read());print(out,r['outputMetadata']['seconds'])
