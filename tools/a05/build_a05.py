"""A05: cumulative Japanese-ISO patch, preserving all A04 non-graphic changes."""
from pathlib import Path
import sys,struct,hashlib,mmap,json,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,dsarc
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
from imy_native import unpack,info
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=W/'v7/Phantom_Kingdom_A04_JP_ES_Experimental.iso'
jp=next(W.glob('*.iso'))
old_delta=base.with_suffix('.xdelta')
target=B/'Phantom_Kingdom_A05_JP_ES_Experimental.iso'
delta=target.with_suffix('.xdelta')
original=(W/'start2.raw').read_bytes()
files=dsarc(original);newfiles=files.copy();assets=[]
for p in sorted((B/'native').glob('*.IMY')):
 old,new=files[p.name],p.read_bytes()
 a,c=unpack(old);b,d=unpack(new)
 assert a.shape==b.shape and (c==d).all() and info(old)[3:]==info(new)[3:]
 assert (a!=b).any()
 newfiles[p.name]=new
 assets.append(dict(asset=p.name,old_bytes=len(old),new_bytes=len(new),dimensions=list(a.shape[::-1]),bpp=info(old)[3],palette_identical=True,changed_pixels=int((a!=b).sum())))
head_size=((16+48*len(files)+511)//512)*512
archive=bytearray(original[:head_size])
for i,(name,blob) in enumerate(newfiles.items()):
 struct.pack_into('<II',archive,16+48*i+40,len(blob),len(archive))
 archive.extend(blob);archive.extend(bytes((-len(archive))%512))
assert len(archive)<=len(original)
archive.extend(bytes(len(original)-len(archive)))
assert dsarc(archive)==newfiles
# Find correct START2 in A04 PSPFS and assert chunk offsets are contiguous.
with base.open('rb') as f:
 _,data_off,data_size=next(x for x in iso_files(f) if x[0].endswith('/DATA.DAT'))
 f.seek(data_off);header=f.read(16)
 count=struct.unpack_from('<I',header,8)[0]
 table=f.read(count*32)
 entries=[]
 for i in range(count):
  rec=table[32*i:32*(i+1)]
  name=rec[:24].split(b'\0')[0].decode(errors='replace')
  n,o=struct.unpack_from('<II',rec,24)
  if name.startswith('START2'):entries.append((name,n,o))
 print('START2',entries,flush=True)
 assert sum(n for _,n,_ in entries)==len(original)
 entries.sort(key=lambda x:x[0])
 changes=[];cur=0
 for _,n,o in entries:
  f.seek(data_off+o);assert f.read(n)==original[cur:cur+n]
  changes.append((data_off+o,bytes(archive[cur:cur+n])))
  cur+=n
 assert cur==len(original)
off=changes[0][0]
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for p,blob in changes:f.seek(p);f.write(blob)
delta.write_bytes(compose(old_delta.read_bytes(),changes))
# Verify cumulative delta against exact complete A05 ISO.
d=delta.read_bytes()
with jp.open('rb') as f, target.open('rb') as t, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(t.fileno(),0,access=mmap.ACCESS_READ) as dst:
 end=0
 for win in windows(d):
  for pos,n,add,s in win:
   assert pos==end and dst[pos:pos+n]==(d[add:add+n] if add is not None else src[s:s+n])
   end+=n
 assert end==len(dst)
report={'version':'A05','base':'A04','source_sha256':digest(jp),'a04_sha256':digest(base),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'archive_bytes':len(archive),'archive_offset':off,'archive_entries':len(files),'atlas_count':len(assets),'unchanged_entries':len(files)-len(assets),'graphic_labels':len(json.loads((B/'GRAPHICS_MASTER_A05.json').read_text())),'full_delta_verified':True,'assets':assets}
(B/'QA_PATCH_A05.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(report,indent=2,ensure_ascii=False))
