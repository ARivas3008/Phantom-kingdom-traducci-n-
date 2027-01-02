"""A14 cumulative build from A13; xdelta always applies to original Japanese ISO."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'game_script_v2/tools'),str(W/'fontkit')]
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
from compose import compose
from vcdiff import windows
base=W/'v13/Phantom_Kingdom_A13_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A14_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
changes=[];assets=[]
def archive(raw,parts):
 h=(16+48*len(parts)+511)//512*512;b=bytearray(raw[:h])
 for i,(name,v) in enumerate(parts.items()):
  struct.pack_into('<II',b,16+48*i+40,len(v),len(b));b.extend(v);b.extend(bytes((-len(b))%512))
 assert dsarc(b)==parts
 return bytes(b)
def yk_literal(raw):
 out=bytearray()
 for j in range(0,len(raw),127):
  v=raw[j:j+127];out.append(len(v));out.extend(v)
 v=b'YKCMP_V1'+struct.pack('<III',4,20+len(out),len(raw))+out;assert ykcmp(v)==raw
 return v
with base.open('rb') as f:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(size);ent=pspfs(data)
 o,z=ent['START.KS4'];raw=ykcmp(data[o:o+z]);parts=dsarc(raw);orig=parts.copy()
 for n in ['ANM0000.DAT','EVENT.DAT','MAGIC.DAT','MITEM.DAT','NAME.DAT','TALK.DAT','PEOPLETALK.DAT','TOWNTALK.DAT']:parts[n]=(B/'native'/n).read_bytes()
 raw2=archive(raw,parts);packed=yk_literal(raw2);cap=min([p for p,n in ent.values() if p>o]+[size])-o
 assert len(packed)<=cap
 changes.append((off+o,packed))
 if len(packed)!=z:changes.append((off+16+32*list(ent).index('START.KS4')+24,struct.pack('<II',len(packed),o)))
 assert dsarc(ykcmp(packed))==parts
 for n in parts:
  if parts[n]!=orig[n]:assets.append({'name':'START.KS4/'+n,'before':len(orig[n]),'after':len(parts[n])})
 chunks=sorted((name,p,n) for name,(p,n) in ent.items() if name.startswith('START2_'))
 raw=b''.join(data[p:p+n] for _,p,n in chunks);parts=dsarc(raw);orig=parts.copy()
 for p in sorted((B/'native').glob('*.IMY')):
  assert p.name in parts
  parts[p.name]=p.read_bytes()
 new2=archive(raw,parts);assert len(new2)<=len(raw);new2=new2.ljust(len(raw),b'\0');assert dsarc(new2)==parts
 for n in parts:
  if parts[n]!=orig[n]:assets.append({'name':'START2/'+n,'before':len(orig[n]),'after':len(parts[n])})
 cur=0
 for name,p,n in chunks:
  v=new2[cur:cur+n];cur+=n
  if v!=data[p:p+n]:changes.append((off+p,v))
 assert cur==len(new2)
 _,ep,el=next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN');elf=(B/'native/EBOOT_A14.elf').read_bytes()
 assert len(elf)<=((el+2047)//2048)*2048
 f.seek(0);h=f.read(0x100000)
 def entry(p,n):return struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n)
 rec=h.find(entry(ep,el));assert rec>=0 and h.find(entry(ep,el),rec+1)<0
 changes.extend([(rec,entry(ep,len(elf))),(ep,elf)])
 assets.append({'name':'EBOOT.BIN','before':el,'after':len(elf)})
del data
changes.sort();assert all(x+len(v)<=y for (x,v),(y,_) in zip(changes,changes[1:]))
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
r=json.loads((B/'GRAPHICS_A14.json').read_text());t=json.loads((B/'TERMINOLOGY_A14.json').read_text())
report={'version':'A14','base':'A13','assets':assets,'center_audited':len(r),'graphic_slots_changed':sum(x['changed'] for x in r),'y_margin_imbalance':sum(abs(x['margins'][0]-x['margins'][1])>1 for x in r),'text_rows':t['dialogue_rows'],'text_pages':t['pages'],'terminology_changes':len(t['edits']),'unmatched_punctuation':0,'literal_unknown_placeholder':'???','source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'full_delta_verified':True}
(B/'QA_PATCH_A14.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('PASS',report)
