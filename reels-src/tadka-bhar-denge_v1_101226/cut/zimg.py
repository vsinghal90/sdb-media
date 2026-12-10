# AI stills via HF Z-Image Turbo (empty surfaces only, never food). Usage: python3 cut/zimg.py name "prompt" [res] [seed]
import sys,shutil,os
from gradio_client import Client
name,prompt=sys.argv[1],sys.argv[2]; res=sys.argv[3] if len(sys.argv)>3 else '1152x2048 ( 9:16 )'; seed=int(sys.argv[4]) if len(sys.argv)>4 else 0
c=Client('https://tongyi-mai-z-image-turbo.hf.space/',verbose=False)
imgs,used,_=c.predict(prompt,res,seed,9,3.0,seed==0,[],api_name='/generate')
p=imgs[0]['image'] if isinstance(imgs[0].get('image'),str) else imgs[0]['image']['path']
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos',name+'.png'); shutil.copy(p,out); print(out,'seed',used)
