"""Build cumulative A16; original Japanese ISO is the xdelta source."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'game_script_v2/tools'),str(W/'fontkit'),str(W/'v6')]
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
from compose import compose
from vcdiff import windows
from repack import yk_literal
base=W/'v15/Phantom_Kingdom_A15_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A16_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
changes=[];assets=[]
def archive(raw,parts):
 h=(16+48*len(parts)+511)//512*512;b=bytearray(raw[:h])
 for i,(name,v) in enumerate(parts.items()):
  struct.pack_into('<II',b,16+48*i+40,len(v),len(b));b.extend(v);b.extend(bytes((-len(b))%512))
 assert dsarc(b)==parts
 return bytes(b)
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with base.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'))
 ent=pspfs(mm[off:off+size])
 def get(n):p,z=ent[n];return mm[off+p:off+p+z]
 def update(n,v):
  p,z=ent[n];cap=min([q for q,k in ent.values() if q>p]+[size])-p
  assert len(v)<=cap,(n,len(v),cap)
  if v==get(n):return
  changes.append((off+p,v))
  if len(v)!=z:changes.append((off+16+32*list(ent).index(n)+24,struct.pack('<II',len(v),p)))
  assets.append(dict(name=n,before=z,after=len(v),capacity=cap))
 raw=ykcmp(get('START.KS4'));parts=dsarc(raw);orig=parts.copy()
 parts['ANM0000.DAT']=(B/'native/ANM0000.DAT').read_bytes();assert len(parts['ANM0000.DAT'])==len(orig['ANM0000.DAT'])
 packed=yk_literal(archive(raw,parts));assert dsarc(ykcmp(packed))==parts
 assert all(parts[k]==orig[k] for k in parts if k!='ANM0000.DAT')
 update('START.KS4',packed)
 chunks=sorted(n for n in ent if n.startswith('START2_'))
 raw=b''.join(get(n) for n in chunks);parts2=dsarc(raw);orig2=parts2.copy()
 for p in sorted((B/'native').glob('*.IMY')):
  if p.name in parts2:parts2[p.name]=p.read_bytes();assets.append(dict(name='START2/'+p.name,before=len(orig2[p.name]),after=len(parts2[p.name])))
 new=archive(raw,parts2);assert len(new)<=len(raw),(len(new),len(raw));new=new.ljust(len(raw),b'\0');assert dsarc(new)==parts2
 cur=0
 for n in chunks:
  p,z=ent[n];q=new[cur:cur+z];cur+=z
  if q!=get(n):changes.append((off+p,q))
 assert cur==len(new)
 for p in sorted((B/'native').glob('CGMODE*.IMY')):update(p.name,p.read_bytes())
 _,eo,ez=next(t for t in iso if t[0].endswith('/EBOOT.BIN'));eh=hashlib.sha256(mm[eo:eo+ez]).hexdigest()
changes.sort();assert all(x+len(v)<=y for (x,v),(y,_) in zip(changes,changes[1:]))
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
delta.write_bytes(compose(base.with_suffix('.xdelta').read_bytes(),changes))
with jp.open('rb') as f,target.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as dst:
 d=delta.read_bytes();end=0
 for win in windows(d):
  for pos,n,add,s in win:
   assert pos==end and dst[pos:pos+n]==(d[add:add+n] if add is not None else src[s:s+n]);end+=n
 assert end==len(dst)
 assert hashlib.sha256(dst[eo:eo+ez]).hexdigest()==eh
 ent2=pspfs(dst[off:off+size]);p,z=ent2['START.KS4'];assert dsarc(ykcmp(dst[off+p:off+p+z]))==parts
 assert dsarc(b''.join(dst[off+ent2[n][0]:off+ent2[n][0]+ent2[n][1]] for n in chunks))==parts2
 for p in (B/'native').glob('CGMODE*.IMY'):
  o,z=ent2[p.name];assert dst[off+o:off+o+z]==p.read_bytes()
r=json.loads((B/'GRAPHICS_A16.json').read_text());s=json.loads((B/'SECONDARY_A16.json').read_text())
report=dict(version='A16',base='A15',assets=assets,atlas_slots=len(r),secondary_slots=len(s),changed_atlas=sum(x['changed'] for x in r),changed_secondary=sum(x['changed'] for x in s),native_y_failures=sum(abs(x['margins'][0]-x['margins'][1])>1 for x in r+s if 'margins' in x),banner_fill=[x['fill_bounds'] for x in r if x['asset']=='MES_MJ'],full_delta_verified=True,script_and_dialogue_unchanged=True,eboot_unchanged=True,source_sha256=digest(jp),target_sha256=digest(target),patch_sha256=digest(delta),patch_bytes=delta.stat().st_size)
(B/'QA_PATCH_A16.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('PASS',report,flush=True)
