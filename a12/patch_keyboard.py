"""Targeted PSP MIPS patches: discrete keyboard cells and Latin input data."""
from pathlib import Path
import json,struct
B=Path(__file__).resolve().parent;W=B.parent
BASE=0x08804000
R={k:i for i,k in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def I(op,rs,rt,imm):return op<<26|R[rs]<<21|R[rt]<<16|(imm&65535)
def r(rs,rt,rd,fn):return R[rs]<<21|R[rt]<<16|R[rd]<<11|fn
def move(d,s):return r(s,'zero',d,0x21)
def add(d,s,n):return I(9,s,d,n)
def sw(t,o,s='sp'):return I(43,s,t,o)
def lw(t,o,s='sp'):return I(35,s,t,o)
def sh(t,o,s='sp'):return I(41,s,t,o)
def lhu(t,o,s):return I(37,s,t,o)
def jump(x):return 0x08000000|((x>>2)&0x3ffffff)
def jal(x):return 0x0c000000|((x>>2)&0x3ffffff)
def fp(op,f,o):return op<<26|29<<21|f<<16|(o&65535)
def branch(op,a,b,here,there):return I(op,a,b,there-here-1)
def patch_elf(elf):
 elf=bytearray(elf);ph=52+3*32;typ,off,va,pa,fs,ms,flags,al=struct.unpack_from('<8I',elf,ph)
 assert typ==1 and off+fs==len(elf) and fs==ms
 start=BASE+va+fs
 assert start%4==0
 ops={}
 def put(a,v):
  p=a-BASE+0xc0;assert 0<=p<len(elf)
  v=struct.pack('<I',v);ops[hex(a)]={'before':elf[p:p+4].hex(),'after':v.hex()}
  elf[p:p+4]=v
 def make_wrapper():
  w=[]
  def emit(*x):w.extend(x)
  emit(add('sp','sp',-80))
  saved=['s0','s1','s2','s3','s4','s5','s6','s7','ra']
  for k,q in enumerate(saved):emit(sw(q,32+4*k))
  emit(fp(57,12,24),fp(57,13,28))
  emit(move('s0','a0'),move('s1','a1'),move('s2','a2'),move('s3','a3'),move('s4','t0'),add('s5','zero',15),add('s6','zero',5))
  loop=len(w)
  emit(lhu('t2',0,'s4'),sh('t2',16),sh('zero',18),move('a0','s0'),move('a1','s1'),move('a2','s2'),move('a3','s3'),add('t0','sp',16),add('t1','zero',14),fp(49,12,24),fp(49,13,28),jal(0x0890d428),0)
  emit(add('s4','s4',4),add('s0','s0',30),add('s6','s6',-1))
  sk=len(w);emit(0,add('s5','s5',-1))
  emit(add('s6','zero',5),add('s4','s4',2),0)
  tail=len(w);emit(branch(5,'s5','zero',tail,loop),0)
  w[sk]=branch(5,'s6','zero',sk,tail)
  for k,q in enumerate(saved):emit(lw(q,32+4*k))
  emit(r('ra','zero','zero',8),add('sp','sp',80))
  return w
 code=make_wrapper()
 # Name preview uses the original fixed 14-unit cursor; draw each mixed-width code at one cell.
 preview=start+len(code)*4
 def make_preview():
  w=[]
  def emit(*x):w.extend(x)
  emit(add('sp','sp',-80))
  saved=['s0','s1','s2','s3','s4','s5','ra']
  for k,q in enumerate(saved):emit(sw(q,32+4*k))
  emit(fp(57,12,24),fp(57,13,28),move('s0','a0'),move('s1','a1'),move('s2','a2'),move('s3','a3'),move('s4','t0'),add('s5','zero',8))
  loop=len(w);emit(I(36,'s4','t2',0));endbr=len(w);emit(0,sh('zero',16));emit(I(40,'sp','t2',16),add('s4','s4',1),I(11,'t2','t3',128));skip=len(w);emit(0,sh('zero',18));emit(I(36,'s4','t2',0),I(40,'sp','t2',17),add('s4','s4',1));w[skip]=branch(5,'t3','zero',skip,len(w))
  emit(move('a0','s0'),move('a1','s1'),move('a2','s2'),move('a3','s3'),add('t0','sp',16),add('t1','zero',14),fp(49,12,24),fp(49,13,28),jal(0x0890d428),0,add('s5','s5',-1))
  now=len(w);emit(branch(5,'s5','zero',now,loop),add('s0','s0',14))
  w[endbr]=branch(4,'t2','zero',endbr,len(w))
  for k,q in enumerate(saved):emit(lw(q,32+4*k))
  emit(r('ra','zero','zero',8),add('sp','sp',80))
  return w
 code+=make_preview()
 # Each keyboard row has 15 fixed cells with group spacing after columns 5 and 10.
 put(0x088c81c8,jal(start))
 put(0x088c8034,jal(preview))
 # Same 30-unit grid pitch used by both the renderer and the cursor.
 # col is loaded immediately before this block; keep its associated row logic.
 put(0x088c837c,0)
 put(0x088c8380,(R['a0']<<16)|(R['a2']<<11)|(5<<6))
 put(0x088c8384,(R['a0']<<16)|(R['a3']<<11)|(1<<6))
 put(0x088c8388,r('a2','a3','a0',0x23))
 for a in range(0x088c838c,0x088c83b8,4):put(a,0)
 # Default to Spanish page (index 2), preserve other two pages and the mode-switch button.
 for a in [0x088c91a4,0x088caf4c]:
  put(a,add('a1','zero',2));put(a+4,sw('a1',-0x62bc,'a0'))
 # Stage-clear title and primary bonus: centre the group, reserving the bottom for reward grid.
 # Native vertical coordinate is half screen pixels. 35 logical units = 70 pixels.
 put(0x088569dc,add('a3','zero',39))
 put(0x08856a50,add('a1','zero',0x48))
 # The other two native victory-result paths use independent copies.
 put(0x08847f74,add('a3','zero',39))
 put(0x08847ff8,add('a1','zero',0x48))
 put(0x08848628,add('a3','zero',31)) # taller two-line result box; center as a group
 put(0x088486d0,add('a2','zero',0x40))
 # Note: all subsequent bonus label/numbers derive their Y from this shared coordinate.
 rows=['ABCDEFGHIJKLMNÑ','OPQRSTUVWXYZÁÉÍ','abcdefghijklmnñ','opqrstuvwxyzáéí','0123456789+-!?%','ÓÚÜóúü¿¡&.,/()~']
 assert all(len(q)==15 for q in rows)
 alias=json.loads((W/'v7/FONT_MAP.json').read_text())['custom']
 def char(c):
  if c in alias and c!='A':return bytes.fromhex(alias[c])
  return chr(ord(c)+0xfee0).encode('cp932')
 tab=b''.join(char(c) for q in rows for c in q);assert len(tab)==180
 for o in [0x1be3dc,0x1c36ec]:
  assert elf[o:o+8]=='ＡＢＣＤ'.encode('cp932')
  elf[o:o+180]=tab
 # Improve mode names and button wording within existing fixed string slots.
 for addr,before,after in [(0x0898b60c,b'Kana',b'Kata'),(0x0898b61c,b'Hira',b'Hira'),(0x0898b638,b'\x81\xa2Borra',b'\x81\xa2Borrar')]:
  p=addr-BASE+0xc0;assert elf[p:p+len(before)]==before
  if len(after)<8:elf[p:p+8]=after.ljust(8,b'\0')
 # Pad and extend only last existing loadable segment.
 body=struct.pack('<%dI'%len(code),*code);elf+=body
 struct.pack_into('<II',elf,ph+16,fs+len(body),ms+len(body))
 assert len(elf)<=((off+fs+2047)//2048)*2048
 report={'keyboard_rows':rows,'tables':['0x1be3dc','0x1c36ec'],'wrapper':hex(start),'preview_wrapper':hex(preview),'hook_bytes':len(body),'instructions':ops,'default_page':2,'stage_clear_shift_native_pixels':[70,70,54]}
 (B/'KEYBOARD_A12.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 return bytes(elf)
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files
 with open(W/'v11/Phantom_Kingdom_A11_JP_ES_Experimental.iso','rb') as f:
  _,o,n=next(x for x in iso_files(f) if x[0].endswith('/EBOOT.BIN'));f.seek(o);elf=f.read(n)
 elf=patch_elf(elf);(B/'EBOOT_A12.elf').write_bytes(elf);print('elf',len(elf))
