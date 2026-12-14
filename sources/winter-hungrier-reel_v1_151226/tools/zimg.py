# Usage: python3 tools/zimg.py <out.png> "<prompt>"  -> Z-Image-Turbo 1152x2048 still (HF space, free)
import sys,shutil
from gradio_client import Client
out,p=sys.argv[1:3]
c=Client('Tongyi-MAI/Z-Image-Turbo',verbose=False)
r=c.predict(prompt=p,resolution='1152x2048 ( 9:16 )',seed=7,steps=9,shift=3.0,random_seed=True,gallery_images=[],api_name='/generate')
g=r[0];it=g[0] if isinstance(g,list) else g
src=it['image'] if isinstance(it,dict) and 'image' in it else it
if isinstance(src,dict): src=src.get('path')
shutil.copy(src,out);print(out)
