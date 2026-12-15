# python3 cut/zimg.py <key> "<subject>" [out] -> src/ai/<key>.png (Z-Image Turbo HF space, 1152x2048). out=1: outdoor (no kitchen look)
import sys
from gradio_client import Client
from PIL import Image
k,p=sys.argv[1:3]; outdoor=len(sys.argv)>3
LOOK=("Photoreal vertical smartphone photo in an Indian home kitchen: white glossy subway tiles on the wall behind, light natural wooden counter, "
      "steel gas stove, warm soft morning daylight from a window on the left, neutral-warm colour grade, shallow depth of field, realistic, 4k. ")
OUT="Photoreal vertical smartphone photo, India, natural light, realistic, 4k. "
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt=(OUT if outdoor else LOOK)+p+" No text, no logo, no watermark.",resolution='1152x2048 ( 9:16 )',seed=7,steps=9,shift=3.0,random_seed=True,gallery_images=[],api_name='/generate')
g=r[0]; it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path') or src.get('url')
Image.open(src).convert('RGB').save(f'src/ai/{k}.png'); print(k,'ok',flush=True)
