"""Edit only text zones of the newly decoded 32-bit-command animation atlas."""
from pathlib import Path
import sys,json,struct
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import numpy as np
from imy_a07 import plane,encode,decode
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import dsarc
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
def hi_text(text,w,h,ink_h,spacing=1.4,outline=0):
 scale=10;f=ImageFont.truetype(FONT,180)
 # Individual glyph advance, optically tracked to match the original floating labels.
 widths=[int(f.getlength(c)) for c in text];track=round(180*spacing/10)
 bb=f.getbbox(text);im=Image.new('L',(sum(widths)+track*(len(text)-1)+24,bb[3]-bb[1]+24));d=ImageDraw.Draw(im)
 x=12
 for c,adv in zip(text,widths):
  d.text((x,12-bb[1]),c,font=f,fill=255);x+=adv+track
 im=im.crop(im.getbbox());target_w=min(w-2,round(ink_h*im.width/im.height))
 im=im.resize((target_w*scale,ink_h*scale),Image.Resampling.LANCZOS);out=Image.new('L',(w*scale,h*scale));out.paste(im,((w*scale-im.width)//2,(h*scale-im.height)//2))
 return out

def main():
 (B/'hq').mkdir(exist_ok=True);(B/'preview').mkdir(exist_ok=True);(B/'native').mkdir(exist_ok=True)
 original=dsarc((W/'start.dec').read_bytes())['ANM0000.DAT']
 a,old_len=plane(original[0x1ff60:]);old=a.copy();mask=np.zeros(a.shape,bool);master=[]
 # Coordinates cover letter pixels ONLY; bars, frames, arrows, numbers and symbols stay intact.
 ops=[
 ((8,2,58,14),'MOVE','MOVER',2,15,10,1.1,0),
 ((70,2,139,14),'ATTACK','ATACAR',2,15,10,1.2,0),
 ((151,2,225,14),'CONFINE','CONFINAR',2,15,10,.8,0),
 ((7,18,68,30),'THROW','LANZAR',2,15,10,1.0,0),
 ((78,18,122,30),'LIFT','ALZAR',2,15,10,.8,0),
 ((136,18,195,30),'MAGIC','MAGIA',2,15,10,1.3,0),
 ((207,18,241,30),'IN','ENTRA',2,15,10,.5,0),
 ((0,33,55,47),'STEAL','ROBAR',0,15,11,1.2,0),
 ((59,33,125,47),'GET IN!','¡DENTRO!',0,15,11,.5,1),
 ((130,33,164,42),'CHECK','VER',0,15,6,1.0,0),
 ((171,34,207,45),'TURN','TURNO',0,15,8,.65,0),
 ((0,49,57,62),'MISS!','¡FALLO!',0,15,11,.8,0),
 ((3,73,45,85),'KEY','LLAVE',15,1,10,.5,0),
 ((51,73,93,85),'BOSS','JEFE',15,1,10,.8,0),
 ((147,77,189,85),'INVITE','INVOCAR',15,1,6,.2,0),
 ((0,89,70,103),'CHECK!','¡REVISAR!',0,15,11,.5,0),
 ((7,114,65,126),'INVITE','INVOCAR',2,15,10,.6,0),
 ]
 for i,(box,src,dst,bg,fg,h,tracking,stroke) in enumerate(ops):
  x,y,z,t=box;assert not mask[y:t,x:z].any();mask[y:t,x:z]=True
  hi=hi_text(dst,z-x,t-y,h,tracking,stroke)
  hi.save(B/'hq'/f'float_{i:02}.png')
  lo=np.asarray(hi.resize((z-x,t-y),Image.Resampling.LANCZOS),np.float32)/255
  if stroke:
   outer=hi.filter(ImageFilter.MaxFilter(21));alpha=np.asarray(outer.resize((z-x,t-y),Image.Resampling.LANCZOS),np.float32)/255
   base=bg+(4-bg)*alpha
  else:base=np.full((t-y,z-x),bg,np.float32)
  val=base+(fg-base)*lo
  levels=np.array(sorted(set([bg,fg]+[round(bg+(fg-bg)*k) for k in (.25,.5,.75)])),dtype=np.uint8)
  a[y:t,x:z]=levels[np.abs(val[:,:,None]-levels).argmin(axis=2)]
  master.append({'rect':box,'source':src,'es':dst,'master':f'hq/float_{i:02}.png','asset':'ANM0000.DAT@0x1ff60'})
 assert np.array_equal(a[~mask],old[~mask])
 enc=encode(original[0x1ff60:],a);assert len(enc)<=0x21c80-0x1ff60,(len(enc),old_len)
 assert np.array_equal(plane(enc)[0],a)
 (B/'native'/'ANM_1ff60.IMY').write_bytes(enc)
 Image.fromarray(np.uint8(a*17),'L').save(B/'preview'/'ANM_1ff60.png')
 Image.fromarray(np.uint8(old*17),'L').save(B/'preview'/'ANM_1ff60_original.png')
 (B/'GRAPHICS_MASTER_A07.json').write_text(json.dumps(master,ensure_ascii=False,indent=2))
 print('labels',len(master),'original',old_len,'new',len(enc))
if __name__=='__main__':main()
