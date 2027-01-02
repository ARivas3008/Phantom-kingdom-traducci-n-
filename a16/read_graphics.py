from pathlib import Path
import sys,struct,json,collections
import numpy as np
from PIL import Image
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v10'),str(W/'game_script_v2/tools'),str(W/'v8')]
from imy_a07 import plane,encode
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
A15=W/'v15/Phantom_Kingdom_A15_JP_ES_Experimental.iso'
with A15.open('rb') as f:
 _,off,n=next(x for x in iso_files(f) if x[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(n);ent=pspfs(data)
 p,z=ent['START.KS4'];parts=dsarc(ykcmp(data[p:p+z]));an=parts['ANM0000.DAT']
 start2=dsarc(b''.join(data[p:p+z] for k,(p,z) in sorted(ent.items()) if k.startswith('START2_')))
 del data
caps={0x13750:0x16a40,0x16a50:0x175b0,0x19f00:0x1be80,0x1ff60:0x21c80,0x2e800:0x36fc0}
resources={f'ANM0000@{o:x}':an[o:z] for o,z in caps.items()}
resources.update({x[:-4]:v for x,v in start2.items() if x.endswith('.IMY')})
rows=json.loads((W/'v14/GRAPHICS_A14.json').read_text())
rows.extend([dict(asset=x['atlas'],text=x['es'],source=x['source'],slot=x['span']) for x in json.loads((W/'v8/GRAPHICS_MASTER_A05.json').read_text()) if x['atlas']=='ICON' and x['es']!='TÉC'])
if __name__=="__main__":
 for name in sorted({x['asset'] for x in rows}):
  b=resources[name];a,_=plane(b);clut=struct.unpack_from('<H',b,14)[0];p=np.frombuffer(b[32:32+clut*4],np.uint8).reshape(-1,4)
  (Image.fromarray(p[a],'RGBA') if clut else Image.fromarray(np.uint8(a*17 if a.max()<=15 else a),'L')).save(B/'preview'/f'{name.replace("@","_")}_before.png')
  print(name,' palette',p.tolist())
  for x in [x for x in rows if x['asset']==name]:
   l,t,r,v=x['slot'];roi=a[t:v,l:r];c=collections.Counter(roi.ravel());print(x['text'],str(c.most_common(4)),end='; ')
  print()
