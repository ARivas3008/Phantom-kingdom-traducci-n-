from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
B=Path(__file__).parent
master=json.loads((B/'GRAPHICS_MASTER_A05.json').read_text())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
sub=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
def fit(i,w,h,nearest=False):
 i=i.convert('RGBA');i.thumbnail((w,h),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS);return i
def put(canvas,img,x,y,w,h,nearest=False,up=False):
 img=img.convert('RGBA')
 if up:
  s=min(w/img.width,h/img.height);img=img.resize((max(1,round(img.width*s)),max(1,round(img.height*s))),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
 else:img=fit(img,w,h,nearest)
 canvas.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2),img)
sel=[next(a for a in master if a['source']==k and a['atlas']==n) for n,k in [('MES_MJ','STAGE START'),('MES_MJ','STAGE CLEAR'),('MES_MJ','ENEMY TURN'),('SYS3','TOTAL DAMAGE'),('SYS5','アレクサンダー'),('NIS_LOGO','NIPPON ICHI SOFTWARE PRESENTS')]]
out=Image.new('RGB',(1230,100+len(sel)*104),'#161820');d=ImageDraw.Draw(out)
d.text((25,12),'Phantom Kingdom A05 — del original a la textura nativa',font=bold,fill='white')
for x,t in [(25,'Original'),(435,'Máster 10×'),(845,'Reducción nativa (ampliada)')]:d.text((x,59),t,font=sub,fill='#d2cebc')
for j,a in enumerate(sel):
 y=98+j*104;d.rectangle((12,y,1218,y+99),fill='#252939');n=a['atlas'];rect=tuple(a['span'])
 old=Image.open(B/'original'/f'{n}.png').crop(rect);new=Image.open(B/'preview'/f'{n}.png').crop(rect);hq=Image.open(B/a['master'])
 put(out,old,20,y+4,390,88,True,True);put(out,hq,420,y+4,390,88,False,True);put(out,new,830,y+4,390,88,True,True)
out.save(B/'Phantom_Kingdom_A05_Comparacion_Atlas.png')
