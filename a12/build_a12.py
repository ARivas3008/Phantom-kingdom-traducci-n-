"""Cumulative A12 on A11; original ISO → full xdelta. No game files are distributed."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'game_script_v2/tools'),str(W/'fontkit')]
from extract_game_script import iso_files,pspfs,dsarc
from compose import compose
from vcdiff import windows
base=W/'v11/Phantom_Kingdom_A11_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A12_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
changes=[];assets=[]
with base.open('rb') as f:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(size);ent=pspfs(data)
 # All extents known. Relocate only oversized resources into the retired START slot.
 live=sorted((p,p+n,k) for k,(p,n) in ent.items())
 holes=[];cursor=16+32*len(ent)
 for p,end,k in live:
  assert cursor<=p,(k,cursor,p)
  if p-cursor>=2048:holes.append([cursor,p])
  cursor=end
 if size-cursor>=2048:holes.append([cursor,size])
 def allocate(n):
  for h in holes:
   start=(h[0]+511)//512*512
   if start+n<=h[1]:h[0]=start+n;return start
  raise RuntimeError(('no capacity',n))
 def update(n,v):
  o,z=ent[n];limit=min([p for m,(p,k) in ent.items() if p>o]+[size])
  new=o if len(v)<=limit-o else allocate(len(v))
  assert all(new+len(v)<=p or p+k<=new for m,(p,k) in ent.items() if m!=n),(n,new,len(v))
  assert all(new+len(v)<=r['new_offset'] or r['new_offset']+r['new_size']<=new for r in assets),(n,new,len(v))
  changes.append((off+new,v))
  if (len(v),new)!=(z,o):changes.append((off+16+32*list(ent).index(n)+24,struct.pack('<II',len(v),new)))
  assets.append({'name':n,'old_size':z,'new_size':len(v),'old_offset':o,'new_offset':new})
 for p in sorted((B/'native').glob('BG*.MPB')):update(p.name,p.read_bytes())
 # Nested START2 archive; preserve all other components bit-identically.
 chunks=sorted((name,p,n) for name,(p,n) in ent.items() if name.startswith('START2_'))
 orig2=b''.join(data[p:p+n] for _,p,n in chunks);parts2=dsarc(orig2);pristine=parts2.copy()
 parts2['MES_MJ.IMY']=(B/'native/MES_MJ.IMY').read_bytes()
 header=(16+48*len(parts2)+511)//512*512;new2=bytearray(orig2[:header])
 for j,(name,v) in enumerate(parts2.items()):
  struct.pack_into('<II',new2,16+48*j+40,len(v),len(new2));new2.extend(v);new2.extend(bytes((-len(new2))%512))
 assert len(new2)<=len(orig2);new2.extend(bytes(len(orig2)-len(new2)));assert dsarc(new2)==parts2
 assert all(pristine[k]==parts2[k] for k in parts2 if k!='MES_MJ.IMY')
 cur=0
 for name,p,n in chunks:
  v=bytes(new2[cur:cur+n]);cur+=n
  if v!=data[p:p+n]:changes.append((off+p,v))
 assert cur==len(new2)
 # EBOOT: updated executable and ISO file directory extent.
 _,ep,el=next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN');elf=(B/'EBOOT_A12.elf').read_bytes()
 assert len(elf)<=((el+2047)//2048)*2048
 f.seek(0);h=f.read(0x100000)
 def entry(p,n):return struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n)
 rec=h.find(entry(ep,el));assert rec>=0 and h.find(entry(ep,el),rec+1)<0
 changes.extend([(rec,entry(ep,len(elf))),(ep,elf)])
del data
changes.sort();assert all(x+len(v)<=y for (x,v),(y,_) in zip(changes,changes[1:]))
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
with target.open('rb') as f:
 iso=list(iso_files(f));assert next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN')[2]==len(elf)
 f.seek(off);data=f.read(size);t=pspfs(data);assert list(t)==list(ent)
 for a in assets:
  assert t[a['name']]==(a['new_offset'],a['new_size'])
  u,z=t[a['name']];assert data[u:u+z]==(B/'native'/a['name']).read_bytes()
 live=sorted((p,p+n,k) for k,(p,n) in t.items())
 assert all(e<=p2 for (_,e,_),(p2,_,_) in zip(live,live[1:]))
del data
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
report={'version':'A12','base':'A11','assets':assets,'backgrounds_audited':96,'backgrounds_translated':len(assets),'banner_slots':6,'keyboard':json.loads((B/'KEYBOARD_A12.json').read_text()),'source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'full_delta_verified':True}
(B/'QA_PATCH_A12.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('PASS',report['patch_bytes'],len(assets))
