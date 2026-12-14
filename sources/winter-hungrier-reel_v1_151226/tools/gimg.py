# Usage: python3 tools/gimg.py <out.png> "<prompt>" [model] -> Gemini image (9:16) via proxy-injected key
import sys,json,base64,urllib.request
out,p=sys.argv[1:3]; m=sys.argv[3] if len(sys.argv)>3 else 'gemini-3.1-flash-image'
b={"contents":[{"parts":[{"text":p}]}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
r=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',json.dumps(b).encode(),{'Content-Type':'application/json'})
try: d=json.load(urllib.request.urlopen(r,timeout=180))
except urllib.error.HTTPError as e: print('ERR',e.code,e.read()[:400]); sys.exit(1)
for c in d['candidates'][0]['content']['parts']:
  if 'inlineData' in c: open(out,'wb').write(base64.b64decode(c['inlineData']['data'])); print(out); break
else: print(json.dumps(d)[:400])
