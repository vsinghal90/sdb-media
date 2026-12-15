# Usage: python3 cut/asr.py files... -> Gemini transcript per take (Devanagari, English in Latin, extra words flagged)
import sys,json,base64,urllib.request,os
M=os.environ.get("ASRM","gemini-flash-lite-latest,gemini-flash-latest").split(",")
for f in sys.argv[1:]:
  b=base64.b64encode(open(f,'rb').read()).decode()
  body={"contents":[{"parts":[{"inline_data":{"mime_type":"audio/mpeg" if f.endswith('mp3') else "audio/wav","data":b}},{"text":"Transcribe this Hindi/Hinglish speech exactly, word for word, in Devanagari; write any English words in Latin letters. Output only the transcript."}]}]}
  for m in M:
    try:
      r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=90))
      print(f.split('/')[-1],'|',r['candidates'][0]['content']['parts'][0]['text'].strip(),flush=True);break
    except Exception as e: print(f,m,'ERR',str(e)[:100])
