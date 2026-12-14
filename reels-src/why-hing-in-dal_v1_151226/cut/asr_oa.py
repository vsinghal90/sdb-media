# Usage: python3 cut/asr_oa.py files... -> OpenAI transcript per take (Hindi), for checking TTS word by word
import sys,subprocess,json
for f in sys.argv[1:]:
  r=subprocess.run(['curl','-s','https://api.openai.com/v1/audio/transcriptions','-F',f'file=@{f}','-F','model=gpt-4o-transcribe','-F','language=hi','-F','prompt=Hindi Hinglish food explainer about hing (asafoetida) in dal'],capture_output=True,text=True).stdout
  try: print(f.split('/')[-1],'|',json.loads(r)['text'])
  except Exception: print(f,'ERR',r[:200])
