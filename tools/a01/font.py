from pathlib import Path
import json,struct,csv
from PIL import Image,ImageOps
from imy import *
B=Path(__file__).parent
orig=(B/'FONT.BIN').read_bytes()
cnt=struct.unpack_from('<I',orig)[0]; assert cnt==2469
raw=[list(struct.unpack_from('<HBB',orig,4+i*4)) for i in range(cnt)]
index={c:i for i,(c,_,_) in enumerate(raw)}
ims=[pix(unswizzle(decode((B/f'FONT_{i:02d}.IMY').read_bytes()))) for i in range(5)]
def xy(i):return i//576,(i%576%36)*14,(i%576//36)*16
def get(i):
 p,x,y=xy(i);return ims[p].crop((x,y,x+14,y+16))
def put(i,img):
 p,x,y=xy(i);ims[p].paste(img,(x,y))
def getc(c):return get(index[ord(c)])
# Native atlas, no redraw via image generation; all accents are assembled from native glyph pixels.
acc=ImageOps.mirror(getc('`').crop(getc('`').getbbox()))
tilde=getc('~').crop(getc('~').getbbox())
dot=getc('i').crop((1,1,3,3))
mapping={};metrics={}
extra='áéíóúñüÁÉÍÓÚÑÜ¡¿«»A@'
code_index=0
def new_code():
 global code_index
 # F6xx codes appear after the last original F592; no code-page collisions.
 a=0x42+code_index
 if a>=0x7f:a+=1
 code_index+=1
 assert a<=0xfc
 return 0xf600|a
from unicodedata import normalize
for c in extra:
 base=normalize('NFD',c)[0]
 if c in 'A@':
  g=getc(c)
 elif c in '¡¿':
  base={'¡':'!','¿':'?'}[c];g=getc(base);box=g.getbbox()
  g2=Image.new('L',(14,16));ink=ImageOps.flip(g.crop(box));g2.paste(ink,(box[0],1));g=g2
 elif c in '«»':
  base='<' if c=='«' else '>';g=Image.new('L',(14,16));ink=getc(base).crop(getc(base).getbbox())
  # Native chevrons, with one pixel overlap, not anti-aliased re-rendering.
  g.paste(ink,(0,5));g.paste(ink,(max(2,ink.width-2),5))
 else:
  g=getc(base)
  x0,y0,x1,y1=g.getbbox()
  if base=='i':g.paste(0,(0,0,14,4));y0=4
  if c.lower()=='ñ':a=tilde
  elif c.lower()=='ü':
   a=Image.new('L',(5,2));a.paste(dot,(0,0));a.paste(dot,(3,0))
  else:a=acc
  # For capitals preserve baseline and all body pixels. Two top rows can overlap only at row 1;
  # use a compact 1px accent on native row zero plus a second pixel if no body collision.
  if base.isupper():
   top=Image.new('L',(a.width,2))
   if c=='Ñ':top.paste(a.crop((0,0,a.width,2)),(0,0))
   elif c=='Ü':top.paste(a,(0,0))
   else:top.paste(a.crop((0,0,a.width,2)),(0,0))
   a=top
  pos=max(0,(x0+x1-a.width)//2); y=0
  for yy in range(a.height):
   for xx in range(a.width):
    v=a.getpixel((xx,yy))
    if v and not g.getpixel((pos+xx,y+yy)):g.putpixel((pos+xx,y+yy),v)
 if c in '«»':left=0;wid=min(13,g.getbbox()[2])
 else:
  _,left,wid=raw[index[ord(base)]]
  # native crop bounds must include accent pixels
  bbox=g.getbbox();left=min(left,bbox[0]);wid=max(wid,bbox[2]-left)
 code=new_code();i=len(raw);raw.append([code,left,wid]);put(i,g);mapping[c]=code
 metrics[c]={'glyph_index':i,'code':f'{code:04x}','base':base,'left':left,'width':wid,'ink_bbox':g.getbbox()}
# Use approved FontB space=3 px. Engine adds one pixel to native advance (verify via runtime).
donor=json.loads((B.parent/'fontkit/FONTB_METRICAS.json').read_text())
donorwidth={r['char']:r['measure_width_px'] for r in donor['rows']}
# Native table left/width define UV crop, so cannot use arbitrarily narrow donor metrics or clip ink.
# Leave glyph crop unchanged. Native space is blank, safe to reduce width to 2 (3 with 1px spacing).
raw[index[32]][2]=2
for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
 # Preserve the approved A09AZ goal of no excessive space, but never clip native body.
 i=index[ord(c)];b=get(i).getbbox();left=raw[i][1];raw[i][2]=max(b[2]-left, min(raw[i][2],max(2,donorwidth.get(c,raw[i][2])-1)))
new=struct.pack('<I',len(raw))+b''.join(struct.pack('<HBB',*a) for a in raw)
assert all(raw[i][0]<raw[i+1][0] for i in range(len(raw)-1))
(B/'FONT_ES.BIN').write_bytes(new)
out={}
for i in range(5):
 f=B/f'FONT_{i:02d}.IMY';p=f.read_bytes()
 if i==4:
  data=swizzle(unpix(ims[i]));out[f.name]=encode_uncompressed(p,data);assert decode(out[f.name])==data
 else:out[f.name]=p
out['FONT.BIN']=new
old=(B/'FONT.ARC').read_bytes();d=bytearray(old[:28+48*6]);d.extend(bytes(0x20c-len(d)))
for i in range(6):
 p=28+48*i;n=old[p:p+40].split(b'\0')[0].decode();v=out[n]
 while (len(d)-12)%512:d.append(0)
 struct.pack_into('<II',d,p+40,len(v),len(d));d.extend(v)
(B/'FONT_ES.ARC').write_bytes(d)
(B/'FONT_MAP.json').write_text(json.dumps({'custom':{c:f'{v:04x}' for c,v in mapping.items()},'metrics':metrics,'native_entries':cnt,'new_entries':len(raw),'format':'14×16 cells, 36×16 per atlas; native 4bpp swizzle and unchanged palette','donor_reference':'A09AZ FONTB_METRICAS.json; native crop preserved, space adjusted; optical pair runtime hook not yet integrated'},ensure_ascii=False,indent=2))
# preview actual native new atlas, inspect visually.
ims[4].crop((0,0,512,128)).resize((1024,256),Image.Resampling.NEAREST).save(B/'FONT_ES_preview.png')
print('font',len(new),len(d),mapping)
