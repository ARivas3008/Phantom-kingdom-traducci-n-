"""Compose text at 10x then reduce to original pixel/CLUT geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,struct,json,collections,sys
from scipy.ndimage import maximum_filter
from scipy.spatial import cKDTree
from imy_native import *
B=Path(__file__).resolve().parent;S=10
F=Path('/usr/share/fonts/opentype/urw-base35')
MASTER=[]
def master(text,w,h,font='NimbusSans-Bold.otf',fg=(255,255,255,255),outline=None,stroke=0,center=True,ink_h=None):
 f=ImageFont.truetype(str(F/font),200)
 bb=f.getbbox(text);m=Image.new('L',(bb[2]-bb[0]+4,bb[3]-bb[1]+4));ImageDraw.Draw(m).text((2-bb[0],2-bb[1]),text,font=f,fill=255);m=m.crop(m.getbbox())
 pad=max(1,int(stroke+0.7));hh=min(h-2*pad,ink_h or h);ww=min(w-2*pad,round(hh*m.width/m.height));assert min(ww,hh)>0
 m=m.resize((ww*S,hh*S),Image.Resampling.LANCZOS)
 full=Image.new('L',(w*S,h*S));full.paste(m,(((w-ww)//2 if center else pad)*S,((h-hh)//2)*S))
 im=Image.new('RGBA',full.size)
 if outline:
  outer=Image.fromarray(maximum_filter(np.asarray(full),size=2*round(stroke*S)+1))
  l=Image.new('RGBA',full.size,outline);l.putalpha(outer);im.alpha_composite(l)
 l=Image.new('RGBA',full.size,fg);l.putalpha(full);im.alpha_composite(l)
 return im
def quant(im,p,allowed=None):
 # Nearest native CLUT index in premultiplied RGBA; no palette changes.
 arr=np.asarray(im,dtype=np.float32).copy();arr[:,:,:3]*=arr[:,:,3:]/255
 ids=np.array(list(range(len(p))) if allowed is None else allowed)
 cp=p[ids].astype(np.float32);cp[:,:3]*=cp[:,3:]/255
 _,idx=cKDTree(cp).query(arr.reshape(-1,4));return ids[idx].reshape(arr.shape[:2]).astype(np.uint8)
def label(n,a,p,box,src,dst,background,fg,outline=None,stroke=0,font='NimbusSans-Bold.otf',center=True):
 x,y,z,t=box;sub=a[y:t,x:z];assert sub.shape==(t-y,z-x)
 if isinstance(background,int):base=np.full(sub.shape,background,dtype=np.uint8)
 else:base=background.copy();assert base.shape==sub.shape
 high=master(dst,z-x,t-y,font,fg,outline,stroke,center,ink_h=(10 if src in ("選択","決定","ページ送り","戻る","Return","Next","Illustrator :") else (23 if src=="Now Loading" else None)))
 wh=high.resize((z-x,t-y),Image.Resampling.LANCZOS)
 back=image(base,p);back.alpha_composite(wh)
 # Preserve original background indexes exactly where there is no ink.
 out=quant(back,p);newalpha=np.asarray(wh)[:,:,3]
 out[newalpha==0]=base[newalpha==0];sub[:]=out
 nm=f'{n}_{len(MASTER):03d}.png';high.save(B/'hq'/nm)
 MASTER.append({'asset':n,'source':src,'es':dst,'rect':list(box),'master':'hq/'+nm})
def atlas(n,ops):
 b=(B/'original'/f'{n}.IMY').read_bytes();a,p=unpack(b);old=a.copy();mask=np.zeros(a.shape,bool)
 for box,src,dst,bg,fg,ol,stroke,font,center in ops:
  x,y,z,t=box;assert not mask[y:t,x:z].any();mask[y:t,x:z]=True
  label(n,a,p,box,src,dst,bg(a) if callable(bg) else bg,fg,ol,stroke,font,center)
 assert np.array_equal(a[~mask],old[~mask])
 r=compress(b,a);assert np.array_equal(unpack(r)[1],p)
 (B/'native'/f'{n}.IMY').write_bytes(r);image(a,p).save(B/'preview'/f'{n}.png')
 print(n,len(b),len(r),flush=True)
def main():
 # Original parchment and ribbon: use unlettered adjacent strips of the SAME image;
 # no synthesized art or replacement background. Entire edited box is bounded.
 atlas('CGMODE1_01',[
 ((371,64,415,87),'達成','Avance',lambda a:a[64:87,416:460],(255,230,88,255),(57,56,57,255),1,'NimbusRoman-Bold.otf',True),
 ((84,243,163,260),'Illustrator :','Ilustrador:',lambda a:a[243:260,164:243],(5,5,4,254),None,0,'NimbusRoman-Bold.otf',False),
 ((424,255,484,277),'選択','Elegir',0,(254,253,254,255),(0,0,0,170),.5,'NimbusSans-Bold.otf',False),
 ((424,279,484,300),'決定','Aceptar',0,(254,253,254,255),(0,0,0,170),.5,'NimbusSans-Bold.otf',False),
 ((424,302,484,324),'ページ送り','Página',0,(254,253,254,255),(0,0,0,170),.5,'NimbusSans-Bold.otf',False),
 ((424,326,484,349),'戻る','Volver',0,(254,253,254,255),(0,0,0,170),.5,'NimbusSans-Bold.otf',False)
 ])
 # CG2 labels are only the lettering within the red selector tabs; preserve gradient and borders by cloning same-row clean strips.
 atlas('CGMODE2_01',[
 ((3,87,45,106),'Return','Volver',lambda a:np.tile(a[87:106,1:3],(1,21)),(255,255,255,255),None,0,'NimbusRoman-Bold.otf',True),
 ((50,87,93,106),'Next','Sig.',lambda a:np.tile(a[87:106,48:49],(1,43)),(255,255,255,255),None,0,'NimbusRoman-Regular.otf',True)
 ])
 # EBOOT loading graphic (uncompressed dimensions 256x32, original 4-bit CLUT).
 atlas('EBOOT_LOADING',[
 ((35,0,215,32),'Now Loading','Cargando...',13,(255,255,255,255),(255,254,192,123),1,'NimbusRoman-Bold.otf',True)
 ])
 # System save-data PNGs: maintain RGB mode, exact canvas, logo unchanged.
 for n,src,dst in [('NODATA','NEW DATA','DATOS NUEVOS'),('SAVE','SAVE DATA','DATOS GUARDADOS')]:
  im=Image.open(B/'original'/f'{n}.PNG').convert('RGB');old=np.asarray(im).copy()
  box=(3,65,141,80);x,y,z,t=box
  high=master(dst,z-x,t-y,'NimbusRoman-Bold.otf',(0,0,0,255),None,0,False);low=high.resize((z-x,t-y),Image.Resampling.LANCZOS)
  bg=Image.new('RGB',(z-x,t-y),im.getpixel((140,79)));bg.paste(low,(0,0),low);im.paste(bg,(x,y))
  assert np.array_equal(np.asarray(im)[:65],old[:65])
  nm=f'{n}_{len(MASTER):03d}.png';high.save(B/'hq'/nm);MASTER.append({'asset':n,'source':src,'es':dst,'rect':list(box),'master':'hq/'+nm})
  im.save(B/'native'/f'{n}.PNG',optimize=True);im.save(B/'preview'/f'{n}.png')
 (B/'GRAPHICS_MASTER_A06.json').write_text(json.dumps(MASTER,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
