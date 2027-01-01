"""Extract START2 chunks from a user-supplied ISO."""
from pathlib import Path
import argparse,struct
from imy_native import unpack,image
P=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser();ap.add_argument('iso',type=Path);ap.add_argument('--out',type=Path,default=P/'original');ap.add_argument('--archive',type=Path,default=P.parent/'start2.raw');args=ap.parse_args()
 with args.iso.open('rb') as f:
  f.seek(16*2048);pvd=f.read(2048);assert pvd[1:6]==b'CD001'
  def walk(r,path=''):
   o=struct.unpack_from('<I',r,2)[0]*2048;n=struct.unpack_from('<I',r,10)[0];f.seek(o);d=f.read(n);p=0
   while p<n:
    k=d[p]
    if not k:p=(p//2048+1)*2048;continue
    a=d[p:p+k];p+=k;nm=a[33:33+a[32]]
    if nm in (b'\0',b'\1'):continue
    name=path+'/'+nm.decode().split(';')[0]
    if a[25]&2:yield from walk(a,name)
    else:yield name,struct.unpack_from('<I',a,2)[0]*2048,struct.unpack_from('<I',a,10)[0]
  _,off,_=next(t for t in walk(pvd[156:190]) if t[0].endswith('/DATA.DAT'))
  f.seek(off);h=f.read(16);assert h[:8]==b'PSPFS_V1'
  table=f.read(struct.unpack_from('<I',h,8)[0]*32);chunks=[]
  for p in range(0,len(table),32):
   nm,n,o=struct.unpack_from('<24sII',table,p);nm=nm.split(b'\0')[0].decode()
   if nm.startswith('START2_'):chunks.append((nm,n,o))
  assert len(chunks)==12;data=bytearray()
  for _,n,o in sorted(chunks):f.seek(off+o);data.extend(f.read(n))
 assert data[:8]==b'DSARC FL'
 args.archive.write_bytes(data);args.out.mkdir(parents=True,exist_ok=True)
 for i in range(struct.unpack_from('<I',data,8)[0]):
  nm,n,o=struct.unpack_from('<40sII',data,16+i*48);nm=nm.split(b'\0')[0].decode()
  if not nm.endswith('.IMY'):continue
  b=bytes(data[o:o+n]);(args.out/nm).write_bytes(b)
  try:a,p=unpack(b);image(a,p).save(args.out/(Path(nm).stem+'.png'))
  except AssertionError:print('Retained unsupported original',nm)
if __name__=='__main__':main()
