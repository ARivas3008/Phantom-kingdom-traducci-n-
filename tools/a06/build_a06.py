"""Cumulative A06, native resources and a cache-selection fix."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,pspfs,dsarc,ykcmp
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
from cache_route import change_elf
from imy_native import unpack,info
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=W/'v8/Phantom_Kingdom_A05_JP_ES_Experimental.iso';jp=next(W.glob('*.iso'))
target=B/'Phantom_Kingdom_A06_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta')
changes=[];assets=[]
with base.open('rb') as f:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'))
 f.seek(off);data=f.read(size);ent=pspfs(data)
 def update(n,blob,new_off=None):
  o,k=ent[n];index=list(ent).index(n);new_off=o if new_off is None else new_off
  if new_off==o:assert len(blob)<=k
  else:
   assert all(new_off+len(blob)<=p or p+z<=new_off for name,(p,z) in ent.items() if name!=n)
  changes.append((off+16+index*32+24,struct.pack('<II',len(blob),new_off)))
  changes.append((off+new_off,blob))
  assets.append({'name':n,'old_size':k,'new_size':len(blob),'old_offset':o,'new_offset':new_off})
 for n in ['CGMODE1_01.IMY','CGMODE2_01.IMY']:
  o,z=ent[n];old=data[o:o+z];new=(B/'native'/n).read_bytes();a,p=unpack(old);aa,pp=unpack(new);assert a.shape==aa.shape and (p==pp).all()
  update(n,new)
 o,z=ent['SYS.DAT2'];old=data[o:o+z];parts=dsarc(old);newparts=parts.copy()
 for nm in ['NODATA.PNG','SAVE.PNG']:newparts[nm]=(B/'native'/nm).read_bytes()
 hdr=(16+48*len(parts)+511)//512*512;arc=bytearray(old[:hdr])
 for i,(n,v) in enumerate(newparts.items()):
  struct.pack_into('<II',arc,16+i*48+40,len(v),len(arc));arc.extend(v);arc.extend(bytes((-len(arc))%512))
 assert dsarc(arc)==newparts
 # Reuse the retired original START.KS4 slot. Its live replacement was relocated by A04.
 old_start=122368;assert ent['START.KS4'][0]!=old_start
 update('SYS.DAT2',bytes(arc),old_start)
 # Animation-owned labels: replace only ANM0000.DAT in the translated START archive.
 o,z=ent['START.KS4'];packed=data[o:o+z];raw=bytearray(ykcmp(packed));oldparts=dsarc(raw)
 anm=(B/'ANM0000.DAT.es').read_bytes();assert len(anm)==len(oldparts['ANM0000.DAT'])
 i=list(oldparts).index('ANM0000.DAT');an,ap=struct.unpack_from('<II',raw,16+i*48+40);assert an==len(anm)
 raw[ap:ap+an]=anm
 assert dsarc(raw)['ANM0000.DAT']==anm
 assert all(dsarc(raw)[n]==v for n,v in oldparts.items() if n!='ANM0000.DAT')
 # Original A04/A05 literal YKCMP representation is deterministic and fixed-size.
 body=bytearray()
 for j in range(0,len(raw),127):
  v=raw[j:j+127];body.append(len(v));body.extend(v)
 start=b'YKCMP_V1'+struct.pack('<III',4,20+len(body),len(raw))+body
 assert len(start)==z and ykcmp(start)==raw
 update('START.KS4',start)
 # This resource carries an exact duplicate of the 19f00 atlas.
 nm='ANM0704.DAT';o,z=ent[nm];v=bytearray(data[o:o+z]);a=0x89680
 orig=dsarc((W/'start.dec').read_bytes())['ANM0000.DAT']
 assert v[a:a+8052]==orig[0x19f00:0x19f00+8052]
 r=(B/'native/ANM_19f00.IMY').read_bytes();assert len(r)<=8052
 v[a:a+8052]=r.ljust(8052,b'\0')
 update(nm,bytes(v))
 # Synchronize CONFINE with the contextual V4 glossary: Confinar vs Invocar.
 chunks=sorted((name,p,n) for name,(p,n) in ent.items() if name.startswith('START2_'))
 orig2=b''.join(data[p:p+n] for _,p,n in chunks);parts2=dsarc(orig2);parts2['NUMBER_2.IMY']=(B/'native/NUMBER_2.IMY').read_bytes()
 header=(16+48*len(parts2)+511)//512*512;new2=bytearray(orig2[:header])
 for j,(name,v) in enumerate(parts2.items()):
  struct.pack_into('<II',new2,16+48*j+40,len(v),len(new2));new2.extend(v);new2.extend(bytes((-len(new2))%512))
 assert len(new2)<=len(orig2);new2.extend(bytes(len(orig2)-len(new2)));assert dsarc(new2)==parts2
 cur=0
 for name,p,n in chunks:
  v=bytes(new2[cur:cur+n]);cur+=n
  if v!=data[p:p+n]:changes.append((off+p,v))
 assert cur==len(new2)
 # Apply compatibility hook; update embedded loading texture without moving native references.
 _,ep,el=next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN');f.seek(ep);elf=bytearray(f.read(el))
 assert elf== (W/'v7/EBOOT_A04.elf').read_bytes()
 elf=change_elf(elf);n=(B/'native/EBOOT_LOADING.IMY').read_bytes();assert len(n)<=1730
 old=elf[0x1bda38:0x1bda38+1730];aa,p=unpack(old);bb,pp=unpack(n);assert aa.shape==bb.shape and (p==pp).all()
 elf[0x1bda38:0x1bda38+1730]=n.ljust(1730,b'\0')
 assert len(elf)<=((el+2047)//2048)*2048
 f.seek(0);h=f.read(0x100000)
 def entry(p,n):return struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n)
 rec=h.find(entry(ep,el));assert rec>=0 and h.find(entry(ep,el),rec+1)<0
 changes.extend([(rec,entry(ep,len(elf))),(ep,bytes(elf))])
 (B/'EBOOT_A06.elf').write_bytes(elf)
del data
changes.sort()
assert all(x+len(v)<=y for (x,v),(y,_) in zip(changes,changes[1:]))
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
with target.open('rb') as f:
 iso=list(iso_files(f));assert next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN')[2]==len(elf)
 f.seek(off);t=pspfs(f.read(size));assert list(t)==list(ent)
 for a in assets:assert t[a['name']]==(a['new_offset'],a['new_size'])
delta.write_bytes(compose(base.with_suffix('.xdelta').read_bytes(),changes))
d=delta.read_bytes()
with jp.open('rb') as f,target.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as dst:
 end=0
 for win in windows(d):
  for pos,n,add,s in win:
   assert pos==end and dst[pos:pos+n]==(d[add:add+n] if add is not None else src[s:s+n]);end+=n
 assert end==len(dst)
report={'version':'A06','base':'A05','source_sha256':digest(jp),'base_sha256':digest(base),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'assets':assets,'graphics_labels':len(json.loads((B/'GRAPHICS_MASTER_A06.json').read_text())),'cache_filter':['START.KS4','CGMODE1_01.IMY','CGMODE2_01.IMY'],'full_delta_verified':True}
(B/'QA_PATCH_A06.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
