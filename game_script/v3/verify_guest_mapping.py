"""Verify the NPC guest dialogue association against a locally decrypted EBOOT and START archive."""
import argparse,csv,pathlib,struct,sys
p=argparse.ArgumentParser()
p.add_argument('--elf',type=pathlib.Path,required=True)
p.add_argument('--start',type=pathlib.Path,required=True,help='Decompressed START archive')
p.add_argument('--extractor-dir',type=pathlib.Path,required=True)
p.add_argument('--output',type=pathlib.Path,required=True)
a=p.parse_args()
sys.path.insert(0,str(a.extractor_dir))
from extract_game_script import dsarc,U16,U32
elf=a.elf.read_bytes(); assert elf[:4]==b'\x7fELF'
base=0x08804000
phoff=U32(elf,28); ent=U16(elf,42); num=U16(elf,44)
ph=[struct.unpack_from('<8I',elf,phoff+i*ent) for i in range(num)]
def locate(va):
 rel=va-base
 for kind,off,vaddr,_,filesz,*rest in ph:
  if kind==1 and vaddr<=rel<vaddr+filesz:return off+rel-vaddr
 raise ValueError(hex(va))
def word(va):return U32(elf,locate(va))
# 088db398 reads actor class from s0+2, divides by ten (s5=10), uses
# table at 0898c140 and writes dialogue ID to instance offset 0xCBA.
assert word(0x088db398)==0x86040002
assert word(0x088db3d0)==0x8c218140
char=dsarc(a.start.read_bytes())['CHAR.DAT']; classes={}
for i in range(U32(char,0)):
 r=char[8+i*338:8+(i+1)*338]
 name=r[:22].split(b'\0',1)[0].decode('cp932')
 cls=U16(r,130)//10
 classes.setdefault(cls,set()).add(name)
voices={1000:'castille',1001:'etna',1002:'flonne',1003:'laharl',1004:'asagi',1005:'valvoga',1006:'babylon',1007:'seedle',1008:'kingdark',1009:'zetta',1010:'prinny',1011:'prinny_baal',1012:'salome',1013:'alex',1014:'pram',1015:'petta'}
rows=[]
for cls in range(1,75):
 slot=0x0898c140+4*(cls-1)
 branch=word(slot)+base
 if not 0x088db538<=branch<=0x088db7cc:continue
 ins=word(branch)
 assert ins>>16 in (0x2404,0x3404),(hex(branch),hex(ins))
 guest=ins&0xffff
 assert word(branch+4)==0xa6240cba,(hex(branch),hex(word(branch+4)))
 rows.append(dict(source_id=guest,class_id=cls,class_ids_raw=f'{cls*10}–{cls*10+9}',char_names=' / '.join(sorted(classes[cls])),voice_id=voices[guest],table_slot=f'0x{slot:08x}',branch=f'0x{branch:08x}',store=f'0x{branch+4:08x}',evidence='CHAR.DAT + EBOOT dispatch 0x088db398–0x088db414; instance offset 0xCBA'))
assert set(voices)=={r['source_id'] for r in rows},rows
with a.output.open('w',encoding='utf-8',newline='') as f:
 w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(sorted(rows,key=lambda x:x['source_id']))
