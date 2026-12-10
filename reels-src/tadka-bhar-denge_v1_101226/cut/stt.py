# Usage: python3 cut/stt.py files... -> Curvet STT (ali-qwen3-asr-flash) transcript per take
import sys,subprocess,json
for f in sys.argv[1:]:
  r=subprocess.run(['curl','-sS','-X','POST','https://node.curvet.in/api/v1/voice/stt/public','-F',f'audio=@{f}','-F','model=ali-qwen3-asr-flash'],capture_output=True,text=True)
  try: j=json.loads(r.stdout); t=j.get('text') or j.get('transcript') or j
  except Exception: t=r.stdout[:300]
  print(f.split('/')[-1],'|',t,flush=True)
