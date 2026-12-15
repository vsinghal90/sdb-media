# python3 cut/zimg2.py <key> "<full prompt>" [seed] -> src/ai/<key>.png (Z-Image Turbo HF space, 1152x2048)
import sys,random
from gradio_client import Client
from PIL import Image
k,p=sys.argv[1:3]; seed=int(sys.argv[3]) if len(sys.argv)>3 else random.randint(1,99999)
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt="Photoreal vertical smartphone photo, realistic, natural skin, 4k. "+p+" Everyone shown is Indian, in ordinary everyday clothes. No text, no logo, no watermark.",resolution='1152x2048 ( 9:16 )',seed=seed,steps=9,shift=3.0,random_seed=False,gallery_images=[],api_name='/generate')
g=r[0]; it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path') or src.get('url')
Image.open(src).convert('RGB').save(f'src/ai/{k}.png'); print(k,seed,'ok')
