from repack import *
import struct
b=bytearray((B/'EBOOT_ES.elf').read_bytes())
patches=[(0x08985df0,3,0),(0x08985df8,1,0),(0x0881c034,0x34040004,0x34040001),(0x0881c03c,0x34040002,0x34040001)]
for va,old,new in patches:
 p=va-0x08804000+0xc0
 assert struct.unpack_from('<I',b,p)[0]==old
 struct.pack_into('<I',b,p,new)
(B/'EBOOT_ES_60.elf').write_bytes(b)
files=base_files.copy()
from aux_menus import SPECS
for name in list(MODES)+list(SPECS):files[name]=(B/(name+'.es')).read_bytes()
patch_iso('Phantom_Kingdom_A02_60FPS_JP_ES_Experimental',files,(B/'FONT_ES.ARC').read_bytes(),elf=bytes(b))
