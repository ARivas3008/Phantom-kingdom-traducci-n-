"""Cumulative A15. Preserve A14 except dialogue tables. Grow archive if necessary."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil,collections
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'game_script_v2/tools'),str(W/'fontkit'),str(W/'v6')]
from extract_game_script import iso_files,pspfs,dsarc,ykcmp,records
from compose import compose,encode_window
from vcdiff import windows
from repack import yk_literal,align
base=W/'v14/Phantom_Kingdom_A14_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A15_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
changes=[];assets=[];tail=b''
with base.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'))
 ent=pspfs(mm[off:off+size]);o,z=ent['START.KS4'];raw=ykcmp(mm[off+o:off+o+z]);parts=dsarc(raw)
 import distribution as d
 assert d.a.make_script()==parts['SCRIPT.DAT'],'SCRIPT previous binary divergence'
 for n in ('TALK.DAT','PEOPLETALK.DAT','TOWNTALK.DAT'):
  v=(B/n).read_bytes();p=parts[n]
  x=list(records(n,p));y=list(records(n,v));assert len(x)==len(y) and [t[1] for t in x]==[t[1] for t in y]
  assets.append(dict(name=n,before=len(p),after=len(v),changed_records=sum(a[4]!=b[4] for a,b in zip(x,y)),records=len(x)))
  parts[n]=v
 h=(16+48*len(parts)+511)//512*512;b=bytearray(raw[:h])
 for i,(name,v) in enumerate(parts.items()):
  struct.pack_into('<II',b,16+48*i+40,len(v),len(b));b.extend(v);b.extend(bytes((-len(b))%512))
 assert dsarc(b)==parts
 packed=yk_literal(b);assert dsarc(ykcmp(packed))==parts
 cap=min([p for p,n in ent.values() if p>o]+[size])-o
 if len(packed)<=cap:
  pos=o;changes.append((off+o,packed));mode='in_place'
 else:
  # A14's relocated EBOOT occupies the end of the original DATA.DAT extent.
  # Move that single trailing file after the expanded archive; preserve its bytes.
  trailing=[t for t in iso if t[1]>off]
  assert [t[0] for t in trailing]==['/PSP_GAME/SYSDIR/EBOOT.BIN'],trailing
  _,ep,el=trailing[0]
  first=align(len(mm),2048);pos=first-off
  tail=bytes(first-len(mm))+packed;tail+=bytes((-len(tail)-len(mm))%2048)
  new_ep=len(mm)+len(tail);newsize=new_ep-off
  tail+=mm[ep:ep+el];tail+=bytes((-len(tail)-len(mm))%2048)
  total=len(mm)+len(tail)
  def entry(p,n):return struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n)
  pat=entry(off,size);q=mm.find(pat,0,0x100000);assert q>=0 and mm.find(pat,q+1,0x100000)<0
  epat=entry(ep,el);eq=mm.find(epat,0,0x100000);assert eq>=0 and mm.find(epat,eq+1,0x100000)<0
  changes += [(eq,entry(new_ep,el)),(q,entry(off,newsize)), (16*2048+80,struct.pack('<I',total//2048)+struct.pack('>I',total//2048))]
  mode='relocated'
 changes.append((off+16+32*list(ent).index('START.KS4')+24,struct.pack('<II',len(packed),pos)))
 print('archive',mode,len(packed),'capacity',cap,'tail',len(tail),flush=True)
changes.sort()
shutil.copyfile(base,target)
with target.open('r+b') as f:
 for o,v in changes:f.seek(o);f.write(v)
 if tail:f.seek(0,2);f.write(tail)
out=bytearray(compose(base.with_suffix('.xdelta').read_bytes(),changes))
for i in range(0,len(tail),8<<20):
 v=tail[i:i+(8<<20)];out.extend(encode_window([('add',len(v),v)]))
delta.write_bytes(out)
with jp.open('rb') as f,target.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as src,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as dst:
 end=0
 for win in windows(out):
  for pos,n,add,s in win:
   assert pos==end and dst[pos:pos+n]==(out[add:add+n] if add is not None else src[s:s+n]);end+=n
 assert end==len(dst)
with target.open('rb') as f:
 listing=list(iso_files(f));_,o,z=next(t for t in listing if t[0].endswith('/DATA.DAT'));f.seek(o);data=f.read(z);e=pspfs(data);p,n=e['START.KS4'];assert dsarc(ykcmp(data[p:p+n]))==parts
report=dict(version='A15',base='A14',assets=assets,script_binary_unchanged=True,archive_placement=mode,archive_capacity=cap,archive_size=len(packed),append_bytes=len(tail),full_delta_verified=True,source_sha256=digest(jp),target_sha256=digest(target),patch_sha256=digest(delta),patch_bytes=delta.stat().st_size)
(B/'QA_PATCH_A15.json').write_text(json.dumps(report,indent=2));print('PASS',report,flush=True)
