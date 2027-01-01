"""Audit a local dump made by the original game's installed-data reader."""
from pathlib import Path
import sys,hashlib,json,collections,struct
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,pspfs,ykcmp
jp=next(W.glob('*.iso'));dump=B/'qa/ms/DATA2.inspect'
a=dump.read_bytes()
with jp.open('rb') as f:
 ls=list(iso_files(f));_,off,size=next(t for t in ls if t[0].endswith('/DATA.DAT'));f.seek(off);b=f.read(size)
 _,off2,size2=next(t for t in ls if t[0].endswith('/DATA2.DAT'));f.seek(off2);enc=f.read(size2)
x,y=pspfs(a),pspfs(b)
same=[];recompressed=[];different=[];unique=[];rows=[]
for n,(o,z) in x.items():
 v=a[o:o+z]
 if n not in y:status='unique';unique.append(n)
 else:
  p,k=y[n];base=b[p:p+k]
  if v==base:status='byte_identical';same.append(n)
  elif v[:12]==base[:12] and v[12:20]==base[12:20]==b'YKCMP_V1' and ykcmp(v[12:])==ykcmp(base[12:]):status='decoded_identical';recompressed.append(n)
  else:status='different';different.append(n)
 rows.append((n,o,z,status))
assert not unique and not different
out={'encrypted_bytes':len(enc),'encrypted_sha256':hashlib.sha256(enc).hexdigest(),'decoded_bytes':len(a),'decoded_sha256':hashlib.sha256(a).hexdigest(),'format':'PSPFS_V1','count':len(x),'source_count':len(y),'byte_identical':len(same),'decompressed_identical':len(recompressed),'distinct_payloads':len(different),'cache_only_resources':len(unique),'types':dict(collections.Counter(n.rsplit('.',1)[-1] for n in x)),'cache_overrides':['START.KS4','CGMODE1_01.IMY','CGMODE2_01.IMY'],'result':'No additional text or graphics unique to DATA2; all cached payloads proven identical to the matching original DATA.DAT resource after decompression.','method':'Native installed-data read in PPSSPP on disposable local ISO diagnostic; no key, plaintext dump or original game bytes included in distribution.'}
(B/'DATA2_AUDIT_A06.json').write_text(json.dumps(out,indent=2))
(B/'DATA2_INDEX_A06.tsv').write_text('name\toffset\tsize\tstatus\n'+'\n'.join('\t'.join(map(str,r)) for r in rows))
print(json.dumps(out,indent=2))
