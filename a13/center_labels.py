"""Center native graphical labels in their audited slot, without altering the CLUT.
A13 - use original atlas coordinates, preserve non-letter pixels and animation metadata."""
from pathlib import Path
import sys,math,collections,json,struct
import numpy as np
from PIL import Image,ImageFont,ImageDraw
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v10'),str(W/'game_script_v2/tools'),str(W/'v8')]
from imy_a07 import plane,encode
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
from graphic_labels import quantize,alpha_layer
from scipy.ndimage import maximum_filter
S=10
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
report=[]
def bounds(r,bg):
 yy,xx=np.where(r!=bg)
 return (int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)) if len(yy) else None
def textmask(text,w,h,inkheight,shift=0,wide=False):
 f=ImageFont.truetype(FONT,180)
 bb=f.getbbox(text);m=Image.new('L',(max(1,bb[2]-bb[0]+6),bb[3]-bb[1]+6));ImageDraw.Draw(m).text((3-bb[0],3-bb[1]),text,font=f,fill=255)
 m=m.crop(m.getbbox());ww=min(w-2,round(inkheight*m.width/m.height))
 if wide:ww=min(w-2,round(ww*1.18))
 m=m.resize((ww*S,inkheight*S),Image.Resampling.LANCZOS)
 out=Image.new('L',(w*S,h*S));out.paste(m,((w*S-m.width)//2, round((h*S-m.height)/2+shift*S)))
 return out
def move(r,bg,down=0):
 old=r.copy();bb=bounds(r,bg)
 if not bb:return bb,bb,0
 x,y,z,t=bb;h=t-y
 # Center the entire rasterized ink footprint, bias half-pixel ties down.
 dst=max(0,min(r.shape[0]-h,math.ceil((r.shape[0]-h)/2)+down))
 if dst==y:return bb,bb,0
 crop=r[y:t,:].copy();r[:]=bg;r[dst:dst+h,:]=crop
 return bb,bounds(r,bg),dst-y
def mark(source,es,asset,box,before,after,shift,status):
 report.append({'asset':asset,'source':source,'es':es,'slot':box,'before':before,'after':after,'shift_y':shift,'status':status})
def preview(a,p,n):
 if p is None:im=Image.fromarray(np.uint8(a*17 if a.max()<=15 else a),'L')
 else:im=Image.fromarray(p[a],'RGBA')
 im.save(B/'preview'/f'{n}.png')
def native(b,a):v=encode(b,a);assert np.array_equal(plane(v)[0],a);return v
with (W/'v12/Phantom_Kingdom_A12_JP_ES_Experimental.iso').open('rb') as f:
 _,off,n=next(x for x in iso_files(f) if x[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(n);ent=pspfs(data)
 o,z=ent['START.KS4'];parts=dsarc(ykcmp(data[o:o+z]));an=bytearray(parts['ANM0000.DAT'])
 start2=dsarc(b''.join(data[p:p+z] for k,(p,z) in sorted(ent.items()) if k.startswith('START2_')))
 del data
floatrows=json.loads((W/'v10/GRAPHICS_MASTER_A07.json').read_text())
atlasrows=json.loads((W/'v9/GRAPHICS_MASTER_A06.json').read_text())
caps={0x13750:0x16a40,0x16a50:0x175b0,0x19f00:0x1be80,0x1ff60:0x21c80,0x2e800:0x36fc0}
for off,end in caps.items():
 b=bytes(an[off:end]);a,l=plane(b);pristine=a.copy();allowed=np.zeros(a.shape,bool)
 rows=floatrows if off==0x1ff60 else [x for x in atlasrows if x['asset']==f'{off:x}']
 for i,e in enumerate(rows):
  x,y,z,t=e['rect'];r=a[y:t,x:z];assert not allowed[y:t,x:z].any();allowed[y:t,x:z]=1
  bg=int(collections.Counter(r.ravel()).most_common(1)[0][0]);before=bounds(r,bg)
  if off==0x1ff60:
   # True floating action plaques: uniform 9px cap height, centered against the
   # on-screen plaque with the final optical correction measured from the tutorial capture.
   # Preserve background index and all cell boundaries.
   assert bg in (0,2,15)
   fg=1 if bg==15 else 15
   h,w=r.shape;ink=9 if h>=12 else max(4,h-3)
   high=textmask(e['es'],w,h,ink,0 if h>=12 else .5,True)
   high.save(B/'hq'/f'float_{i:02}.png')
   lo=np.asarray(high.resize((w,h),Image.Resampling.LANCZOS),np.float32)/255
   ids=np.array(sorted(set([bg,fg]+[round(bg+(fg-bg)*k) for k in (.25,.5,.75)])),np.uint8)
   val=bg+(fg-bg)*lo;r[:]=ids[np.abs(val[:,:,None]-ids).argmin(axis=2)]
   after=bounds(r,bg);delta=(after[1]+after[3]-before[1]-before[3])/2
   status='regenerated_uniform_optical_y'
  else:
   # Most native slots are opaque uniform-index lettering backgrounds.
   # Center within allowed rectangle only; no translation of borders or arrows.
   _,after,delta=move(r,bg);status='centered' if delta else 'already_centered_or_full_slot'
  mark(e['source'],e['es'],f'ANM0000@{off:x}',e['rect'],before,after,delta,status)
 assert np.array_equal(a[~allowed],pristine[~allowed])
 if not np.array_equal(a,pristine):
  v=native(b,a);assert len(v)<=end-off,(hex(off),len(v),end-off)
  an[off:end]=v.ljust(end-off,b'\0');preview(a,None,f'ANM_{off:x}')
(B/'native/ANM0000.DAT').write_bytes(an)
for e in json.loads((W/'v8/GRAPHICS_MASTER_A05.json').read_text()):
 pass
rlist=json.loads((W/'v8/GRAPHICS_MASTER_A05.json').read_text())
for name in sorted({e['atlas'] for e in rlist}):
 if name in ('MES_MJ','NIS_LOGO','ICON'):continue # A12 exact UV banner audit / logo / icons are separate families.
 b=start2[name+'.IMY'];a,_=plane(b);old=a.copy()
 p=np.frombuffer(b[32:32+4*struct.unpack_from('<H',b,14)[0]],np.uint8).reshape(-1,4)
 allowed=np.zeros(a.shape,bool)
 for e in [e for e in rlist if e['atlas']==name]:
  x,y,z,t=e['span'];r=a[y:t,x:z];assert not allowed[y:t,x:z].any();allowed[y:t,x:z]=True
  bg=8 if name=='NUMBER_2' else 0
  before=bounds(r,bg);es=e['es']
  if es in ('SUBE!','BAJA!'):
   es='¡'+es;h,w=r.shape
   high=textmask(es,w,h,7,.0);high.save(B/'hq'/f'{name}_{y}_sign.png')
   canvas=Image.new('RGBA',high.size);alpha_layer(canvas,high,p[15]);lo=canvas.resize((w,h),Image.Resampling.LANCZOS)
   q=quantize(lo,p,[0,1,13,15]);q[np.asarray(lo)[:,:,3]<18]=bg;r[:]=q
  # Some status labels use more reserved width than their actual original UV,
  # but the y-span is unchanged, so only moving vertically within that exact y-span.
  _,after,delta=move(r,bg)
  mark(e['source'],es,name,e['span'],before,after,delta,'punctuation_and_center' if es!=e['es'] else ('centered' if delta else 'already_centered_or_full_slot'))
 assert np.array_equal(a[~allowed],old[~allowed])
 if not np.array_equal(a,old):
  (B/'native'/f'{name}.IMY').write_bytes(native(b,a));preview(a,p,name)
# Audit exact six A12 banner UV slots independently, retaining already-centered texture.
b=start2['MES_MJ.IMY'];a,_=plane(b)
for e in json.loads((W/'v12/BANNER_A12.json').read_text()):
 x,y,w,h=e['uv'];bb=bounds(a[y:y+h,x:x+w],0)
 mark(e['label'],e['label'],'MES_MJ',[x,y,x+w,y+h],bb,bb,0,'A12_retained_exact_UV')
(B/'CENTER_A13.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('reviewed',len(report),'shifted',sum(x['shift_y']!=0 for x in report),'regenerated',sum(x['status'].startswith('regenerated') for x in report),'assets',list((B/'native').glob('*.IMY')))
