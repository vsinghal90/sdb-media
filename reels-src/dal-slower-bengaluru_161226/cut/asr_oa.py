# Usage: python3 cut/asr_oa.py files... -> OpenAI transcript per take (Hindi), for word-by-word check against the script
import sys,subprocess,json
for f in sys.argv[1:]:
  r=subprocess.run(['curl','-s','https://api.openai.com/v1/audio/transcriptions','-H','Authorization: Bearer sk-dummy','-F',f'file=@{f}','-F','model=gpt-4o-transcribe','-F','language=hi','-F','prompt=हिंदी वाक्य, देवनागरी में लिखें।'],capture_output=True,text=True).stdout
  try: print(f.split('/')[-1],'|',json.loads(r)['text'],flush=True)
  except Exception: print(f,'ERR',r[:200])
