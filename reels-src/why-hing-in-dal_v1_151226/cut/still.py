# python3 cut/still.py <key> "<prompt>" [model] -> src/ai/<key>.png (Gemini image, locked SDB kitchen look counter.png as reference, 9:16)
import sys,base64,json,urllib.request
k,p=sys.argv[1:3]; M=sys.argv[3] if len(sys.argv)>3 else 'gemini-3.1-flash-image'
BASE=("Use the reference photo only for the kitchen look: same white subway tiles, light wooden counter, steel range, warm soft daylight from the left, neutral-warm grade. "
      "Make a NEW photoreal vertical 9:16 smartphone video frame of an Indian home kitchen: ")
b=base64.b64encode(open('/mnt/project-files/sdb/kitchen-look/counter.png','rb').read()).decode()
body={"contents":[{"parts":[{"inline_data":{"mime_type":"image/png","data":b}},{"text":BASE+p+" No text, no logos, no watermark."}]}],
      "generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
try:
  r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=240))
except urllib.error.HTTPError as e: print(k,e.code,e.read()[:300]);sys.exit(1)
for part in r['candidates'][0]['content']['parts']:
  if 'inlineData' in part: open(f'src/ai/{k}.png','wb').write(base64.b64decode(part['inlineData']['data']));print(k,'ok');break
else: print(k,'noimg',str(r)[:300])
