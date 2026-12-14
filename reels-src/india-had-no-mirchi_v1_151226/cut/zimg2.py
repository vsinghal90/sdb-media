# python3 cut/zimg2.py <key> "<prompt>" -> src/ai/<key>.png (Z-Image Turbo HF space, 1152x2048)
import sys
from gradio_client import Client
from PIL import Image
k,p=sys.argv[1:3]
PRE="Photoreal vertical photograph, realistic textures, natural colour, 4k. All people are Indian. "
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt=PRE+p+" No text, no logo, no watermark.",resolution='1152x2048 ( 9:16 )',seed=7,steps=9,shift=3.0,random_seed=True,gallery_images=[],api_name='/generate')
g=r[0]; it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path') or src.get('url')
Image.open(src).convert('RGB').save(f'src/ai/{k}.png'); print(k,'ok',flush=True)
