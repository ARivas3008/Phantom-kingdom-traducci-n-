"""Audit A11's patterned labels and update transparent gallery labels only."""
from pathlib import Path
import sys,json,struct,io
import numpy as np
from PIL import Image
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v10'),str(W/'game_script_v2/tools')]
from extract_game_script import iso_files,pspfs,dsarc
from imy_a07 import plane,encode
from scipy.ndimage import distance_transform_edt,convolve,binary_dilation
from scipy.spatial import cKDTree
sys.path.insert(0,str(W/'v9'))
from secondary_graphics import quant
base=W/'v15/Phantom_Kingdom_A15_JP_ES_Experimental.iso'
result=[]
def bb(a):
 y,x=np.where(a);return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
with base.open('rb') as f:
 iso=list(iso_files(f));_,off,n=next(t for t in iso if t[0].endswith('/DATA.DAT'));f.seek(off);d=f.read(n);ent=pspfs(d)
 def get(n):
  o,z=ent[n];return d[o:o+z]
 for name,slots in [('CGMODE1_01',[('Elegir',(424,255,484,277),0),('Aceptar',(424,279,484,300),0),('Página',(424,302,484,324),0),('Volver',(424,326,484,349),0)]),('CGMODE2_01',[('Volver',(3,85,47,108),100),('Sig.',(49,85,95,108),100)])]:
  b=get(name+'.IMY');a,_=plane(b);old=a.copy();allowed=np.zeros_like(a,dtype=bool)
  for text,(x,y,z,t),bg in slots:
   q=a[y:t,x:z];h=t-y;r=bb(q!=bg);shift=(h-(r[3]-r[1])+1)//2-r[1]
   if abs(r[1]-(h-r[3]))<=1:shift=0
   if shift:
    v=q[r[1]:r[3]].copy();q[:]=bg;q[r[1]+shift:r[3]+shift]=v;allowed[y:t,x:z]=True
   rr=bb(q!=bg);assert abs(rr[1]-(h-rr[3]))<=1
   result.append(dict(asset=name,text=text,slot=[x,y,z,t],before=r,after=rr,margins=[rr[1],h-rr[3]],changed=bool(shift)))
  if name=='CGMODE1_01':
   orig,_=plane((W/'v9/original/CGMODE1_01.IMY').read_bytes())
   pp=struct.unpack_from('<H',b,14)[0];p=np.frombuffer(b[32:32+pp*4],np.uint8).reshape(-1,4)
   for title,box in [('Avance',(371,64,415,87)),('Ilustrador:',(84,243,163,260))]:
    x,y,z,t=box;sub=orig[y:t,x:z];rgb=p[sub,:3].astype(float)
    if title.startswith('Ilus'):mask=sub<183;ids=np.unique(sub[~mask])
    else:
     mask=((rgb[:,:,0]-rgb[:,:,2]>75)&(rgb[:,:,1]-rgb[:,:,2]>65))|(sub==71)|(sub==92)
     mask=binary_dilation(mask,iterations=2);ids=np.unique(orig[64:87,416:460])
    nearest=distance_transform_edt(mask,return_distances=False,return_indices=True)
    val=rgb.copy();val[mask]=rgb[tuple(nearest)][mask];k=np.array([[0,.25,0],[.25,0,.25],[0,.25,0]])
    for _ in range(200):
     for ch in range(3):val[:,:,ch][mask]=convolve(val[:,:,ch],k,mode='nearest')[mask]
    back=sub.copy();_,ix=cKDTree(p[ids,:3]).query(val[mask]);back[mask]=ids[ix]
    hi=Image.open(W/'v11/hq'/(title.replace(':','')+'.png')).convert('RGBA')
    lo=hi.resize((z-x,t-y),Image.Resampling.LANCZOS);before=bb(np.array(lo)[:,:,3]>30)
    hy=(t-y-(before[3]-before[1])+1)//2-before[1]
    centered=Image.new('RGBA',hi.size);centered.paste(hi,(0,hy*10));lo=centered.resize((z-x,t-y),Image.Resampling.LANCZOS)
    rgba=Image.fromarray(p[back],'RGBA');rgba.alpha_composite(lo);out=quant(rgba,p)
    out[np.asarray(lo)[:,:,3]==0]=back[np.asarray(lo)[:,:,3]==0]
    a[y:t,x:z]=out;allowed[y:t,x:z]=True
    after=bb(np.array(lo)[:,:,3]>30)
    assert abs(after[1]-(t-y-after[3]))<=1
    centered.save(B/'hq'/('Gallery_'+title.replace(':','')+'.png'))
    result.append(dict(asset=name,text=title,slot=list(box),before=before,after=after,margins=[after[1],t-y-after[3]],changed=True,reason='ink-only reconstruction of original parchment using A10 mask; no cloned rectangle'))
  assert np.array_equal(a[~allowed],old[~allowed])
  pp=struct.unpack_from('<H',b,14)[0];p=np.frombuffer(b[32:32+pp*4],np.uint8).reshape(-1,4)
  if not np.array_equal(a,old):
   v=encode(b,a);assert np.array_equal(plane(v)[0],a) and v[32:32+pp*4]==b[32:32+pp*4]
   (B/'native'/f'{name}.IMY').write_bytes(v)
  Image.fromarray(p[a],'RGBA').save(B/'preview'/f'{name}_after.png')
 # Verify original embedded loading sprite and card labels remain byte-identical.
 _,ep,el=next(t for t in iso if t[0].endswith('/EBOOT.BIN'));f.seek(ep+0x1bda38);b=f.read(1730);a,_=plane(b)
 r=bb(a[:32,35:215]!=13);result.append(dict(asset='EBOOT_LOADING',text='Cargando...',slot=[35,0,215,32],before=r,after=r,margins=[r[1],32-r[3]],changed=False))
 c=dsarc(get('SYS.DAT2'))
 for name,text in [('NODATA.PNG','DATOS NUEVOS'),('SAVE.PNG','DATOS GUARDADOS')]:
  im=Image.open(io.BytesIO(c[name])).convert('RGB')
  assert c[name]==(W/'v11/native'/name).read_bytes()
  result.append(dict(asset=name,text=text,changed=False,reason='A10 shared cap, font and baseline retained; original card background preserved'))
(B/'SECONDARY_A16.json').write_text(json.dumps(result,indent=2,ensure_ascii=False));print(result)
