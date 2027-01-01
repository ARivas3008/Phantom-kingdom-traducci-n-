from pathlib import Path
import sys,struct,json,numpy as np
from PIL import Image,ImageDraw
sys.path[:0]=['work/game_script_v2/tools','work/v12'];from extract_game_script import iso_files,pspfs
from bg_mpb import decode_mpb
B=Path('work/v12');D=B/'bg';D.mkdir(exist_ok=True)
items=[];errors=[]
with Path('work/Phantom_Kingdom_Portable_JPN_PSP-Caravan.iso').open('rb') as f:
 t=next(v for v in iso_files(f) if v[0].endswith('/DATA.DAT'));f.seek(t[1]);a=f.read(t[2]);e=pspfs(a)
 for k,(o,z) in sorted(e.items()):
  if not k.startswith('BG') or not k.endswith('.MPB'):continue
  try:
   b=a[o:o+z];q,pal,m=decode_mpb(b);w,h=m[-2:];im=Image.fromarray(pal[q[:h,:w]],'RGBA').convert('RGB');im.save(D/(k+'.png'));items.append((k,im.copy(),w,h))
  except Exception as ex:errors.append((k,str(ex)))
for i in range(0,len(items),30):
 t=items[i:i+30];out=Image.new('RGB',(1000,((len(t)+4)//5)*132),'#242424');dr=ImageDraw.Draw(out)
 for j,(k,im,w,h) in enumerate(t):
  im.thumbnail((198,112));x=j%5*200;y=j//5*132;out.paste(im,(x+(200-im.width)//2,y));dr.text((x+3,y+114),k,fill='white')
 out.save(B/f'BG_contact_{i//30}.jpg',quality=90)
print('total',len(items),'errors',errors)
