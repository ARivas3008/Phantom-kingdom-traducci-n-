"""A13: two in-place Spanish punctuation corrections plus cache route
for every A12/A13 modified resource known to occur in original DATA2."""
from pathlib import Path
import struct,json,functools
B=Path(__file__).resolve().parent;W=B.parent
b=bytearray((W/'v12/EBOOT_A12.elf').read_bytes());BASE=0x08804000
edits=[]
def replace(p,n,old,new):
 assert bytes(b[p:p+n]).split(b'\0')[0]==old,(p,b[p:p+n],old)
 assert len(new)<n
 b[p:p+n]=new.ljust(n,b'\0');edits.append({'offset':p,'capacity':n,'before':old.hex(),'after':new.hex()})
replace(1585424,22,b'\x81ERacha %2d!!',b'\x81E\xf6PRacha %2d!')
replace(1604588,16,b'%s reencarn\xf6E!',b'\xf6P%s renaci\xf6E!')
# All 15 changed entries present in DATA2; fingerprint first 16 NUL-padded bytes.
names=[x.split('\t')[0] for x in (W/'v9/DATA2_INDEX_A06.tsv').read_text().splitlines()[1:]]
sel=['START.KS4','CGMODE1_01.IMY','CGMODE2_01.IMY']+[f'BG{i:03}.MPB' for i in [20,30,31,32,33,34,35,172,173,174,175,176]]
def h(n):return functools.reduce(lambda a,b:a^b,struct.unpack('<4I',n.encode()[:16].ljust(16,b'\0')))
assert all([n for n in names if h(n)==h(x)]==[x] for x in sel)
w=[];labels={};fix=[]
def emit(*x):w.extend(x)
def I(op,rs,rt,n):return (op<<26)|(rs<<21)|(rt<<16)|(n&65535)
def R(rs,rt,rd,sa,fn):return (rs<<21)|(rt<<16)|(rd<<11)|(sa<<6)|fn
def li(rt,n):emit(I(15,0,rt,n>>16),I(13,rt,rt,n))
def lab(n):labels[n]=len(w)
def br(op,rs,rt,n):fix.append((len(w),op,rs,rt,n));emit(0,0)
emit(I(35,20,8,0),R(0,19,9,5,2))
lab('loop');br(4,9,0,'done')
emit(I(35,8,10,0))
for p in (4,8,12):emit(I(35,8,11,p),R(10,11,10,0,38))
for n in sel:li(11,h(n));br(4,10,11,'mark')
br(4,0,0,'next')
lab('mark');emit(I(9,0,10,0x7e),I(40,8,10,0))
lab('next');emit(I(9,8,8,32),I(9,9,9,-1));br(4,0,0,'loop')
lab('done');emit(I(15,0,5,1),I(43,21,4,0xEE4),0x08000000|((0x08813ba4>>2)&0x3ffffff),0)
for i,op,rs,rt,t in fix:w[i]=I(op,rs,rt,labels[t]-i-1)
code=struct.pack('<'+'I'*len(w),*w)
phoff=struct.unpack_from('<I',b,28)[0];p=phoff+3*32;ph=struct.unpack_from('<8I',b,p);off,rel,sz=ph[1],ph[2],ph[4];assert off+sz==len(b)
va=BASE+rel+sz
q=0x08813b9c-BASE+0xc0
assert struct.unpack_from('<I',b,q)[0]>>26==2
struct.pack_into('<II',b,q,0x08000000|((va>>2)&0x3ffffff),0)
assert len(code)<=(-len(b))%2048
b.extend(code);struct.pack_into('<II',b,p+16,sz+len(code),sz+len(code))
(B/'native/EBOOT_A13.elf').write_bytes(b)
(B/'EXE_A13.json').write_text(json.dumps({'punctuation':edits,'cache_prefer_umd':sel,'fingerprint_collisions':0,'cache_entries_audited':len(names),'hook_address':hex(va),'hook_bytes':len(code)},indent=2))
print('ELF',len(b),'hook',len(code),'cache',len(sel))
