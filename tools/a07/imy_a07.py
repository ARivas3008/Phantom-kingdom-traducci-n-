"""IMY index planes, 16- and 32-bit command units (native decode paths)."""
import struct
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'v9'))
from imy_native import unswizzle,swizzle

def decode(b):
 assert b[:4]==b'IMY\0'
 size,s,f,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4)
 assert size==32+pal*4+s*h and bpp in (4,8)
 p=32+pal*4;expect=s*h
 if f&1:return b[p:p+expect],p+expect
 u=4 if f&2 else 2
 n=struct.unpack_from('<H',b,p)[0];p+=2
 if n==0:n=struct.unpack_from('<I',b,p)[0];p+=4
 c=b[p:p+n];q=p+n;out=bytearray()
 for k in c:
  if len(out)>=expect:break
  if k<16:
   n=(k+1)*u;out+=b[q:q+n];q+=n
  elif k<192:
   z=q-u*(k-16+1);assert z>=p+len(c);out+=b[z:z+u]
  else:
   dist=(u,s,s+u,s-u)[(k-192)>>4];n=(k&15)+1
   assert len(out)>=dist
   for _ in range(n):out+=out[-dist:-dist+u] if dist!=u else out[-u:]
 assert len(out)==expect,(len(out),expect)
 return bytes(out),q

def plane(b):
 _,s,f,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4)
 raw,end=decode(b)
 a=unswizzle(raw,s,h) if f&32 else np.frombuffer(raw,np.uint8).reshape(h,s).copy()
 if bpp==4:a=np.stack([a&15,a>>4],axis=-1).reshape(h,s*2)
 return a,end

def encode(b,a):
 size,s,f,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4);u=4 if f&2 else 2
 arr=(a[:,::2]|(a[:,1::2]<<4)) if bpp==4 else a
 raw=swizzle(arr,s,h) if f&32 else arr.tobytes()
 words=np.frombuffer(raw,dtype='<u4' if u==4 else '<u2').tolist()
 data=[];cmd=[];last={};i=0;pending=[]
 def flush():
  if pending:
   cmd.append(len(pending)-1)
   for w in pending:last[w]=len(data);data.append(w)
   pending.clear()
 while i<len(words):
  best=0;kbest=0
  for k,d in enumerate((1,s//u,s//u+1,s//u-1)):
   if i<d:continue
   n=0
   while n<16 and i+n<len(words) and words[i+n]==words[i+n-d]:n+=1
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
 count=struct.pack('<H',len(cmd)) if 0<len(cmd)<65536 else struct.pack('<HI',0,len(cmd))
 r=bytes(head)+count+bytes(cmd)+np.array(data,dtype='<u4' if u==4 else '<u2').tobytes()
 r+=b'\0'*((-len(r))%4)
 assert np.array_equal(plane(r)[0],a)
 return r
