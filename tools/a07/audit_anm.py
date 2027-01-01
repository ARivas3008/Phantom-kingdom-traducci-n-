from pathlib import Path
import sys,struct,re,json
from PIL import Image,ImageDraw
import numpy as np
from imy_a07 import plane
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import dsarc
b=dsarc((W/'start.dec').read_bytes())['ANM0000.DAT'];rows=[];res=[]
for m in re.finditer(b'IMY\0',b):
 p=m.start();a,end=plane(b[p:]);_,s,f,bpp,h,pal=struct.unpack_from('<IHBBHH',b,p+4)
 im=Image.fromarray(np.uint8(a*(255//((1<<bpp)-1))),'L')
 rows.append(dict(offset=hex(p),flags=hex(f),word_bytes=4 if f&2 else 2,bpp=bpp,width=a.shape[1],height=a.shape[0],encoded_bytes=end))
 if f&2:res.append((p,im))
for j in range(0,len(res),60):
 row=res[j:j+60];o=Image.new('RGB',(1080,((len(row)+7)//8)*112),'#444444');d=ImageDraw.Draw(o)
 for i,(p,im) in enumerate(row):
  im=im.copy();im.thumbnail((130,90));x=(i%8)*135;y=(i//8)*112
  o.paste(im,(x,y));d.text((x,y+90),hex(p),fill='white')
 o.save(B/f'new_anm_{j//60}.jpg',quality=95)
print('decoded',len(rows),'32 bit',len(res));(B/'ANM_AUDIT_A07.json').write_text(json.dumps(rows,indent=2))
