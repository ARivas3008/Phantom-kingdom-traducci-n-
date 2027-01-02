"""A16 native raster typography: family-level cap height, tracking and width;
no per-word stretching and no changes outside the documented UV rectangles."""
from read_graphics import *
from PIL import ImageDraw,ImageFont,ImageChops
from scipy.ndimage import maximum_filter
from graphic_labels import quantize,alpha_layer
from functools import lru_cache
import math, unicodedata
S=10
F=Path('/usr/share/fonts/opentype/urw-base35')
fonts={'serif':'NimbusRoman-Bold.otf','sans':'NimbusSans-Bold.otf','narrow':'NimbusSansNarrow-Bold.otf','italic':'NimbusRoman-BoldItalic.otf'}
def bbox(a,bg):
 y,x=np.where(a!=bg)
 return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None
def outline(m,r):return Image.fromarray(maximum_filter(np.asarray(m),size=2*round(r*S)+1)) if r else m
@lru_cache(None)
def font(style,cap):
 p=F/fonts[style];f=ImageFont.truetype(str(p),150)
 height=f.getbbox('H',anchor='ls')[3]-f.getbbox('H',anchor='ls')[1]
 return ImageFont.truetype(str(p),round(150*cap*S/height))
@lru_cache(None)
def natural(text,style,cap,tracking):
 f=font(style,cap); full=Image.new('L',(math.ceil(f.getlength(text)+len(text)*tracking*S+12*S),round((cap+16)*S)));baseline=round((cap+6)*S)
 previous='';x=4*S
 for c in text:
  if previous:x+=f.getlength(previous+c)-f.getlength(previous)-f.getlength(c)
  if c!=' ':
   ch='!' if c=='¡' else c
   l,t,r,b=f.getbbox(ch,anchor='ls')
   if r>l and b>t:
    m=Image.new('L',(r-l,b-t));ImageDraw.Draw(m).text((-l,-t),ch,font=f,anchor='ls',fill=255)
    bb=m.getbbox()
    if bb:
     m=m.crop(bb);top=t+bb[1];left=l+bb[0]
     # Exact common cap-body height and baseline for non-accented capitals/digits.
     # Accented glyphs retain marks; inverted punctuation is the rotated native exclamation.
     if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!¡':
      m=m.resize((m.width,round(cap*S)),Image.Resampling.LANCZOS);top=-round(cap*S)
     if c=='¡':m=m.transpose(Image.Transpose.ROTATE_180)
     gx,gy=round(x+left),baseline+top
     full.paste(ImageChops.lighter(full.crop((gx,gy,gx+m.width,gy+m.height)),m),(gx,gy))
  x+=f.getlength('!' if c=='¡' else c)+tracking*S;previous=c
 return full.crop(full.getbbox())
def config(x):
 n=x['asset'];l,t,r,b=x['slot'];h=b-t;w=r-l;s=x['source'];q=x['text'];left=None;stroke=.55;fg=15;edge=1;outer=None;bg=None;style='narrow';track=.22
 if n=='MES_MJ':return ('banner','serif',30,.65,2,15,10,8,0,None)
 if n=='NUMBER_2':return ('number','narrow',6,.15,.45,14,4,None,8,x['after'][0])
 if n=='ICON':return ('icon'+str(h),'narrow',5 if h==7 else 6,.2,0,15,None,None,None,0)
 if n=='SYS5':return ('names','sans',12,.45,1.25,15,8,3,0,17)
 if n=='SYS4':return ('points','sans',20,.4,1.2,15,5,None,0,None)
 if n=='SYS3':return ('battleHUD','narrow',8,.18,.8,15,7,None,0,None)
 if n in ('SYS1','SYS_ICON'):
  if s=='Now Loading':return ('loading','italic',11,.25,.75,15,1,None,0,x['after'][0])
  if s=='Level UP':return ('largelevel','italic',19,.45,1.1,15,1,None,0,None)
  if s in ('Skill','Status','Get','Item'):return ('menuhead','sans',10,.25,.7,12,1,None,0,x['after'][0])
  if s in ('Guard Skill','Turn Order'):return ('largerHUD','narrow',9,.25,.65,15,1,None,0,x['after'][0])
  if s=='Miss':return ('miss','italic',9,.25,.65,15,1,None,0,x['after'][0])
  if h==13:return ('stealHUD','narrow',9,.2,.6,15,1,None,0,x['after'][0])
  if h==10:return ('changeHUD','narrow',7,.2,.5,15,1,None,0,None)
  return ('HUDsmall','narrow',6,.2,.45,15,1,None,0,x['after'][0])
 o=n.split('@')[1]
 if o=='1ff60':
  cap=9 if h>=12 else (7 if h>=10 else h-3)
  compact=cap==9 and q in ('LEVANTAR','ENTRAR')
  return ('float'+str(cap)+('compact' if compact else ''),'narrow' if compact or cap<9 else 'sans',cap,.18,0,None,None,None,None,None)
 if o=='2e800':return ('summon','sans',54,.8,2,25,8,None,0,None)
 if o=='13750':
  if q in ('¡SÍ!','¡NO!'):return ('yesno','sans',10,.25,.65,15,7,None,0,None)
  if q=='MANÁ +':return ('mana','sans',8,.25,.8,15,10,None,0,None)
  if q=='FALLO AL ROBAR':return ('microaction','narrow',5,.15,0,4,None,None,0,None)
  if q=='¡DENTRO!':return ('microaction','narrow',5,.15,0,4,None,None,1,None)
  if q=='¡REVISAR!':return ('microaction','narrow',5,.15,.35,15,6,None,0,None)
  if q=='Nivel +':return ('levelUp','serif',20,.35,1.4,15,10,None,0,None)
  if q=='¡FUERA!':return ('outside','sans',23,.45,1.5,15,8,None,0,None)
  if q in ('SIN','DATOS'):return ('microaction','narrow',5,.15,0,14,None,None,15,None)
  if q=='ENTRA':return ('microaction','narrow',5,.15,0,15,None,None,1,None)
  return ('tinyaction'+str(h),'narrow',h-3,.12,0,15,None,None,1,None)
 if o=='16a50':
  if q=='Presenta':return ('presents','serif',12,.4,.7,15,7,None,0,None)
  return ('levelchange','serif',16,.35,1,15,10,None,0,None)
 if o=='19f00':
  if h>=20:return ('emotion','sans',11,.2,.7,15,7,None,0,None)
  if q=='REVISAR':return ('microcheck','narrow',4,.12,0,11,None,None,1,None)
  if q in ('LLAVE','JEFE'):return ('keys','narrow',6,.15,0,1,None,None,6,None)
  if q.endswith('TURNO'):return ('microturn','narrow',5,.12,0,15 if q[0] in '123' else 7,None,None,7 if q[0] in '123' else 1,None)
  if q=='INVOCAR':return ('tinyaction7','narrow',4,.12,0,1,None,None,None,None)
  return ('tinyaction7','narrow',4,.12,0,1,None,None,15,None)
 raise ValueError(x)
# Precompute a single horizontally proportional scale per family.
groups=collections.defaultdict(list)
for x in rows:
 c=config(x);x['config']=c;groups[c[0]].append(x)
scales={}
for name,items in groups.items():
 s=1.
 for x in items:
  fam,sty,cap,tr,st,fg,ed,out,bg,left=x['config'];l,t,r,b=x['slot'];w=r-l
  # Reserve real left/right padding and anti-alias/outline.
  extra=math.ceil(st)+1;avail=w-(left if left is not None else extra)-extra
  if name=='banner':avail=w-8
  s=min(s,avail*S/natural(x['text'],sty,cap,tr).width)
 scales[name]=s
print('families',scales,flush=True)
results=[];anout=bytearray(an)
for n in sorted({x['asset'] for x in rows}):
 b=resources[n];a,_=plane(b);old=a.copy();pal=struct.unpack_from('<H',b,14)[0];p=np.frombuffer(b[32:32+4*pal],np.uint8).reshape(-1,4);allowed=np.zeros(a.shape,bool)
 for i,x in enumerate(y for y in rows if y['asset']==n):
  l,t,r,v=x['slot'];roi=a[t:v,l:r];h,w=roi.shape
  assert not allowed[t:v,l:r].any(),(n,x)
  allowed[t:v,l:r]=True
  fam,sty,cap,tr,st,fg,ed,outer,bg,left=x['config']
  if bg is None:bg=int(collections.Counter(roi.ravel()).most_common(1)[0][0])
  if fg is None:fg=1 if bg==15 else 15
  before=bbox(roi,bg)
  m=natural(x['text'],sty,cap,tr);m=m.resize((max(1,round(m.width*scales[fam])),m.height),Image.Resampling.LANCZOS)
  full=Image.new('L',(w*S,h*S))
  pad=round(st*S)
  # Preserve accents & descenders; if a mixed-case glyph has overshoots, center the full optical ink.
  assert m.height+2*pad<=h*S,(n,x['text'],m.height,h*S,pad)
  xx=(w*S-m.width)//2 if left is None else left*S+pad
  yy=(h*S-m.height)//2
  full.paste(m,(xx,yy))
  if pal:
   # Compose only the palette's original transparent/opaque colors.
   if n=='ICON':
    hi=Image.new('RGBA',full.size,tuple(p[bg]));alpha_layer(hi,full,p[fg]);ids=sorted(set([bg,fg]+[int(j) for j in np.unique(roi)]))
   else:
    hi=Image.new('RGBA',full.size)
    if n=='MES_MJ':
     for rr,col in [(2,8),(1.35,10),(.5,12)]:alpha_layer(hi,outline(full,rr),p[col])
    else:
     if outer is not None:alpha_layer(hi,outline(full,st+.5),p[outer])
     if ed is not None:alpha_layer(hi,outline(full,st),p[ed])
    alpha_layer(hi,full,p[fg])
    ids=[8,4,7,12,14,15] if n=='NUMBER_2' else list(range(16))
    if n=='SYS1' and h<=10:ids=[0,1,13,15]
    if n=='SYS_ICON' and h<=10:ids=[0,1,14,15]
    if n=='SYS_ICON' and fam=='menuhead':ids=[0,1,12]
   lo=hi.resize((w,h),Image.Resampling.LANCZOS);q=quantize(lo,p,ids)
   if n!='ICON':q[np.asarray(lo)[:,:,3]<18]=bg
  else:
   hi=full
   f=np.asarray(full.resize((w,h),Image.Resampling.LANCZOS),dtype=float)/255
   if ed is not None:
    g=np.asarray(outline(full,st).resize((w,h),Image.Resampling.LANCZOS),dtype=float)/255
    val=(bg+(ed-bg)*g)*(1-f)+fg*f
    ids=np.array(sorted(set([bg,ed,fg]+[int(j) for j in np.unique(roi)])),np.uint8)
   else:
    val=bg+(fg-bg)*f
    ids=np.array(sorted(set([bg,fg]+[int(j) for j in np.unique(roi)])),np.uint8)
   q=ids[np.abs(val[:,:,None]-ids).argmin(axis=2)]
  bb=bbox(q,bg);assert bb,(n,x)
  # Native raster centering, including visible antialias and outlines.
  shift=(h-(bb[3]-bb[1])+1)//2-bb[1]
  if shift:
   block=q[bb[1]:bb[3]].copy();q[:]=bg;q[bb[1]+shift:bb[3]+shift]=block
  roi[:]=q;after=bbox(q,bg);fill=bbox(q,fg) # actual fill corrected below
  ys,xs=np.where(q==fg);ink=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None
  assert abs(after[1]-(h-after[3]))<=1
  hi.save(B/'hq'/f'{n.replace("@","_")}_{i:02}.png')
  results.append(dict(asset=n,source=x['source'],text=x['text'],slot=x['slot'],family=fam,font=sty,cap_px=cap,tracking_px=tr,horizontal_scale=scales[fam],before=before,after=after,fill_bounds=ink,margins=[after[1],h-after[3]],changed=bool(np.any(roi!=old[t:v,l:r])),native_bpp=b[11],bg=bg))
 assert np.array_equal(a[~allowed],old[~allowed])
 out=encode(b,a);assert np.array_equal(plane(out)[0],a);assert out[32:32+pal*4]==b[32:32+pal*4]
 if n.startswith('ANM'):
  o=int(n.split('@')[1],16);end=caps[o];assert len(out)<=end-o,(n,len(out),end-o);anout[o:end]=out.ljust(end-o,b'\0')
 else:(B/'native'/f'{n}.IMY').write_bytes(out)
 (Image.fromarray(p[a],'RGBA') if pal else Image.fromarray(np.uint8(a*17 if a.max()<=15 else a),'L')).save(B/'preview'/f'{n.replace("@","_")}_after.png')
 print(n,len(out),'slots',sum(x['asset']==n for x in results),flush=True)
(B/'native/ANM0000.DAT').write_bytes(anout)
(B/'GRAPHICS_A16.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('PASS',len(results),'changed',sum(x['changed'] for x in results),flush=True)
