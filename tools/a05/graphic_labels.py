"""High-resolution text masters → native CLUT indices, never change atlas palette."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from imy_native import *
import json, math
from scipy.ndimage import maximum_filter
B=Path(__file__).resolve().parent
S=10
FONTROOT=Path('/usr/share/fonts/opentype/urw-base35')
fonts={'block':FONTROOT/'NimbusSans-Bold.otf','thin':FONTROOT/'NimbusSansNarrow-Bold.otf','serif':FONTROOT/'NimbusRoman-Bold.otf','italic':FONTROOT/'NimbusRoman-BoldItalic.otf','sansitalic':FONTROOT/'NimbusSans-BoldItalic.otf','normal':FONTROOT/'NimbusRoman-Regular.otf'}
T={}
def add(n,box,jp,es,style='block',bg=0,mode='fit'):
 T.setdefault(n,[]).append((box,jp,es,style,bg,mode))
def row(n,y,items,h=10,style='block',bg=0):
 for x,z,src,dst in items:add(n,(x,y,z,y+h),src,dst,style,bg)
# Label coordinates are native UV slots and never extend into the next label.
for n in ['SYS1','SYS_ICON']:
 for y,src,dst in [(130,'Lv','Nv'),(140,'HP','PV'),(150,'SP','PE'),(160,'ATK','ATQ'),(180,'HIT','PRE'),(200,'NEXT','SIG.')]:
  add(n,(0,y,48,y+9),src,dst)
 for y,src,dst in [(130,'Mv','Mov'),(140,'Jm','Sal'),(170,'Tec','Téc'),(190,'ENTRY','ENTRADA'),(200,'SPEED LIST','ORDEN VEL.'),(214,'STEAL','ROBAR')]:
  add(n,(48,y,140 if y in (190,200,214) else 88,y+ (13 if y==214 else 9)),src,dst)
 for y,src,dst in [(130,'Pow','Pot'),(140,'Len','Alc'),(150,'Siz','Tam'),(160,'Point','Ptos.'),(180,'turn','turno')]:
  add(n,(88,y,140,y+9),src,dst)
 for y,src,dst in [(130,'Lv up!','Nv +'),(140,'HP up!','PV +'),(150,'SP up!','PE +'),(160,'ATK up!','ATQ +'),(170,'DEF up!','DEF +'),(180,'INT up!','INT +'),(190,'TEC up!','TÉC +'),(200,'HIT up!','PRE +'),(210,'RES up!','RES +'),(220,'TEC up!','TÉC +')]:
  add(n,(140,y,224,y+9),src,dst)
 add(n,(0,238,148,256),'Now Loading','Cargando...','italic')
# Upper separate labels in SYS1
for box,src,dst,sty in [
((0,43,62,52),'Level','Nivel','block'),
((63,43,111,52),'ATK','ATQ','block'),
((0,53,48,63),'UP!','SUBE!','block'),
((48,53,124,63),'DOWN!','BAJA!','block'),
((80,66,238,94),'Level UP','Nivel +','italic'),
((128,96,210,112),'Guard Skill','Téc. defensa','block'),
((128,112,242,127),'Turn Order','Orden turnos','block'),
((134,16,208,30),'Miss','Fallo','italic')]:
 add('SYS1',box,src,dst,sty)
# SYS_ICON menu headings
for box,src,dst in [((0,24,64,40),'Info','Info'),((0,40,66,56),'Skill','Técn.'),((0,56,84,72),'Status','Estado'),((88,24,140,40),'Get','Tomar'),((88,40,148,56),'Item','Objeto')]:
 if src!=dst:add('SYS_ICON',box,src,dst,'block')
# Compact monochrome atlas. Transparent index 8; numeric icons and ambiguous O.A/Pr/dm remain native.
N='NUMBER_2'
for y,src,dst in [(10,'LV','NV'),(20,'HP','PV'),(30,'SP','PE'),(40,'ATK','ATQ'),(60,'HIT','PRE'),(80,'NEXT','SIG.')]:
 add(N,(0,y,34,y+9),src,dst,'thin',8)
for y,src,dst in [(10,'Mv','Mov'),(20,'Jm','Sal'),(50,'SPD','VEL'),(70,'TURN ORDER','ORDEN TURNO'),(80,'SPEED LIST','ORDEN VEL.')]:
 add(N,(34,y,112 if y>=70 else 88,y+9),src,dst,'thin',8)
for y,src,dst in [(10,'Pow','Pot'),(20,'Len','Alc'),(30,'Siz','Tam'),(40,'Point','Ptos.'),(60,'turn','turno')]:
 add(N,(88,y,124,y+9),src,dst,'thin',8)
for box,src,dst in [
((158,10,220,19),'STEAL','ROBAR'),((124,30,178,39),'REMOVE','QUITAR'),((178,30,214,39),'MOVE','MOVER'),((214,30,256,39),'STEAL','ROBAR'),
((124,40,176,49),'MANA','MANÁ'),((178,40,214,49),'JUMP','SALTAR'),((214,40,256,49),'GUARD','DEF.'),
((124,50,166,59),'OVER','EXCESO'),((166,50,256,59),'DAMAGE','DAÑO'),((112,70,140,79),'TEC','TÉC'),((140,70,178,79),'THROW','LANZAR'),
((178,70,216,79),'EQUIP','EQUIPO'),((216,70,256,79),'BONUS','BONO'),((112,80,164,89),'CONFINE','INVOCAR'),((164,80,216,89),'ENTRY','ENTRADA'),
((112,90,186,99),'PROTECTION','PROTECC.'),((186,90,224,99),'SKILL','TÉCN.'),((112,100,143,109),'FIRE','FUEGO'),
((143,100,174,109),'WIND','VIENTO'),((174,100,209,109),'ICE','HIELO'),((112,110,160,119),'BEFORE','ANTES'),((160,110,210,119),'AFTER','DESPUÉS')]:
 add(N,box,src,dst,'thin',8)
# Large graphics: same atlas and real UV footprint.
add('SYS3',(0,18,102,30),'TOTAL DAMAGE','DAÑO TOTAL','sansitalic')
add('SYS3',(104,18,146,30),'MOVE','MOVER','sansitalic')
add('SYS3',(0,33,86,46),'SPECIAL HIT!','¡GOLPE ESP.!','italic')
add('SYS4',(136,48,200,80),'SCORE','PUNTOS','block')
add('SYS4',(0,82,46,112),'POP.','POB.','block')
for y,src,dst in [(0,'STAGE START','INICIO DE FASE'),(42,'STAGE CLEAR','FASE SUPERADA'),(84,'GAME OVER','FIN DE PARTIDA'),(127,'PLAYER TURN','TURNO ALIADO'),(169,'ENEMY TURN','TURNO ENEMIGO'),(211,'FIGHT','¡LUCHA!')]:
 add('MES_MJ',(0,y,256,min(256,y+42)),src,dst,'serif')
for y,src,dst in [(0,'ゼタ','Zetta'),(24,'ロザリンド','Rozalin'),(48,'エリス','Eris'),(72,'アレクサンダー','Alexander'),(96,'ミハエル','Michael'),(120,'バビロン','Babylon')]:
 add('SYS5',(0,y,256,y+24),src,dst,'block')
add('NIS_LOGO',(75,120,410,153),'NIPPON ICHI SOFTWARE PRESENTS','NIPPON ICHI SOFTWARE PRESENTA','normal',0)
# A high-res typographic mask, scaled to the actual original ink bounding box.
def mask(text,w,h,font):
 f=ImageFont.truetype(str(fonts[font]),200)
 bb=f.getbbox(text,stroke_width=0);m=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8));d=ImageDraw.Draw(m)
 d.text((4-bb[0],4-bb[1]),text,font=f,fill=255)
 m=m.crop(m.getbbox());return m.resize((max(1,w*S),max(1,h*S)),Image.Resampling.LANCZOS)
def quantize(im,p,indices=None):
 # Premultiplied RGBA distance preserves transparent edges and native palette.
 a=np.array(im,dtype=np.float32);a[:,:,:3]*=a[:,:,3:4]/255
 col=p[:].astype(np.float32);col[:,:3]*=col[:,3:4]/255
 if indices is None:indices=list(range(len(col)))
 q=col[indices];dist=((a[:,:,None,:]-q[None,None,:,:])**2).sum(-1)
 return np.array(indices,dtype=np.uint8)[dist.argmin(-1)]
def alpha_layer(canvas,m,color):
 rgb=Image.new('RGBA',canvas.size,tuple(map(int,color)));rgb.putalpha(m.point(lambda v:int(v*int(color[3])/255)));canvas.alpha_composite(rgb)
def render(n,src,es,style,region,p,bg):
 # Determine real original ink bounds, deliberately preserve all neighboring pixels.
 ys,xs=np.where(region!=bg)
 if not len(xs):raise ValueError((n,src,'empty'))
 x0,y0,x1,y1=int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)
 w,h=x1-x0,y1-y0
 # Understated high-res strokes/outline dimensions in native pixels.
 if n=='MES_MJ': pad=2;edge=2.0;fg=15;ol=10;outer=4
 elif n=='SYS5':pad=1;edge=1.3;fg=15;ol=8;outer=3
 elif n=='SYS4':pad=1;edge=1.2;fg=15;ol=5;outer=None
 elif n=='NIS_LOGO':pad=0;edge=0;fg=253;ol=None;outer=None
 elif n=='SYS3':pad=1;edge=1;fg=15;ol=7;outer=None
 elif n=='NUMBER_2':pad=1;edge=.45;fg=14;ol=4;outer=None
 elif n=='SYS_ICON' and y1<=16 and src in ('Skill','Get','Item','Status'):pad=1;edge=.9;fg=12;ol=1;outer=None
 else:pad=1;edge=.65;fg=15;ol=1;outer=None
 # For small labels sans letter spans preserve natural proportions if shorter;
 # for banner keep full original span unless short translation ("TU TURNO") benefits from normal aspect.
 f=ImageFont.truetype(str(fonts[style]),200);bbs=f.getbbox(es);aspect=(bbs[2]-bbs[0])/max(1,bbs[3]-bbs[1])
 iw=w-2*pad;ih=h-2*pad
 if min(iw,ih)<1:raise ValueError((n,src,w,h))
 if n in ('SYS1','SYS_ICON','NUMBER_2') and len(es)<len(src): iw=min(iw,max(3,round(iw*len(es)/len(src)*1.14)))
 if n=='MES_MJ' and src=='PLAYER TURN':iw=min(iw,round(ih*aspect*0.93))
 if n=='SYS5':iw=min(iw,round(ih*aspect*1.55))
 m=mask(es,iw,ih,style)
 full=Image.new('L',(w*S,h*S));shift=(w-iw)//2 if n=='MES_MJ' or n=='NIS_LOGO' else pad
 full.paste(m,(shift*S,pad*S))
 high=Image.new('RGBA',full.size,(0,0,0,0))
 if outer is not None:
  k=int(round((edge+0.55)*S))*2+1;alpha_layer(high,Image.fromarray(maximum_filter(np.asarray(full),size=k)),p[outer])
 if ol is not None:
  k=int(round(edge*S))*2+1;alpha_layer(high,Image.fromarray(maximum_filter(np.asarray(full),size=k)),p[ol])
 alpha_layer(high,full,p[fg])
 # Actual high-resolution editable label, then native reduction and palette projection.
 lo=high.resize((w,h),Image.Resampling.LANCZOS)
 if n=='NIS_LOGO':
  canv=Image.new('RGBA',lo.size,tuple(map(int,p[bg])));canv.alpha_composite(lo);lo=canv
 if n=='NUMBER_2':
  # index 8 transparent, native ink black and white; avoid color fringe.
  ids=[8,4,7,12,14,15]
 elif n=='SYS1' and h<=10:ids=[0,1,13,15]
 elif n=='SYS_ICON' and src in ('Skill','Get','Item','Status'):ids=[0,1,12]
 elif n=='SYS_ICON' and h<=10:ids=[0,1,14,15]
 else:ids=None if n=='NIS_LOGO' else list(range(16))
 out=quantize(lo,p,ids)
 # Transparent pixels must preserve exactly the atlas transparent index.
 if n!='NIS_LOGO':out[np.asarray(lo)[:,:,3]<18]=bg
 region[:]=bg;region[y0:y1,x0:x1]=out
 return high,(x0,y0,x1,y1)
def main():
 for d in ('hq','native','preview'): (B/d).mkdir(exist_ok=True)
 audit=[]
 for n,rows in T.items():
  b=(B/'original'/f'{n}.IMY').read_bytes();a,p=unpack(b);old=a.copy();allowed=np.zeros(a.shape,bool)
  p0=p if info(b)[3]==8 else p[:16]
  for j,(box,src,es,style,bg,mode) in enumerate(rows):
   x,y,z,t=box
   assert not allowed[y:t,x:z].any(),(n,src,box)
   allowed[y:t,x:z]=True
   high,bb=render(n,src,es,style,a[y:t,x:z],p0,bg)
   high.save(B/'hq'/f'{n}_{j:02d}.png')
   audit.append(dict(atlas=n,source=src,span=box,ink_bounds=bb,es=es,master=f'hq/{n}_{j:02d}.png'))
  assert np.array_equal(a[~allowed],old[~allowed])
  out=compress(b,a)
  (B/'native'/f'{n}.IMY').write_bytes(out)
  image(a,p).save(B/'preview'/f'{n}.png')
  print(n,len(rows),len(b),len(out),'pixel diffs',int(np.sum(a!=old)))
 (B/'GRAPHICS_MASTER_A05.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
