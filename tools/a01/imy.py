import struct
from pathlib import Path
from PIL import Image
def decode(b):
 assert b[:4]==b'IMY\0'
 size,stride,flags,bpp,h,pal=struct.unpack_from('<IHBBHH',b,4)
 assert (stride,h,bpp,pal)==(256,256,4,16)
 p=32+pal*4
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
   dist=(2,stride,stride+2,stride-2)[(k-192)>>4]
   n=(k&15)+1
   assert len(out)>=dist
   for _ in range(n):out+=out[-dist:-dist+2] if dist!=2 else out[-2:]
 assert len(out)==stride*h,(len(out),stride*h)
 return bytes(out)
def encode_uncompressed(b,raw):
 h=bytearray(b[:96]);h[10]|=1;return bytes(h)+raw
def pix(raw):
 im=Image.new('L',(512,256));im.putdata([i*17 for v in raw for i in (v&15,v>>4)]);return im
def unpix(im):
 p=list(im.getdata());assert all(i%17==0 for i in p)
 return bytes(p[i]//17|((p[i+1]//17)<<4) for i in range(0,len(p),2))
if __name__=='__main__':
 for f in sorted(Path(__file__).parent.glob('FONT*.IMY')):
  d=decode(f.read_bytes());pix(d).save(f.with_suffix('.png'));print(f.name,len(d))
def unswizzle(b):
 out=bytearray(len(b));p=0
 for y in range(0,256,8):
  for x in range(0,256,16):
   for j in range(8):
    a=(y+j)*256+x;out[a:a+16]=b[p:p+16];p+=16
 return bytes(out)
def swizzle(b):
 return b''.join(b[(y+j)*256+x:(y+j)*256+x+16] for y in range(0,256,8) for x in range(0,256,16) for j in range(8))
