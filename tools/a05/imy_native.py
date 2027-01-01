"""Decode native PSP IMY textures; preserve index order and native CLUT."""
import struct
from PIL import Image
import numpy as np
def info(b):
 assert b[:4]==b'IMY\0'
 size,stride,flags,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4)
 assert bpp in (4,8) and pal>=2**bpp and size==32+pal*4+stride*h,(size,stride,flags,bpp,h,pal)
 return size,stride,flags,bpp,h,pal
def decode(b):
 size,stride,flags,bpp,h,pal=info(b);p=32+pal*4
 if flags&1:return b[p:p+stride*h]
 assert not flags&2
 n=struct.unpack_from('<H',b,p)[0];p+=2
 if n==0:n=struct.unpack_from('<I',b,p)[0];p+=4
 c=b[p:p+n];q=p+n;out=bytearray()
 for k in c:
  if len(out)>=stride*h:break
  if k<16:
   n=(k+1)*2;out+=b[q:q+n];q+=n
  elif k<192:
   z=q-2*(k-0x10+1);assert z>=p+len(c);out+=b[z:z+2]
  else:
   dist=(2,stride,stride+2,stride-2)[(k-192)>>4];n=(k&15)+1
   assert len(out)>=dist
   for _ in range(n):out+=out[-dist:-dist+2] if dist!=2 else out[-2:]
 assert len(out)==stride*h,(len(out),stride*h)
 return bytes(out)
def unswizzle(raw,stride,h):
 assert stride%16==0 and h%8==0
 a=np.frombuffer(raw,np.uint8).reshape(h//8,stride//16,8,16).transpose(0,2,1,3)
 return a.reshape(h,stride).copy()
def swizzle(a,stride,h):
 return a.reshape(h//8,8,stride//16,16).transpose(0,2,1,3).copy().tobytes()
def unpack(b):
 _,s,f,bpp,h,pal=info(b);raw=decode(b)
 a=unswizzle(raw,s,h) if f&32 else np.frombuffer(raw,np.uint8).reshape(h,s).copy()
 if bpp==4:
  a=np.stack([a&15,a>>4],axis=-1).reshape(h,s*2)
 colors=np.frombuffer(b[32:32+pal*4],np.uint8).reshape(pal,4).copy()
 return a,colors
def pack(b,a):
 _,s,f,bpp,h,pal=info(b)
 assert a.shape==(h,s*(2 if bpp==4 else 1))
 assert a.max()<2**bpp
 native=(a[:,::2]|(a[:,1::2]<<4)) if bpp==4 else a
 raw=swizzle(native,s,h) if f&32 else native.tobytes()
 header=bytearray(b[:32+pal*4]);header[10]|=1
 out=bytes(header)+raw
 assert np.array_equal(unpack(out)[0],a) and bytes(header[32:])==b[32:32+pal*4]
 return out
def image(a,pal,bank=0):
 return Image.fromarray(pal[a+bank*16] if bank else pal[a],'RGBA')
if __name__=='__main__':
 from pathlib import Path
 import sys
 p=Path(sys.argv[1]);b=p.read_bytes();a,pal=unpack(b)
 image(a,pal).save(p.with_suffix('.png'))

def compress(b,a):
 """Emit IMY's native word-stream commands; exact independent decode afterwards."""
 _,s,f,bpp,h,pal=info(b)
 assert a.shape==(h,s*(2 if bpp==4 else 1)) and a.max()<2**bpp
 arr=(a[:,::2]|(a[:,1::2]<<4)) if bpp==4 else a
 raw=swizzle(arr,s,h) if f&32 else arr.tobytes()
 words=np.frombuffer(raw,dtype='<u2').tolist();N=len(words)
 data=[];cmd=[];last={};i=0;pending=[]
 def flush():
  nonlocal pending
  if pending:
   cmd.append(len(pending)-1)
   for w in pending:last[w]=len(data);data.append(w)
   pending=[]
 while i<N:
  best=0;kbest=0
  for k,d in enumerate((1,s//2,s//2+1,s//2-1)):
   if i<d:continue
   n=0
   while n<16 and i+n<N and words[i+n]==words[i+n-d]:n+=1
   if n>best:best=n;kbest=k
  if best>=1:
   flush();cmd.append(192+(kbest<<4)+best-1);i+=best;continue
  w=words[i];j=last.get(w,-100000)
  if j>=len(data)+len(pending)-176 or w in pending:
   flush();j=last.get(w,-100000)
   if 1<=len(data)-j<=176:
    cmd.append(16+len(data)-j-1);i+=1;continue
  pending.append(w);i+=1
  if len(pending)==16:flush()
 flush()
 head=bytearray(b[:32+pal*4]);head[10]&=~1
 # native decoder's command count can use the 16bit form for these small textures.
 assert len(cmd)<65536
 result=bytes(head)+struct.pack('<H',len(cmd))+bytes(cmd)+np.array(data,dtype='<u2').tobytes()
 result+=b'\0'*((-len(result))%4)
 assert np.array_equal(unpack(result)[0],a)
 assert result[32:32+pal*4]==b[32:32+pal*4]
 return result
