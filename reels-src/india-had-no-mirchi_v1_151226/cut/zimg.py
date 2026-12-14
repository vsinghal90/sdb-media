# python3 cut/zimg.py <key> "<prompt>" [kitchen] -> src/ai/<key>.png (Z-Image Turbo HF space, 1152x2048)
import sys
from gradio_client import Client
from PIL import Image
k,p=sys.argv[1:3]
KIT=("Photoreal vertical smartphone photo in an Indian home kitchen: white glossy subway tiles on the wall behind, light natural wooden counter, "
      "steel gas stove, warm soft morning daylight from a window on the left, neutral-warm colour grade, shallow depth of field, realistic, 4k. ")
HIS="Photoreal vertical cinematic film still, historical Indian period drama, natural light, realistic textures, 4k. All people are Indian. "
pre=KIT if len(sys.argv)>3 else HIS
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt=pre+p+" No text, no logo, no watermark.",resolution='1152x2048 ( 9:16 )',seed=7,steps=9,shift=3.0,random_seed=True,gallery_images=[],api_name='/generate')
g=r[0]; it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path') or src.get('url')
Image.open(src).convert('RGB').save(f'src/ai/{k}.png'); print(k,'ok',flush=True)
