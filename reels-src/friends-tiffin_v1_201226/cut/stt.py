# Usage: python3 cut/stt.py files... -> Curvet qwen3 ASR transcript per take (fallback when Gemini 429s)
import sys,subprocess,json
for f in sys.argv[1:]:
  o=subprocess.run(['curl','-s','-m','90','-F',f'audio=@{f}','--form-string','model=ali-qwen3-asr-flash','https://node.curvet.in/api/v1/voice/stt/public'],capture_output=True,text=True).stdout
  try: j=json.loads(o); print(f.split('/')[-1],'|',j.get('text') or j.get('transcript') or j)
  except Exception: print(f,'RAW',o[:300])
