import sys,json,base64,urllib.request
for f in sys.argv[1:]:
  b=base64.b64encode(open(f,'rb').read()).decode()
  body={"contents":[{"parts":[{"inline_data":{"mime_type":"audio/mpeg","data":b}},{"text":"In one line: speaker gender, approx age, accent, delivery energy (1-10), naturalness (1-10), and the exact words spoken in Devanagari."}]}]}
  for m in ["gemini-flash-lite-latest","gemini-flash-latest"]:
    try:
      r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=90))
      print(f.split('/')[-1],'|',r['candidates'][0]['content']['parts'][0]['text'].strip(),flush=True);break
    except Exception as e: print(f,m,'ERR',str(e)[:100])
