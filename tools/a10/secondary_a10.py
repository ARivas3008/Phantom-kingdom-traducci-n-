"""Inpaint only ink, retaining local pixels, then use fixed-cap native typography."""
from pathlib import Path
import sys, json
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v9'),str(W/'game_script_v2/tools')]
import numpy as np
from PIL import Image
from scipy.ndimage import convolve,distance_transform_edt,binary_dilation,maximum_filter
from scipy.spatial import cKDTree
from imy_native import unpack,compress,image
from secondary_graphics import quant
from typography import fixed,REG,SERIF,FONT,S
from extract_game_script import iso_files,pspfs,dsarc
base=W/'v10/Phantom_Kingdom_A09_JP_ES_Experimental.iso'
with base.open('rb') as f:
 _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(z)
ent=pspfs(data)
def get(n):
 o,z=ent[n];return data[o:o+z]
def reconstruct(a,p,box,mask,allowed):
 x,y,z,t=box;orig=a[y:t,x:z];rgb=p[orig,:3].astype(float)
 k=np.array([[0,.25,0],[.25,0,.25],[0,.25,0]])
 nearest=distance_transform_edt(mask,return_distances=False,return_indices=True)
 v=rgb.copy();v[mask]=rgb[tuple(nearest)][mask]
 for _ in range(200):
  for ch in range(3):v[:,:,ch][mask]=convolve(v[:,:,ch],k,mode='nearest')[mask]
 out=orig.copy();_,ii=cKDTree(p[allowed,:3]).query(v[mask]);out[mask]=allowed[ii]
 assert (out[~mask]==orig[~mask]).all()
 return out
def composite(bg,p,mask,fg,shadow=None,stroke=0):
 h,w=bg.shape
 rgba=image(bg,p);full=Image.new('RGBA',mask.size)
 if shadow:
  outer=Image.fromarray(maximum_filter(np.asarray(mask),size=2*round(stroke*S)+1))
  layer=Image.new('RGBA',mask.size,shadow);layer.putalpha(outer);full.alpha_composite(layer)
 layer=Image.new('RGBA',mask.size,fg);layer.putalpha(mask);full.alpha_composite(layer)
 low=full.resize((w,h),Image.Resampling.LANCZOS);rgba.alpha_composite(low)
 out=quant(rgba,p)
 out[np.asarray(low)[:,:,3]==0]=bg[np.asarray(low)[:,:,3]==0]
 return out,full
def store(n,b,a,p):
 enc=compress(b,a);aa,pp=unpack(enc);assert (aa==a).all() and (pp==p).all()
 (B/'native'/n).write_bytes(enc);image(a,p).save(B/'preview'/(n+'.png'))
 print(n,len(b),len(enc))
orig=(W/'v9/original/CGMODE1_01.IMY').read_bytes();a,p=unpack(orig);b=get('CGMODE1_01.IMY');out,pp=unpack(b);assert np.array_equal(p,pp)
# Revert A06 cloned bands. Original surrounding pixels are never resampled.
for name,box in [('Ilustrador:',(84,243,163,260)),('Avance',(371,64,415,87))]:
 x,y,z,t=box;sub=a[y:t,x:z];rgb=p[sub,:3].astype(int)
 if name.startswith('Ilus'):
  mask=sub<183
  allowed=np.unique(sub[~mask]);m=fixed(name,z-x,t-y,9,SERIF,1.,'left',baseline=11,pad=2)
  fg=(5,5,4,255);shadow=None;stroke=0
 else:
  # Gold lettering and dark drop shadow, not the parchment shades.
  mask=((rgb[:,:,0]-rgb[:,:,2]>75)&(rgb[:,:,1]-rgb[:,:,2]>65)) | (sub==71) | (sub==92)
  # Restrict to original lettering (isolated dark background outside remains).
  mask=binary_dilation(mask,iterations=2)
  allowed=np.unique(a[64:87,416:460]);m=fixed(name,z-x,t-y,9,SERIF,1.,'center',baseline=14,pad=1)
  fg=(255,230,88,255);shadow=(57,56,57,255);stroke=.75
 bg=reconstruct(a,p,box,mask,allowed)
 v,hi=composite(bg,p,m,fg,shadow,stroke);out[y:t,x:z]=v
 image(bg,p).save(B/'preview'/('clean_'+name.replace(':','')+'.png'))
 hi.save(B/'hq'/(name.replace(':','')+'.png'))
 print(name,'restored pixels',mask.sum(),'of',mask.size)
# Gallery actions: same sans face, cap height and baseline (including accented Página).
for text,box in [('Elegir',(424,255,484,277)),('Aceptar',(424,279,484,300)),('Página',(424,302,484,324)),('Volver',(424,326,484,349))]:
 x,y,z,t=box
 bg=np.zeros((t-y,z-x),dtype=np.uint8)
 mask=fixed(text,z-x,t-y,9,FONT,1.,'left',baseline=14,pad=2)
 v,hi=composite(bg,p,mask,(254,253,254,255),(0,0,0,170),.5)
 out[y:t,x:z]=v;hi.save(B/'hq'/('gallery_'+text+'.png'))
store('CGMODE1_01.IMY',b,out,p)
# Navigation labels: use transparent original palette, same font and baseline.
n='CGMODE2_01.IMY';b=get(n);a,p=unpack(b);orig,_=unpack((W/'v9/original'/n).read_bytes())
for text,box in [('Volver',(3,85,47,108)),('Sig.',(49,85,95,108))]:
 x,y,z,t=box;sub=orig[y:t,x:z].copy()
 # The source letters have red glow over transparent background; palette 100 is transparent.
 bg=np.full_like(sub,100);m=fixed(text,z-x,t-y,10,SERIF,1.,'center',baseline=15)
 v,hi=composite(bg,p,m,(255,255,255,255),(114,1,1,191),.65)
 a[y:t,x:z]=v;hi.save(B/'hq'/(text+'.png'))
store(n,b,a,p)
# Both save cards: same original flat gray/white board, same font cap and left edge.
for n,txt in [('NODATA','DATOS NUEVOS'),('SAVE','DATOS GUARDADOS')]:
 im=Image.open(W/'v9/original'/f'{n}.PNG').convert('RGB');old=np.asarray(im).copy()
 x,y,z,t=3,65,141,80;bg=Image.new('RGB',(z-x,t-y),im.getpixel((140,79)))
 m=fixed(txt,z-x,t-y,9,SERIF,1.,'left',baseline=11,pad=2)
 mm=m.resize(bg.size,Image.Resampling.LANCZOS);bg.paste((0,0,0),(0,0,z-x,t-y),mm);im.paste(bg,(x,y))
 assert np.array_equal(np.asarray(im)[:65],old[:65])
 im.save(B/'native'/f'{n}.PNG',optimize=True);im.save(B/'preview'/f'{n}.png');m.save(B/'hq'/f'{n}.png')
