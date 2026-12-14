# python3 cut/gimg2.py <key> "<prompt>" -> src/ai/<key>.png  (Gemini image, 9:16)
import sys,base64,json,urllib.request,os
k,p=sys.argv[1:3]
PRE="Photoreal vertical 9:16 photograph. All people (if any) are Indian. Realistic textures, natural colour, no cartoon look. "
for M in os.environ.get('GM','gemini-3-pro-image,gemini-3.1-flash-image,gemini-2.5-flash-image').split(','):
  body={"contents":[{"parts":[{"text":PRE+p+" No text, no captions, no logos, no watermark."}]}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
  try:
    r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=240))
    for part in r['candidates'][0]['content']['parts']:
      if 'inlineData' in part: open(f'src/ai/{k}.png','wb').write(base64.b64decode(part['inlineData']['data']));print(k,'ok',M,flush=True);sys.exit(0)
    print(k,M,'noimg',flush=True)
  except urllib.error.HTTPError as e: print(k,M,e.code,e.read()[:160].decode(errors='ignore'),flush=True)
  except Exception as e: print(k,M,'ERR',str(e)[:100],flush=True)
