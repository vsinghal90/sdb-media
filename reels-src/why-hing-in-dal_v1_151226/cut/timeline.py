# python3 cut/timeline.py -> cut/timeline.json: voice start/end per line (gap G between lines), total length
import json,subprocess
L=list(json.load(open('voice/lines.json'))); G=0.3; t=0.05; out={}
for k in L:
  d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'voice/{k}.wav']))
  out[k]=[round(t,2),round(t+d,2)]; t+=d+G
out['_total']=round(t-G+0.7,1)
json.dump(out,open('cut/timeline.json','w'),indent=0); print(out)
