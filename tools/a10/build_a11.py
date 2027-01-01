"""A11 save metadata text only; does not edit existing saves or IDs."""
from pathlib import Path
import sys,hashlib,mmap,shutil,json
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'game_script_v2/tools'),str(W/'fontkit')]
from extract_game_script import iso_files
from compose import compose
from vcdiff import windows
base=B/'Phantom_Kingdom_A10_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A11_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
with base.open('rb') as f:
 _,o,z=next(v for v in iso_files(f) if v[0].endswith('/EBOOT.BIN'));f.seek(o);elf=f.read(z)
ops=[
 (0x18d9f4,12,'%s　LV%4d',' %s  NV%4d'),
 (0x18da04,24,'本編クリア数　%3d回\n','Historia superada: %3d\n'),
 (0x18da1c,24,'追加クリア数　%3d回\n','Extras superados: %3d\n'),
 (0x18da34,44,'Phantom Kingdom PORTABLE Save_Data','Phantom Kingdom PORTABLE - Datos guardados'),
]
changes=[]
for at,size,before,after in ops:
 assert elf[at:at+size].split(b'\0')[0]==before.encode('cp932'),(at,elf[at:at+size],before)
 val=after.encode('ascii');assert len(val)<size,(at,len(val),size)
 changes.append((o+at,val.ljust(size,b'\0')))
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
delta.write_bytes(compose(base.with_suffix('.xdelta').read_bytes(),changes))
d=delta.read_bytes()
with jp.open('rb') as f,target.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as dst:
 end=0
 for win in windows(d):
  for pos,n,add,s in win:
   assert pos==end and dst[pos:pos+n]==(d[add:add+n] if add is not None else src[s:s+n]);end+=n
 assert end==len(dst)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
report={'version':'A11','base':'A10','source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'full_delta_verified':True,'save_metadata_offsets':[{'offset':hex(at),'capacity':size,'translation':after} for at,size,before,after in ops]}
(B/'QA_PATCH_A11.json').write_text(json.dumps(report,indent=2));print('PASS',report['patch_bytes'])
