# Usage: python3 cut/words.py -> word timings for each voice/<k>.wav (local Whisper), to place pop-ins on the spoken key words
import json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8')
for k in json.load(open('voice/lines.json')):
  a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'voice/{k}.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
  seg,_=m.transcribe(a,language='hi',word_timestamps=True)
  print(k,' '.join(f'{w.word.strip()}@{w.start:.2f}' for s in seg for w in s.words),flush=True)
