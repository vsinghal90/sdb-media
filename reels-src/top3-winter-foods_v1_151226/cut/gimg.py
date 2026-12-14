# python3 cut/gimg.py <model> <key> "<prompt>" -> src/ai/<key>.png via Gemini API image model (9:16)
import sys,json,base64,urllib.request
m,k,p=sys.argv[1:4]
body={"contents":[{"parts":[{"text":"Photoreal vertical 9:16 smartphone photo, India, realistic natural colours. "+p+" No text, no logo, no watermark, no signboard lettering."}]}],
      "generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
try:
  r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=180))
except urllib.error.HTTPError as e: print(k,'ERR',e.code,e.read()[:300].decode());sys.exit(1)
for pt in r['candidates'][0]['content']['parts']:
  if 'inlineData' in pt: open(f'src/ai/{k}.png','wb').write(base64.b64decode(pt['inlineData']['data']));print(k,'ok',r.get('usageMetadata',{}).get('totalTokenCount'));break
else: print(k,'noimg',str(r)[:300])
