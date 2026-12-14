# Usage: python3 tools/listen.py "<question>" a.mp3 [b.mp3 ...] [--model m] -> Gemini audio answer (free tier)
import sys,json,base64,urllib.request
a=sys.argv[1:]; m='gemini-3.5-flash-lite'
if '--model' in a: i=a.index('--model'); m=a[i+1]; del a[i:i+2]
q,fs=a[0],a[1:]
parts=[{'text':q}]
for f in fs: parts+= [{'text':'FILE '+f}, {'inlineData':{'mimeType':'audio/mpeg' if f.endswith(('mp3','src')) else 'audio/wav','data':base64.b64encode(open(f,'rb').read()).decode()}}]
r=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',json.dumps({'contents':[{'parts':parts}]}).encode(),{'Content-Type':'application/json'})
try: d=json.load(urllib.request.urlopen(r,timeout=180)); print(d['candidates'][0]['content']['parts'][0]['text'])
except urllib.error.HTTPError as e: print('ERR',e.code,e.read()[:300])
