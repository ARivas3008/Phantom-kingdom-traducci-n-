from pathlib import Path
import struct,json,sys
from imy_a07 import plane
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import *
def blocks(b):
 n=struct.unpack_from('<I',b)[0];p=(4+2*n+15)//16*16
 for i in range(n):
  z=struct.unpack_from('<I',b,p)[0];assert z>0 and p+z<=len(b),(i,p,z,len(b));yield p,p+z;p+=z
def inspect(b,o):
 start,end=next((p,q) for p,q in blocks(b) if p<=o<q);base=start+16
 meta=struct.unpack_from('<8H4I',b,base);offs=[p for p in range(base,end,16) if b[p:p+4]==b'IMY\x00']; idx=offs.index(o)
 lo=base+meta[9];hi=base+meta[10]
 records=[]
 for p in range(lo,hi-23,24):
  q=struct.unpack_from('<8H4h',b,p)
  if q[1]&255==idx:records.append((hex(p),q))
 return start,end,idx,records,meta,offs
if __name__=='__main__':
 with next(W.glob('*.iso')).open('rb') as f:
  _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);d=f.read(z);e=pspfs(d)
  for g in json.load(open(B/'CAPTION_UNIQUE.json')):
   c=g['copies'][0];o,z=e[c['asset']];b=d[o:o+z];p=int(c['offset'],16)
   try:
    s,t,i,r,m,ofs=inspect(b,p)
    print(g['id'],c['asset'],hex(s),hex(t),'tex',i,'meta',m,'records',[(x, v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8],v[9]) for x,v in r])
   except Exception as ex:print(g['id'],'ERROR',repr(ex))
