"""Test only, not distributable. Gate main scheduler on alternate frames."""
from repack import *
from elf_hook import i,r,j,pack
from aux_menus import SPECS
from struct import unpack_from,pack_into
b=bytearray((B/'EBOOT_ES.elf').read_bytes())
BASE=0x08804000
def patch(va,old,new):
 p=va-BASE+0xc0;assert unpack_from('<I',b,p)[0]==old
 pack_into('<I',b,p,new)
for va,old,new in [(0x08985df0,3,0),(0x08985df8,1,0),(0x0881c034,0x34040004,0x34040001),(0x0881c03c,0x34040002,0x34040001)]:patch(va,old,new)
phoff=unpack_from('<I',b,28)[0];pes,num=unpack_from('<HH',b,42)
ph=phoff+pes*(num-1)
ptype,po,va,pa,fs,ms,flags,al=unpack_from('<8I',b,ph)
assert ptype==1 and po+fs==len(b) and fs==ms
start=BASE+va+fs
# Counter starts after the return delay slot; branch target is the return instruction.
counter=start+11*4
code=pack([i(0xf,0,8,counter>>16),i(0xd,8,8,counter&65535),i(0x23,8,9,0),i(0xe,9,9,1),i(0x2b,8,9,0),i(4,9,0,3),0,j(0x088075a0),0,r(31,0,0,0,8),0,0])
b.extend(code);pack_into('<II',b,ph+16,fs+len(code),ms+len(code))
patch(0x088042e8,j(0x088075a0-BASE)|0x04000000,j(start-BASE)|0x04000000)
files=base_files.copy()
for name in list(MODES)+list(SPECS):files[name]=(B/(name+'.es')).read_bytes()
patch_iso('QA_FPS_SCHEDULER',files,(B/'FONT_ES.ARC').read_bytes(),elf=bytes(b))
