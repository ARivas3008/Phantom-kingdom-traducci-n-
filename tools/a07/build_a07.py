"""Cumulative A07: patch the additional native 32-bit atlas, preserve all A06 data."""
from pathlib import Path
import sys,struct,json,hashlib,mmap,shutil
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'game_script_v2/tools'));from extract_game_script import iso_files,pspfs,dsarc,ykcmp
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
from imy_a07 import plane
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base=W/'v9/Phantom_Kingdom_A06_JP_ES_Experimental.iso';jp=next(W.glob('*.iso'))
target=B/'Phantom_Kingdom_A07_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta')
changes=[];assets=[]
with base.open('rb') as f:
 iso=list(iso_files(f));_,off,size=next(t for t in iso if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(size);ent=pspfs(data)
 o,z=ent['START.KS4'];packed=data[o:o+z];raw=bytearray(ykcmp(packed));oldparts=dsarc(raw)
 a=bytearray(oldparts['ANM0000.DAT']);idx=0x1ff60;cap=0x21c80-idx
 native=(B/'native/ANM_1ff60.IMY').read_bytes();before=a[:];assert len(native)<=cap
 a[idx:idx+cap]=native.ljust(cap,b'\0')
 assert a[:idx]==before[:idx] and a[idx+cap:]==before[idx+cap:]
 assert (plane(a[idx:])[0]==plane(native)[0]).all()
 i=list(oldparts).index('ANM0000.DAT');an,ap=struct.unpack_from('<II',raw,16+i*48+40);assert an==len(a)
 raw[ap:ap+an]=a
 assert dsarc(raw)['ANM0000.DAT']==a
 assert all(dsarc(raw)[n]==v for n,v in oldparts.items() if n!='ANM0000.DAT')
 body=bytearray()
 for j in range(0,len(raw),127):
  v=raw[j:j+127];body.append(len(v));body.extend(v)
 start=b'YKCMP_V1'+struct.pack('<III',4,20+len(body),len(raw))+body
 assert len(start)==z and ykcmp(start)==raw
 changes.append((off+o,start));assets.append({'name':'START.KS4/ANM0000.DAT/IMY@0x1ff60','old_size':cap,'new_size':len(native),'container_size':z})
 # In-place captions: exact native slots plus explicitly recorded sprite UV fields.
 master=json.loads((B/'CAPTION_MASTER_A07.json').read_text())
 for nm in sorted({x['asset'] for x in master}):
  pos,sz=ent[nm];orig=data[pos:pos+sz];new=(B/'native'/nm).read_bytes()
  assert len(new)==sz,(nm,len(new),sz)
  ranges=[]
  for x in master:
   if x['asset']!=nm:continue
   a=int(x['offset'],16);ranges.append((a,a+x['capacity']))
   ranges.extend((int(k,16),int(k,16)+2) for k,v in x['metadata_changes'])
  # Merge overlapped or adjacent fields, verify all untouched bytes.
  merged=[]
  for a,b in sorted(ranges):
   if merged and merged[-1][1]>=a:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
   else:merged.append((a,b))
  end=0
  for a,b in merged:
   assert orig[end:a]==new[end:a],(nm,end,a)
   if orig[a:b]!=new[a:b]:changes.append((off+pos+a,new[a:b]))
   end=b
  assert orig[end:]==new[end:]
  assets.append({'name':nm,'size':sz,'caption_count':sum(x['asset']==nm for x in master),'changed_bytes':sum(b-a for a,b in merged)})
 # Two immediate-built labels in the battle action selector. Preserve PSP
 # circle prompt and native renderer; no runtime timing change.
 _,ep,el=next(t for t in iso if t[0]=='/PSP_GAME/SYSDIR/EBOOT.BIN')
 f.seek(ep);elf=f.read(el)
 def imm_label(addrs,text,size):
  raw=(bytes.fromhex('819b')+text.encode('ascii')+b'\0').ljust(size,b'\0')
  assert len(raw)==size
  words=struct.unpack('<'+'I'*(size//4),raw)
  for j,(v,addresses) in enumerate(zip(words,addrs)):
   if len(addresses)==2:
    hi=((v+0x8000)>>16)&0xffff;lo=v&0xffff
    replacements=(0x3c040000|hi,0x24840000|lo)
   else:
    assert v<=0xffff
    replacements=(0x34050000|v,)
   for address,word in zip(addresses,replacements):
    p=address-0x08804000+0xc0
    old=struct.unpack_from('<I',elf,p)[0]
    assert old>>16 in (0x3c04,0x2484,0x3405),(hex(address),hex(old))
    changes.append((ep+p,struct.pack('<I',word)))
  assets.append({'name':'EBOOT.BIN/selector/'+text,'size':size,'address':hex(addrs[0][0])})
 imm_label([(0x0888f298,0x0888f29c),(0x0888f2a4,0x0888f2a8),(0x0888f2ac,)],'Acciones',12)
 imm_label([(0x0888f2dc,0x0888f2e0),(0x0888f2e8,0x0888f2ec),(0x0888f2f4,0x0888f2f8),(0x0888f2fc,)],'Desplegar',16)
 # Optional additional in-place edits from explicit QA (no game state modifications).
 p=B/'EXTRA_EDITS.json'
 if p.exists():
  for e in json.loads(p.read_text()):
   addr=e['offset'];old=bytes.fromhex(e['old']);new=bytes.fromhex(e['new']);assert len(old)==len(new)
   f.seek(addr);assert f.read(len(old))==old
   changes.append((addr,new));assets.append({'name':e['name'],'offset':addr,'size':len(new)})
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
report={'version':'A07','base':'A06','source_sha256':digest(jp),'base_sha256':digest(base),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'assets':assets,'graphics_labels':len(json.loads((B/'GRAPHICS_MASTER_A07.json').read_text())),'full_delta_verified':True,'narrative_captions':{'copies':len(master),'unique':len({x['id'] for x in master}),'assets':len({x['asset'] for x in master}),'preserved_fictional_glyph_atlas_copies':11},'animation_audit':{'total':329,'decoded':329,'native_16_bit_commands':209,'native_32_bit_commands':120}}
(B/'QA_PATCH_A07.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
