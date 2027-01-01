"""Localize animation-owned label index planes, keeping the original external CLUTs."""
from pathlib import Path
import sys,struct,json,collections
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import maximum_filter
from imy_native import *
from secondary_graphics import master
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import dsarc
ANM=dsarc((W/'start.dec').read_bytes())['ANM0000.DAT']
def proxy(b):
 size,s,f,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4)
 assert bpp in (4,8) and pal==0 and size==32+s*h and not f&2
 colors=bytes(c for i in range(2**bpp) for c in (round(i*255/(2**bpp-1)),)*3+(255,))
 hdr=bytearray(b[:32]);struct.pack_into('<I',hdr,4,size+len(colors));struct.pack_into('<H',hdr,14,2**bpp)
 return bytes(hdr)+colors+b[32:]
def trim(b):
 _,s,f,_,h,pal=info(b);p=32+pal*4
 if f&1:return p+s*h
 n=struct.unpack_from('<H',b,p)[0];p+=2
 if n==0:n=struct.unpack_from('<I',b,p)[0];p+=4
 q=p+n;sz=0
 for k in b[p:p+n]:
  if sz>=s*h:break
  if k<16:q+=(k+1)*2;sz+=(k+1)*2
  elif k<192:sz+=2
  else:sz+=((k&15)+1)*2
 assert sz==s*h
 return q
def original_plane(o):
 x=proxy(ANM[o:]);n=trim(x)-len(unpack(x)[1])*4;return x,n
M=[]
def draw(a,name,box,src,dst,bg,fg,edge=None,stroke=0,font='NimbusSans-Bold.otf',ink=None,center=True):
 x,y,z,t=box;rg=a[y:t,x:z];h,w=rg.shape
 # high resolution mask with correct native slot size, then transfer to original index values.
 hi=master(dst,w,h,font,(255,255,255,255),None,0,center,ink_h=ink)
 if src in ('ATTACK','DEFENSE','CONFINE','MOVE','MAGIC','INVITE','POST','LIFT','THROW','UP','DOWN','IN') and name in ('13750','19f00'):
  bb=hi.getbbox();crop=hi.crop(bb);ww=(w-2)*10
  crop=crop.resize((ww,crop.height),Image.Resampling.LANCZOS)
  expanded=Image.new('RGBA',hi.size);expanded.paste(crop,((hi.width-ww)//2,bb[1]));hi=expanded
 alpha=np.array(hi)[:,:,3]
 if edge is not None:
  outer=maximum_filter(alpha,size=2*round(stroke*10)+1)
  edgehi=Image.fromarray(np.uint8(outer),'L').resize((w,h),Image.Resampling.LANCZOS)
  e=np.asarray(edgehi)/255
 else:e=None
 lo=np.asarray(hi.resize((w,h),Image.Resampling.LANCZOS))[:,:,3]/255
 rg[:]=bg
 if e is not None:rg[:]=np.round(bg+(edge-bg)*e).astype(np.uint8)
 rg[:]=np.round(rg.astype(float)+(fg-rg.astype(float))*lo).astype(np.uint8)
 if name=="19f00" and bg==0:
  rg[:]=np.array([0,0,0,3,3,3,7,7,7,7,11,11,11,15,15,15],np.uint8)[rg]
 if name=="16a50":
  rg[:]=np.array([0,0,0,5,5,5,5,10,10,10,10,10,15,15,15,15],np.uint8)[rg]
 path=f'ANM_{name}_{len(M):03d}.png';hi.save(B/'hq'/path)
 M.append({'asset':name,'source':src,'es':dst,'rect':list(box),'master':'hq/'+path})
def run():
 patches=[]
 def atlas(o,cap,ops):
  x,oldlen=original_plane(o);a,p=unpack(x);old=a.copy();mask=np.zeros(a.shape,bool);name=f'{o:x}'
  for box,src,dst,bg,fg,edge,stroke,font,ink,center in ops:
   l,t,r,z=box;assert not mask[t:z,l:r].any(),(src,box);mask[t:z,l:r]=True
   draw(a,name,box,src,dst,bg,fg,edge,stroke,font,ink,center)
  assert np.array_equal(a[~mask],old[~mask])
  encoded=compress(x,a);palbytes=4*len(p);r=bytearray(encoded[:32]+encoded[32+palbytes:]);struct.pack_into('<I',r,4,32+info(x)[1]*info(x)[4]);struct.pack_into('<H',r,14,0)
  assert np.array_equal(unpack(proxy(r))[0],a)
  print(hex(o),'native',oldlen,'cap',cap,'new',len(r),flush=True)
  assert len(r)<=cap,(hex(o),oldlen,cap,len(r))
  patches.append((o,cap,bytes(r)))
  image(a,p).save(B/'preview'/f'ANM_{name}.png')
  (B/'native'/f'ANM_{name}.IMY').write_bytes(r)
 def L(box,src,dst,bg=0,fg=15,edge=7,stroke=.65,font='NimbusSans-Bold.otf',ink=None,center=True):return box,src,dst,bg,fg,edge,stroke,font,ink,center
 ops=[
 L((210,0,245,16),'賛成!','¡SÍ!'),L((210,16,245,32),'反対!','¡NO!'),
 L((194,33,249,47),'MANA UP','MANÁ +',0,15,10,.8,ink=9),
 L((121,48,226,57),'STEAL MISS!','FALLO AL ROBAR',0,4,None,0,ink=6),
 L((185,59,231,69),'GET IN!','¡DENTRO!',1,4,None,0,ink=6),
 L((65,72,104,81),'CHECK!','¡REVISAR!',0,15,6,.5,ink=7),
 L((0,96,109,127),'Level Up','Nivel +',0,15,10,1.4,'NimbusRoman-Bold.otf',18),
 L((15,132,100,168),'場外!','¡FUERA!',0,15,8,1.5,'NimbusSans-Bold.otf',27),
 L((49,4,76,13),'NO','SIN',15,14,None,0,ink=6),L((49,13,76,22),'DATA','DATOS',15,14,None,0,ink=6),
 L((174,161,192,170),'IN','ENTRA',1,15,None,0,ink=6),
 ]
 for box,src,dst in [
 ((194,194,241,202),'CONFINE','CONFINAR'),
 ((194,210,241,218),'ATTACK','ATACAR'),
 ((146,210,177,218),'MOVE','MOVER'),
 ((146,226,181,234),'MAGIC','MAGIA'),
 ((194,226,233,234),'THROW','LANZAR'),
 ((61,243,101,250),'INVITE','INVOCAR'),
 ((112,243,145,250),'POST','PONER'),
 ((146,243,175,250),'LIFT','ALZAR'),
 ((179,243,198,250),'UP','SUBE'),
 ((209,243,249,250),'DOWN','BAJA')]:
  ops.append(L(box,src,dst,1,15,None,0,'NimbusSans-Bold.otf',5))
 atlas(0x13750,0x16a40-0x13750,ops)
 ops=[
 L((0,0,190,18),'NIPPON ICHI SOFTWARE','NIPPON ICHI SOFTWARE',0,15,7,.75,'NimbusRoman-Bold.otf',12),
 L((52,19,157,39),'Presents','Presenta',0,15,7,.75,'NimbusRoman-Bold.otf',12),
 L((199,0,256,30),'Level','Nivel',0,15,10,1,'NimbusRoman-Bold.otf',17),
 L((199,32,256,64),'Down','Baja',0,15,10,1,'NimbusRoman-Bold.otf',18)
 ]
 # Preserve name of publisher: first line is untouched.
 atlas(0x16a50,0x175b0-0x16a50,ops[1:])
 ops=[]
 for x,dst in [(0,'LLAVE'),(40,'JEFE'),(80,'???')]:
  ops.append(L((x+1,0,x+36,6),'CHECK','VER',1,11,None,0,ink=4))
  if dst!='???':ops.append(L((x+3,7,x+35,16),'KEY' if x==0 else 'BOSS',dst,6,1,None,0,ink=6))
 for x,y,i in [(121,1,1),(161,1,2),(201,1,3),(121,105,4),(161,105,5)]:
  ops.append(L((x,y,x+36,y+8),f'{i}TURN',f'{i} TURNO',7 if i<3 else 1,15 if i<3 else 7,None,0,ink=5))
  ops.append(L((x+1,y+9,x+35,y+16),'INVITE','INVOCAR',6 if i<3 else 4,1,None,0,ink=5))
 ops.extend([
 L((131,74,177,81),'ATTACK','ATACAR',15,1,None,0,ink=6),
 L((131,86,185,93),'DEFENSE','DEFENSA',15,1,None,0,ink=6),
 ])
 for box,src,dst in [
 ((0,98,48,118),'うわぁ～','¡Uaaa!'),((49,98,94,118),'キャッ','¡Ay!'),
 ((0,122,48,142),'ばかな','¡Imposible!'),((49,122,94,142),'え～ん','¡Buaaa!'),
 ((0,145,48,167),'無念･･･','¡Qué rabia!'),((49,145,96,167),'キャー！','¡Aaaah!'),
 ((0,170,48,190),'ぎゃああ','¡Aaah!'),((49,170,96,190),'きゃああ','¡Aaaah!'),
 ((0,194,48,214),'ぐふっ','¡Uf!'),((49,194,96,214),'うそっ','¡No puede!'),
 ((0,218,46,239),'つよい','Fuerte'),((49,218,94,239),'ふつう','Normal'),((96,218,126,239),'ザコ','Débil'),((128,218,159,239),'お宝','Tesoro')
 ]:ops.append(L(box,src,dst,0,15,7,.7,'NimbusSans-Bold.otf',13))
 atlas(0x19f00,0x1be80-0x19f00,ops)
 # Large summon caption: 8bpp index gradient, preserve lower illustration pixels.
 atlas(0x2e800,0x36fc0-0x2e800,[L((8,10,248,110),'INVITE','INVOCAR',0,25,8,2,'NimbusRoman-Bold.otf',57)])
 out=bytearray(ANM)
 for o,cap,data in patches:out[o:o+cap]=data.ljust(cap,b'\0')
 assert len(out)==len(ANM)
 # exact independently decoded pixel arrays and surrounding original bytes
 for o,cap,v in patches:assert np.array_equal(unpack(proxy(out[o:]))[0],unpack(proxy(v))[0])
 (B/'ANM0000.DAT.es').write_bytes(out)
 p=B/'GRAPHICS_MASTER_A06.json';old=[a for a in json.loads(p.read_text()) if not a['asset'].startswith('ANM_') and a['asset'] not in ('13750','16a50','19f00','2e800')]
 p.write_text(json.dumps(old+M,ensure_ascii=False,indent=2))
if __name__=='__main__':run()
