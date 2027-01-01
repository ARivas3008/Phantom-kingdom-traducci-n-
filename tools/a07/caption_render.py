"""Native 4bpp subtitles: 10x typography; original frame layout, native CLUT.
Run against the user's original JP ISO and the cumulative A06 ISO."""
from pathlib import Path
import sys,struct,json,math,collections
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from imy_a07 import plane,encode
from inspect_caption import inspect,blocks,B,W
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,pspfs
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
SERIF='/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'
S=10
def textmask(s,w,h,ink,stretch=1.7,font=FONT,align='center'):
 im=Image.new('L',(w*S,h*S))
 if not s:return im
 f=ImageFont.truetype(font,200);box=f.getbbox(s)
 a=Image.new('L',(box[2]-box[0]+8,box[3]-box[1]+8));ImageDraw.Draw(a).text((4-box[0],4-box[1]),s,font=f,fill=255)
 a=a.crop(a.getbbox()); tw=max(1,min(w-6,round(ink*a.width/a.height*stretch)))
 a=a.resize((tw*S,ink*S),Image.Resampling.LANCZOS)
 x={'center':(im.width-a.width)//2,'right':im.width-a.width-2*S,'left':2*S}[align]
 im.paste(a,(x,(im.height-a.height)//2));return im
def quant(m,clut,stroke=1.6):
 # Premultiplied native palette matching. The antialias for black outline and
 # white centre is represented in the actual animation CLUT, not RGB import.
 w,h=m.width//S,m.height//S
 a=np.asarray(m.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255
 if stroke:
  from scipy.ndimage import maximum_filter
  outer=Image.fromarray(maximum_filter(np.asarray(m),size=2*round(stroke*S)+1))
  alpha=np.asarray(outer.resize((w,h),Image.Resampling.LANCZOS),dtype=np.float32)/255
  rgb=np.repeat(a[:,:,None],3,axis=2)*255
 else:
  alpha=a;rgb=alpha[:,:,None]*np.ones((1,1,3),np.float32)*255
 pal=clut.astype(np.float32);p=pal[:,:3]*(pal[:,3:]/255)
 err=((rgb[:,:,None,:]-p[None,None,:,:])**2).sum(axis=3)*.42+((alpha[:,:,None]*255-pal[None,None,:,3])**2)*1.8
 return err.argmin(axis=2).astype(np.uint8)
def palette_default():
 return np.array([[0,0,0,x] for x in [0,15,41,73,123,189,255]]+[[x,x,x,255] for x in [33,66,90,123,156,189,222,247,255]],dtype=np.uint8)
def meta(b,p):
 # Prefer a direct animation block. Additional headers can contain padding
 # between the ID list and first real animation block.
 try:
  s,t,i,r,m,ofs=inspect(b,p);q=s+16
  return q,t,i,[(int(x,16),v) for x,v in r],m,ofs
 except:pass
 for q in range(p//16*16-16,max(0,p-0x40000)-1,-16):
  if q+32>p:continue
  m=struct.unpack_from('<8H4I',b,q)
  if not(0<m[0]<5000 and 0<m[3]<50 and 32<m[8]<=m[9]<m[10]<m[11]<=p-q):continue
  a=q+m[11]
  if b[a:a+4]!=b'IMY\x00':continue
  end=q-16+struct.unpack_from('<I',b,q-16)[0]
  if not p<end<=len(b):continue
  ofs=[t for t in range(a,end,16) if b[t:t+4]==b'IMY\0']
  if p not in ofs:continue
  i=ofs.index(p);r=[(t,struct.unpack_from('<8H4h',b,t)) for t in range(q+m[9],q+m[10]-23,24)]
  return q,end,i,[(t,v) for t,v in r if v[1]&255==i],m,ofs
 return None
def fallback_rows(b,p,gi,n):
 if gi in (37,38):
  # Secondary sequence after the ordinary animation header. Texture descriptor
  # references are shared with the preceding subtitle sequences.
  first=p if gi==37 else p-0x4aa0
  if b[first:first+4]!=b'IMY\0':return []
  idx=gi-37
  out=[]
  for off in range(first-0x180,first-64,2):
   r=struct.unpack_from('<8H4h',b,off)
   if r[0]==0 and r[1]==idx and r[2]==0 and r[4]==512 and r[5]==24 and r[6]==50 and r[7]==100 and r[11]==128:
    out.append((off,r))
  return out
 return []
def clut_for(b,p,mi,gi):
 if mi:
  q,t,i,r,m,ofs=mi
  # Most captions use palette 0; location sprites use palette 1.
  off=q+m[10]+(64 if gi in (7,8) else 0)
  return np.frombuffer(b[off:off+64],np.uint8).reshape(16,4).copy()
 if gi in (37,38):
  off=(p if gi==37 else p-0x4aa0)-64
  return np.frombuffer(b[off:off+64],np.uint8).reshape(16,4).copy()
 return palette_default()
def render(b,p,gi,txt,scale=1.0):
 a,oldend=plane(b[p:]);h,w=a.shape;mi=meta(b,p);clut=clut_for(b,p,mi,gi)
 recs=mi[3] if mi else fallback_rows(b,p,gi,len(txt));hq=Image.new('L',(w*S,h*S));out=np.zeros_like(a)
 changed=[]
 def line(s,x,y,ww,hh,ink=16,stretch=1.7,stroke=1.5,align='center',font=FONT,custom=None):
  assert x+ww<=w and y+hh<=h,(gi,x,y,ww,hh)
  high=textmask(s,ww,hh,max(6,round(ink*scale)),stretch,font=font,align=align)
  hq.paste(high,(x*S,y*S))
  if custom is None:native=quant(high,clut,stroke*scale)
  else:
   v=np.asarray(high.resize((ww,hh),Image.Resampling.LANCZOS),np.float32)/255
   pal=clut[:,3].astype(float)/255;inds=np.array(custom)
   native=inds[np.abs(v[:,:,None]-pal[inds][None,None,:]).argmin(axis=2)]
  out[y:y+hh,x:x+ww]=native
 def edit(off,delta,val,signed=False):
  struct.pack_into('<h' if signed else '<H',b,off+delta,val);changed.append((hex(off+delta),val))
 if gi in (7,8):
  # Reuse both original palette and plaque; expand UV only, never background.
  assert recs
  print('location palette',gi,clut.tolist())
  # Original letters occupy black/navy index with antialias in nearby entries.
  inds=sorted(set(int(v) for v in np.unique(a)))
  print('loc indices',inds)
  width=240 if gi==7 else 216
  line(txt[0],0,0,width,32,17 if gi==7 else 16,1.0,0,font=SERIF,custom=inds)
  off,r=recs[0];edit(off,8,width);edit(off,16,0,True)
  for off,r in recs[1:]:
   for k,v in ((4,255),(6,127),(8,1),(10,1),(16,0)):edit(off,k,v)
 elif gi in (16,24):
  out=a.copy()
  # Digit cells are independent animated sprites. Preserve them exactly.
  ys=[0,24] if gi==16 else [0]
  for y in ys:
   line('Me quedan' if gi==16 else 'Para restaurar mi Inframundo faltan',0,y,366,24,15,1.55,1.5,'right')
   line('días de vida' if gi==16 else 'mundos',390,y,122,24,14,1.4,1.2,'left')
 elif gi==27:
  assert len(recs)==25
  for i,rr in enumerate((recs[:11],recs[11:])):
   seg=40 if i==0 else 32;total=len(rr)*seg
   hi=textmask(txt[i],total,24,max(7,round(16*scale)),1.55)
   native=quant(hi,clut,1.5*scale)
   for j,(off,r) in enumerate(rr):
    x,y,ww,hh=r[2:6];assert ww>=seg and hh==24
    out[y:y+24,x:x+seg]=native[:,j*seg:(j+1)*seg]
    hq.paste(hi.crop((j*seg*S,0,(j+1)*seg*S,24*S)),(x*S,y*S))
    edit(off,8,seg);edit(off,16,round((j*seg+seg/2-total/2)*.5),True)
 else:
  # Row from UV, not image order; preserves deliberate gaps and timings.
  r=[(off,v) for off,v in recs if v[2]==0 and v[4]==512 and v[5] in (16,24,32)]
  ys=[(v[3],v[5]) for off,v in r]
  if len(ys)!=len(txt):
   if gi==19:ys=[(0,32),(64,32)]
   elif gi==23:ys=[(24*i,24) for i in range(len(txt))]
   else:ys=[(24*i,24) for i in range(len(txt))]
  # Split slots in native animation placed on the same screen line: when
  # Spanish uses one line, centre it and leave the second sprite transparent.
  if len(r)==len(txt):
   for j,(off,v) in enumerate(r):
    if txt[j] and v[8] and ((j+1<len(r) and not txt[j+1] and r[j+1][1][9]==v[9]) or abs(v[8])<=2):
     edit(off,16,0,True)
  for i,(s,(y,hh)) in enumerate(zip(txt,ys)):
   ink=11 if hh==16 else (23 if hh==32 else 16)
   if gi in (33,34):line(s,0,y,512,hh,ink,1.7,0)
   else:line(s,0,y,512,hh,ink,1.7,1.5,font=SERIF if gi==19 else FONT)
 # Preserve all palette bytes (the palette lives outside the IMY).
 enc=encode(b[p:],out)
 return enc,hq,out,oldend,mi,changed,clut
def main():
 gs=json.loads((B/'CAPTION_UNIQUE.json').read_text());ts=json.loads((B/'caption_text_es.json').read_text())
 by_asset=collections.defaultdict(list)
 for g in gs:
  if str(g['id']) in ts:
   for c in g['copies']:by_asset[c['asset']].append((g['id'],int(c['offset'],16),c['encoded_bytes']))
 basefile=W/'v9/Phantom_Kingdom_A06_JP_ES_Experimental.iso'
 with basefile.open('rb') as f:
  _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(z);ent=pspfs(data)
  master=[];fail=[];nn=0
  for nm,items in sorted(by_asset.items()):
   o,z=ent[nm];b=bytearray(data[o:o+z]);source=bytes(b);pending=[]
   for gi,p,oldlen in sorted(items,key=lambda x:x[1]):
    # Find actual native span from aligned consumed stream length. Allow an
    # extra alignment gap only where bytes are demonstrably zero.
    a,e=plane(b[p:]);assert e==oldlen,(nm,gi,e,oldlen)
    cap=(e+15)//16*16
    if any(b[p+e:p+cap]):cap=e
    for scale in (1,.94,.88,.81,.74,.68):
     tmp=bytearray(b);enc,hq,out,old,mi,changes,clut=render(tmp,p,gi,ts[str(gi)],scale)
     if len(enc)<=cap:break
    if len(enc)>cap:
     # Do not shrink typography further; only ordinary last textures can
     # enlarge safely. The parent block size is updated after processing.
     if mi and mi[5][-1]==p and mi[1]==p+cap:
      pending.append((p,cap,enc,mi[0]-16));b=tmp
     else:
      fail.append({'asset':nm,'id':gi,'offset':hex(p),'encoded':len(enc),'capacity':cap});print('FAIL',fail[-1]);continue
    else:b=tmp;b[p:p+cap]=enc.ljust(cap,b'\0')
    if not np.array_equal(plane(enc)[0],out):raise AssertionError('roundtrip')
    if gi not in [r['id'] for r in master]:
     hq.save(B/'hq'/f'caption_{gi:02}.png')
     Image.fromarray(clut[out],'RGBA').save(B/'preview'/f'caption_{gi:02}.png')
    master.append({'id':gi,'asset':nm,'offset':hex(p),'encoded_bytes':len(enc),'capacity':cap,'native_scale':scale,'metadata_changes':changes,'text':ts[str(gi)]})
    nn+=1;print('OK',nm,gi,hex(p),len(enc),cap,'scale',scale,flush=True)
   # Reverse insertion order keeps preceding offsets stable, including block
   # size fields. There are no global pointers in the block directory.
   for p,cap,enc,s in sorted(pending,reverse=True):
    r=enc.ljust((len(enc)+15)//16*16,b'\0');delta=len(r)-cap
    struct.pack_into('<I',b,s,struct.unpack_from('<I',b,s)[0]+delta)
    b[p:p+cap]=r
   if b!=source:(B/'native'/nm).write_bytes(b)
  (B/'CAPTION_MASTER_A07.json').write_text(json.dumps(master,ensure_ascii=False,indent=2))
  (B/'CAPTION_FAILURES_A07.json').write_text(json.dumps(fail,ensure_ascii=False,indent=2))
  print('DONE',nn,'failed',len(fail))
if __name__=='__main__':main()
