"""A14: consistent canonical names, measured Y margins, native palette-only edits."""
from pathlib import Path
import sys,json,struct,collections,math
import numpy as np
from PIL import Image,ImageFont,ImageDraw
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v10'),str(W/'v8'),str(W/'game_script_v2/tools')]
from imy_a07 import plane,encode
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
from graphic_labels import render,quantize,alpha_layer
for n in ['hq','preview']: (B/n).mkdir(exist_ok=True)
rows=json.loads((W/'v13/CENTER_A13.json').read_text())
with (W/'v13/Phantom_Kingdom_A13_JP_ES_Experimental.iso').open('rb') as f:
 _,o,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(o);d=f.read(z);e=pspfs(d);p,n=e['START.KS4'];an=bytearray(dsarc(ykcmp(d[p:p+n]))['ANM0000.DAT'])
 s2=dsarc(b''.join(d[p:p+n] for k,(p,n) in sorted(e.items()) if k.startswith('START2_')));del d
def bbox(a,bg):
 y,x=np.where(a!=bg)
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(y) else None
def shift_y(r,bg):
 bb=bbox(r,bg)
 if not bb:return 0
 x,y,z,t=bb;h=t-y;dst=(r.shape[0]-h+1)//2
 if dst!=y:
  copy=r[y:t].copy();r[:]=bg;r[dst:dst+h]=copy
 return dst-y
def strict_native(b,a):
 v=encode(b,a);assert np.array_equal(plane(v)[0],a)
 # Texture header and palette are checked separately, outside compressed payload.
 clut=struct.unpack_from('<H',b,14)[0]
 assert v[32:32+clut*4]==b[32:32+clut*4]
 return v
S=10
font='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
def float_mask(text,w,h,kh):
 f=ImageFont.truetype(font,180);bb=f.getbbox(text);m=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));ImageDraw.Draw(m).text((4-bb[0],4-bb[1]),text,font=f,fill=255)
 m=m.crop(m.getbbox());ww=min(w-2,round(kh*m.width/m.height));m=m.resize((ww*S,kh*S),Image.Resampling.LANCZOS)
 out=Image.new('L',(w*S,h*S));out.paste(m,((w*S-m.width)//2,(h*S-m.height+1)//2));return out
results=[]
caps={0x13750:0x16a40,0x16a50:0x175b0,0x19f00:0x1be80,0x1ff60:0x21c80,0x2e800:0x36fc0}
for off,end in caps.items():
 b=bytes(an[off:end]);a,_=plane(b);old=a.copy();allowed=np.zeros(a.shape,bool)
 for i,x in enumerate(y for y in rows if y['asset']==f'ANM0000@{off:x}'):
  l,t,r,v=x['slot'];roi=a[t:v,l:r];bg=int(collections.Counter(roi.ravel()).most_common(1)[0][0]);before=bbox(roi,bg);h,w=roi.shape
  # Same action name in every representation; the 29x7 icon is a documented compact synonym.
  es=x['es']
  if x['source']=='LIFT' and off==0x1ff60:es='LEVANTAR'
  if x['source']=='CHECK':es='REVISAR'
  if x['source']=='うそっ':es='¡Mentira!'
  if x['source']=='IN' and off==0x1ff60:es='ENTRAR'
  if es!=x['es']:
   assert bg in (0,1,2,15),(off,x,bg)
   fg=11 if off==0x19f00 and bg==1 else (1 if bg==15 else 15);kh=13 if x['source']=='うそっ' else (9 if h>=12 else max(4,h-2))
   m=float_mask(es,w,h,kh);m.save(B/'hq'/f'{off:x}_{i:02}_{es}.png')
   lo=np.asarray(m.resize((w,h),Image.Resampling.LANCZOS),np.float32)/255
   ids=np.array(sorted(set([bg,fg]+[round(bg+(fg-bg)*k) for k in (.25,.5,.75)])),np.uint8)
   val=bg+(fg-bg)*lo
   if x['source']=='うそっ':
    from scipy.ndimage import maximum_filter
    outline=np.asarray(Image.fromarray(maximum_filter(np.asarray(m),size=15)).resize((w,h),Image.Resampling.LANCZOS))/255
    val=(bg+7*outline)*(1-lo)+fg*lo;ids=np.array([0,3,7,11,15],np.uint8)
   roi[:]=ids[np.abs(val[:,:,None]-ids).argmin(axis=2)]
   allowed[t:v,l:r]=True;shift_y(roi,bg)
  after=bbox(roi,bg)
  # Measure actual raster margins, rather than trust the previous manifest.
  results.append(dict(asset=x['asset'],source=x['source'],text=es,formerly=x['es'],slot=x['slot'],before=before,after=after,margins=[after[1],h-after[3]],changed=bool(np.any(roi!=old[t:v,l:r]))))
 assert np.array_equal(a[~allowed],old[~allowed])
 if not np.array_equal(a,old):
  v=strict_native(b,a);assert len(v)<=end-off;an[off:end]=v.ljust(end-off,b'\0')
  Image.fromarray(np.uint8(a*17),'L').save(B/'preview'/f'ANM_{off:x}.png')
(B/'native/ANM0000.DAT').write_bytes(an)
# Stats TEC: no acute accent in a three-letter initialism; preserve technique abbreviation Téc.
for n in ['NUMBER_2','SYS1','SYS_ICON','ICON']:
 b=s2[n+'.IMY'];a,_=plane(b);old=a.copy();p=np.frombuffer(b[32:32+4*struct.unpack_from('<H',b,14)[0]],np.uint8).reshape(-1,4);allowed=np.zeros(a.shape,bool)
 chosen=[x for x in rows if x['asset']==n and x['source'] in ('TEC','Tec','TEC up!')]
 if n=='ICON':chosen=[{'asset':'ICON','source':'TEC','es':'TÉC','slot':[241,196,255,204]}]
 for i,x in enumerate(chosen):
  l,t,r,v=x['slot'];roi=a[t:v,l:r];bg=8 if n=='NUMBER_2' else 0;h,w=roi.shape;before=bbox(roi,bg)
  es={'TEC':'TEC','Tec':'Tec','TEC up!':'TEC +'}[x['source']]
  if n=='ICON':
   # This label was English and already correct; native original icon supplies exact glyphs & palette.
   orig=(W/'v8/original/ICON.IMY').read_bytes();original,_=plane(orig);roi[:]=original[t:v,l:r];m=None
  else:
   m,_=render(n,x['source'],es,'thin' if n=='NUMBER_2' else 'block',roi,p[:16],bg);m.save(B/'hq'/f'{n}_{i:02}.png')
  shift_y(roi,bg);after=bbox(roi,bg);allowed[t:v,l:r]=True
  results.append(dict(asset=n,source=x['source'],text=es,formerly=x['es'],slot=x['slot'],before=before,after=after,margins=[after[1],h-after[3]],changed=bool(np.any(roi!=old[t:v,l:r]))))
 assert np.array_equal(a[~allowed],old[~allowed])
 if not np.array_equal(a,old):
  (B/'native'/f'{n}.IMY').write_bytes(strict_native(b,a));Image.fromarray(p[a],'RGBA').save(B/'preview'/f'{n}.png')
# Recheck every remaining A13 rectangle against actual native data.
seen={(x['asset'],tuple(x['slot'])) for x in results}
for n in sorted({x['asset'] for x in rows if not x['asset'].startswith('ANM')}):
 b=s2[n+'.IMY'];modified=B/'native'/f'{n}.IMY'
 if modified.exists():b=modified.read_bytes()
 a,_=plane(b);old=a.copy();allowed=np.zeros(a.shape,bool)
 p=np.frombuffer(b[32:32+4*struct.unpack_from('<H',b,14)[0]],np.uint8).reshape(-1,4)
 for x in (x for x in rows if x['asset']==n and (n,tuple(x['slot'])) not in seen):
  l,t,r,v=x['slot'];roi=a[t:v,l:r];bg=8 if n=='NUMBER_2' else 0;h,w=roi.shape;before=bbox(roi,bg)
  if not before:raise ValueError((n,x,'empty'))
  # Exclude pixels of unrelated border/illustration in the large banner or name row.
  # A12 banner uses proven original UV coordinates, so do not alter its geometry.
  if n!='MES_MJ' and abs(before[1]-(h-before[3]))>1:
   shift_y(roi,bg);allowed[t:v,l:r]=True
  after=bbox(roi,bg)
  es='CONFINAR' if n=='NUMBER_2' and x['source']=='CONFINE' else x['es']
  results.append(dict(asset=n,source=x['source'],text=es,formerly=x['es'],slot=x['slot'],before=before,after=after,margins=[after[1],h-after[3]],changed=bool(np.any(roi!=old[t:v,l:r]))))
 assert np.array_equal(a[~allowed],old[~allowed])
 if not np.array_equal(old,a):
  modified.write_bytes(strict_native(b,a));Image.fromarray(p[a],'RGBA').save(B/'preview'/f'{n}.png')
# Correct A13 audit metadata for the existing A06 CONFINE correction.
for x in rows:
 if x['asset']=='NUMBER_2' and x['source']=='CONFINE':x['es']='CONFINAR'
# Carry all prior exact slots, replace only updated labels with those measured today.
by={(x['asset'],tuple(x['slot'])):x for x in results}
for x in rows:
 k=x['asset'],tuple(x['slot'])
 if k in by:
  y=by[k];x.update(es=y['text'],before=y['before'],after=y['after'],shift_y=(y['after'][1]+y['after'][3]-y['before'][1]-y['before'][3])/2,status='A14_native_verified')
(B/'CENTER_A14.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(B/'GRAPHICS_A14.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('actual atlas slots',len(results),'changed',sum(x['changed'] for x in results),'float labels',[x['text'] for x in results if x['asset']=='ANM0000@1ff60'])
