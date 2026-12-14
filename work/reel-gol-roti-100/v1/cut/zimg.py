# python3 cut/zimg.py <key> <light: eve|dark|night> "<subject>" [seed] -> src/ai/<key>.png (Z-Image Turbo HF space, 1152x2048, locked SDB home-kitchen look in words)
import sys,random
from gradio_client import Client
from PIL import Image
k,l,p=sys.argv[1:4]; seed=int(sys.argv[4]) if len(sys.argv)>4 else random.randint(1,99999)
BASE=("Photoreal vertical smartphone photo in an Indian home kitchen in Bengaluru: white glossy subway tiles on the wall behind, light natural wooden counter, "
      "steel gas stove, steel and brass utensils on a steel wall shelf, realistic, natural skin, 4k, shallow depth of field. ")
LIGHT={'day':"Late morning, soft natural daylight from a window on the left, bright and fresh, neutral-warm colour grade. ",
       'eve':"Evening, warm soft light from a ceiling light, neutral-warm colour grade. ",
       'dark':"Late night, kitchen lights off, only faint cool moonlight from a window on the left, deep shadows, moody, quiet. ",
       'night':"Late night, kitchen almost dark, lit only by one small warm light, deep shadows, cosy. "}[l]
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt=BASE+LIGHT+p+" No text, no logo, no watermark.",resolution='1152x2048 ( 9:16 )',seed=seed,steps=9,shift=3.0,random_seed=False,gallery_images=[],api_name='/generate')
g=r[0]; it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path') or src.get('url')
Image.open(src).convert('RGB').save(f'src/ai/{k}.png'); print(k,seed,'ok')
