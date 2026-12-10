# Veg Thali (roti-rice-meal tray, real food) placed on the locked kitchen counter plate with contact + soft shadow -> photos/thali_counter.png
from PIL import Image, ImageFilter, ImageDraw
bg=Image.open('/mnt/project-files/sdb/kitchen-look/counter.png').convert('RGB')
tr=Image.open('/mnt/project-files/food-library/meals/tray/roti-rice-meal.png').convert('RGBA')
W=640; H=int(tr.height*W/tr.width*0.52)   # foreshorten for the counter's viewing angle
t=tr.resize((W,H),Image.LANCZOS)
# light match: slightly warm, a touch darker
from PIL import ImageEnhance
rgb=ImageEnhance.Brightness(t.convert('RGB')).enhance(0.97); rgb=ImageEnhance.Color(rgb).enhance(1.03)
t=Image.merge('RGBA',(*rgb.split(),t.split()[3]))
x=(bg.width-W)//2+20; y=1000
a=t.split()[3]
sh=Image.new('L',bg.size,0); m=a.point(lambda v:255 if v>20 else 0)
sh.paste(m,(x+18,y+26)); sh=sh.filter(ImageFilter.GaussianBlur(28)).point(lambda v:int(v*0.55))
c=Image.new('L',bg.size,0); c.paste(m,(x+4,y+8)); c=c.filter(ImageFilter.GaussianBlur(6)).point(lambda v:int(v*0.6))
dark=Image.new('RGB',bg.size,(40,28,18))
out=Image.composite(dark,bg,sh); out=Image.composite(dark,out,c)
out.paste(t,(x,y),t); out.save('photos/thali_counter.png'); print('ok')
