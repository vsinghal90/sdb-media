import sys,json,base64,urllib.request
for k in sys.argv[2:]:
  a=base64.b64encode(open(f'{k}.wav','rb').read()).decode()
  b={"contents":[{"parts":[{"inlineData":{"mimeType":"audio/wav","data":a}},{"text":"Transcribe this Hindi speech exactly, in Devanagari; write any English words in Latin letters. Output only the transcript."}]}]}
  for M in sys.argv[1:2]:
    try:
      r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"x"})
      d=json.load(urllib.request.urlopen(r,timeout=60)); print(k,'|',d['candidates'][0]['content']['parts'][0]['text'].strip(),'|',M); break
    except Exception as e: print(k,M,getattr(e,'code',e))
