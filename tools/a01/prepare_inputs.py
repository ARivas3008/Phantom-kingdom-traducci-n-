from pathlib import Path
import sys,struct,mmap
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'game_script_v2/tools'))
from extract_game_script import iso_files,pspfs,ykcmp
iso=next(B.parent.glob('*.iso'))
with iso.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
 _,off,size=next(a for a in iso_files(f) if a[0].endswith('/DATA.DAT'))
 tab=pspfs(m[off:off+size])
 for name in ('START.KS4','FONT.ARC'):
  pos,n=tab[name];data=m[off+pos:off+pos+n]
  if name=='START.KS4':(B.parent/'start.dec').write_bytes(ykcmp(data))
  else:
   (B/name).write_bytes(data);assert data[:8]==b'DSARCIDX'
   count=struct.unpack_from('<I',data,8)[0]
   for k in range(count):
    p=16+2*count+48*k;label=data[p:p+40].split(b'\0')[0].decode();n,o=struct.unpack_from('<II',data,p+40);(B/label).write_bytes(data[o:o+n])
