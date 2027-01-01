from pathlib import Path
import struct,sys,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'work/v10');from imy_a07 import plane,encode
def decode_mpb(b):
 assert b[:4]==b'MAP\1';n,cols,rows,tw,th,w,h=struct.unpack_from('<7H',b,14)
 p=b.find(b'IMY\0');a,end=plane(b[p:]);pal=np.frombuffer(b[p+32:p+32+1024],np.uint8).reshape(256,4).copy()
 ids=np.frombuffer(b[32:32+cols*rows*2],dtype='<u2').reshape(rows,cols)&0x7fff
 out=np.zeros((rows*th,cols*tw),np.uint8)
 for y in range(rows):
  for x in range(cols):
   idx=int(ids[y,x])-1
   if idx<0:continue
   cy,cx=divmod(idx,a.shape[1]//(tw+2));tile=a[cy*(th+2):(cy+1)*(th+2),cx*(tw+2):(cx+1)*(tw+2)]
   out[y*th:(y+1)*th,x*tw:(x+1)*tw]=tile[1:-1,1:-1]
 return out,pal,(p,a,end,ids,tw,th,w,h)
def encode_mpb(b,out,meta):
 p,a,end,ids,tw,th,w,h=meta
 new=a.copy()
 old=decode_mpb(b)[0]
 pad=np.pad(out,((1,1),(1,1)),'edge')
 oldpad=np.pad(old,((1,1),(1,1)),'edge')
 seen={}
 for y in range(ids.shape[0]):
  for x in range(ids.shape[1]):
   idx=int(ids[y,x])-1
   if idx<0:continue
   cy,cx=divmod(idx,a.shape[1]//(tw+2))
   ay,ax=cy*(th+2),cx*(tw+2)
   q=pad[y*th:y*th+th+2,x*tw:x*tw+tw+2]
   org=oldpad[y*th:y*th+th+2,x*tw:x*tw+tw+2]
   change=q!=org
   tile=a[ay:ay+th+2,ax:ax+tw+2].copy()
   tile[change]=q[change]
   if idx in seen:assert np.array_equal(seen[idx],tile),('shared tile conflict',idx)
   seen[idx]=tile
   new[ay:ay+th+2,ax:ax+tw+2]=tile
 blob=encode(b[p:],new)
 z=b[:p]+blob
 assert np.array_equal(decode_mpb(z)[0],out)
 return z
if __name__=='__main__':
 B=Path('work/v12');im=Image.new('RGB',(1000,930),'#222');dr=ImageDraw.Draw(im)
 for i,p in enumerate(sorted(B.glob('BG17*.MPB'))):
  a,pal,m=decode_mpb(p.read_bytes());w,h=m[-2:];v=Image.fromarray(pal[a[:h,:w]],'RGBA').convert('RGB');v.save(p.with_name(p.stem+'_assembled.png'));x=i%2*500;y=i//2*310;im.paste(v,(x,y));dr.text((x,y+287),p.stem,fill='white')
 im.save(B/'BG17x_contact.jpg',quality=93)
