# python3 cut/gimg.py <key> "<prompt>" [kitchen] -> src/ai/<key>.png  (Gemini image 9:16, fallback OpenAI gpt-image-1 1024x1536)
import sys,base64,json,urllib.request,os
k,p=sys.argv[1:3]; kit=len(sys.argv)>3
HIS="Photoreal vertical 9:16 cinematic film still from a historical Indian period drama, natural light, realistic textures. All people are Indian. "
KIT="Use the reference photo only for the kitchen look (white subway tiles, light wooden counter, steel range, warm daylight from the left). Make a NEW photoreal vertical 9:16 smartphone frame of an Indian home kitchen: "
parts=[]
if kit: parts.append({"inline_data":{"mime_type":"image/png","data":base64.b64encode(open('/mnt/project-files/sdb/kitchen-look/counter.png','rb').read()).decode()}})
parts.append({"text":(KIT if kit else HIS)+p+" No text, no logos, no watermark."})
for M in os.environ.get('GM','gemini-3.1-flash-image,gemini-2.5-flash-image').split(','):
  body={"contents":[{"parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
  try:
    r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=240))
    for part in r['candidates'][0]['content']['parts']:
      if 'inlineData' in part: open(f'src/ai/{k}.png','wb').write(base64.b64decode(part['inlineData']['data']));print(k,'ok',M,flush=True);sys.exit(0)
    print(k,M,'noimg')
  except urllib.error.HTTPError as e: print(k,M,e.code,e.read()[:160].decode(errors='ignore'))
# OpenAI fallback
try:
  body={"model":"gpt-image-1","prompt":(HIS if not kit else "Photoreal vertical smartphone photo in an Indian home kitchen with white subway tiles, light wooden counter, steel gas stove, warm daylight from the left: ")+p+" No text, no logos, no watermark.","size":"1024x1536","n":1,"quality":"medium"}
  r=json.load(urllib.request.urlopen(urllib.request.Request("https://api.openai.com/v1/images/generations",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer sk-dummy"}),timeout=300))
  open(f'src/ai/{k}.png','wb').write(base64.b64decode(r['data'][0]['b64_json']));print(k,'ok openai')
except urllib.error.HTTPError as e: print(k,'openai',e.code,e.read()[:200].decode(errors='ignore'))
