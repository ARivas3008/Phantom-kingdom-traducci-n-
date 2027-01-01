from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import maximum_filter
sys.path[:0]=['work/game_script_v2/tools','work/v10','work/v8']
from extract_game_script import iso_files,pspfs,dsarc
from imy_a07 import plane,encode
from graphic_labels import quantize,alpha_layer
B=Path('work/v12');S=8
rows=[(0,256,'INICIO DE FASE'),(42,256,'FASE SUPERADA'),(84,228,'FIN DE PARTIDA'),(126,256,'TURNO ALIADO'),(168,256,'TURNO ENEMIGO'),(210,130,'¡LUCHA!')]
with open('work/v11/Phantom_Kingdom_A11_JP_ES_Experimental.iso','rb') as f:
 _,o,n=next(x for x in iso_files(f) if x[0].endswith('/DATA.DAT'));f.seek(o);a=f.read(n);e=pspfs(a);raw=b''.join(a[p:p+z] for k,(p,z) in sorted(e.items()) if k.startswith('START2_'));d=dsarc(raw);b=d['MES_MJ.IMY']
a,_=plane(b);p=np.frombuffer(b[32:96],np.uint8).reshape(16,4).copy();new=a.copy()
font=ImageFont.truetype('/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf',round(30*S/.69))
# One global horizontal scaling factor, one cap height, identical tracking.
fac=min(1,*( (w-8)*S/font.getlength(t) for _,w,t in rows))
meta=[]
for y,w,t in rows:
 mask=Image.new('L',(round(w*S/fac),42*S));dr=ImageDraw.Draw(mask)
 bb=font.getbbox(t,anchor='ls');# fixed baseline for all; accent and punctuation may extend naturally
 dr.text((mask.width//2, round(21*S-(bb[1]+bb[3])/2)),t,font=font,anchor='ms',fill=255)
 # anchor ms is baseline center; common Y for all all-caps with no ascenders (except inverted exclamation)
 # center visible bounds, with shared height and proportions, vertically in 42-px slot.
 mask=mask.resize((w*S,42*S),Image.Resampling.LANCZOS)
 hi=Image.new('RGBA',mask.size)
 for radius,col in [(2,8),(1.35,10),(.5,12)]:
  outline=Image.fromarray(maximum_filter(np.array(mask),size=round(radius*S)*2+1))
  alpha_layer(hi,outline,p[col])
 alpha_layer(hi,mask,p[15])
 lo=hi.resize((w,42),Image.Resampling.LANCZOS);q=quantize(lo,p,list(range(16)));q[np.asarray(lo)[:,:,3]<9]=0
 new[y:y+42,:]=0;new[y:y+42,:w]=q
 bbox=lo.getbbox()
 hi.save(B/'hq'/f'MES_MJ_{y:03}.png');meta.append({'label':t,'uv':[0,y,w,42],'ink_bbox':bbox,'font':'Nimbus Roman Bold','cap_px':30,'shared_horizontal_scale':fac})
Image.fromarray(p[new],'RGBA').save(B/'preview/MES_MJ.png')
(B/'native/MES_MJ.IMY').write_bytes(encode(b,new))
(B/'BANNER_A12.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print('native',len(b),len((B/'native/MES_MJ.IMY').read_bytes()),fac,meta)
