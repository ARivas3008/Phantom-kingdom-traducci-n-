"""Cumulative native graphics A10. All caption slots remain at original offsets."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,pspfs,dsarc
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
base=W/'v10/Phantom_Kingdom_A09_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A10_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
changes=[];assets=[]
with base.open('rb') as f:
 _,off,size=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(size);ent=pspfs(data)
 def update(n,v):
  o,z=ent[n];limit=min([p for m,(p,k) in ent.items() if p>o]+[size])
  assert len(v)<=limit-o,(n,o,z,len(v),limit)
  assert all(o+len(v)<=p or p+k<=o for m,(p,k) in ent.items() if m!=n),(n,len(v))
  if v==data[o:o+z]:return
  changes.append((off+o,v))
  if len(v)!=z:changes.append((off+16+32*list(ent).index(n)+24,struct.pack('<II',len(v),o)))
  assets.append({'name':n,'old_size':z,'new_size':len(v),'offset':o})
 for p in sorted((B/'native').glob('ANM*.DAT')):update(p.name,p.read_bytes())
 for n in ['CGMODE1_01.IMY','CGMODE2_01.IMY']:update(n,(B/'native'/n).read_bytes())
 n='SYS.DAT2';o,z=ent[n];old=data[o:o+z];parts=dsarc(old);new=parts.copy()
 for nm in ['NODATA.PNG','SAVE.PNG']:new[nm]=(B/'native'/nm).read_bytes()
 hdr=(16+48*len(parts)+511)//512*512;arc=bytearray(old[:hdr])
 for i,(nm,v) in enumerate(new.items()):
  struct.pack_into('<II',arc,16+i*48+40,len(v),len(arc));arc.extend(v);arc.extend(bytes((-len(arc))%512))
 assert dsarc(arc)==new;update(n,bytes(arc))
 del data
changes.sort();assert all(x+len(v)<=y for (x,v),(y,_) in zip(changes,changes[1:]))
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
with target.open('rb') as f:
 f.seek(off);t=pspfs(f.read(size))
 for a in assets:assert t[a['name']]==(a['offset'],a['new_size'])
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
m=json.loads((B/'CAPTION_MASTER_A10.json').read_text());failed=json.loads((B/'CAPTION_FAILURES_A10.json').read_text());assert len(m)==77 and not failed
report={'version':'A10','base':'A09','assets':assets,'caption_slots':len(m),'unique_caption_images':len(set(r['id'] for r in m)),'failed_caption_slots':0,'source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'full_delta_verified':True}
(B/'QA_PATCH_A10.json').write_text(json.dumps(report,indent=2));print('PASS',report['patch_bytes'],len(assets))
