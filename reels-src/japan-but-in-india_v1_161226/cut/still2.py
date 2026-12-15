# python3 cut/still2.py <key> <ref: kitchen|none> "<prompt>" [model] -> src/ai/<key>.png (Gemini image 9:16; kitchen = locked SDB kitchen look counter.png as reference)
import sys,base64,json,urllib.request
k,ref,p=sys.argv[1:4]; M=sys.argv[4] if len(sys.argv)>4 else 'gemini-3.1-flash-image'
parts=[]
if ref=='kitchen':
  parts.append({"inline_data":{"mime_type":"image/png","data":base64.b64encode(open('/mnt/project-files/sdb/kitchen-look/counter.png','rb').read()).decode()}})
  pre=("Use the reference photo only for the kitchen look: same white subway tiles, light wooden counter, steel range, warm soft daylight from the left, neutral-warm grade. "
       "Make a NEW photoreal vertical 9:16 smartphone video frame of an Indian home kitchen: ")
else: pre="Photoreal vertical 9:16 smartphone video frame, natural light, realistic, set in India (Bengaluru): "
parts.append({"text":pre+p+" Everyone shown is Indian, ordinary everyday clothes, natural skin. No text, no logos, no watermark."})
body={"contents":[{"parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
try:
  r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=240))
except urllib.error.HTTPError as e: print(k,e.code,e.read()[:300]);sys.exit(1)
for part in r['candidates'][0]['content']['parts']:
  if 'inlineData' in part: open(f'src/ai/{k}.png','wb').write(base64.b64decode(part['inlineData']['data']));print(k,'ok');break
else: print(k,'noimg',str(r)[:300])
