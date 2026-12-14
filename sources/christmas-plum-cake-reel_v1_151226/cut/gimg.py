# python3 cut/gimg.py <key> "<prompt>" [model] -> src/ai/<key>.png (Gemini image API, 9:16)
import sys,json,base64,urllib.request
k,p=sys.argv[1:3]; M=sys.argv[3] if len(sys.argv)>3 else 'gemini-3-pro-image'
body={"contents":[{"parts":[{"text":p+" Vertical 9:16 photo. No text, no logo, no watermark."}]}],
      "generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=300))
for part in r['candidates'][0]['content']['parts']:
  if 'inlineData' in part:
    open(f'src/ai/{k}.png','wb').write(base64.b64decode(part['inlineData']['data'])); print(k,'ok',M); break
else: print(k,'NOIMG',json.dumps(r)[:400])
