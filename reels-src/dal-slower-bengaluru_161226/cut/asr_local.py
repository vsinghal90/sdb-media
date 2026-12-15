# Usage: python3 cut/asr_local.py files... -> local Whisper (faster-whisper large-v3-turbo, int8 CPU) Hindi transcript per take
import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(__import__('os').environ.get('WM','large-v3-turbo'),device='cpu',compute_type='int8')
for f in sys.argv[1:]:
  a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
  seg,_=m.transcribe(a,language='hi',beam_size=5,initial_prompt='बेंगलुरु, दाल, ऊंचाई, लेह, बोरवेल, कुकर, सीटी।')
  print(f.split('/')[-1],'|',' '.join(s.text.strip() for s in seg),flush=True)
