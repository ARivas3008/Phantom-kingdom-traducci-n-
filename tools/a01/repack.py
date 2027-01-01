from pathlib import Path
import sys,struct,csv,json,mmap,hashlib
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'game_script_v2/tools'));from extract_game_script import *
sys.path.insert(0,str(B.parent/'fontkit'));from compose import encode_window;from vcdiff import windows
orig_iso=next(B.parent.glob('*.iso'))
start=(B.parent/'start.dec').read_bytes()
base_files=dsarc(start)
def u32(x):return struct.pack('<I',x)
def align(x,a=512):return (x+a-1)//a*a
def rebuild_table(nm,updates):
 b=base_files[nm];head,width,offpos=MODES[nm];n=U32(b,0);start=head+n*width+(n*4 if nm=='SCRIPT.DAT' else 0)
 h=bytearray(b[:start]);payload=bytearray()
 for i,s,r,o,x in records(nm,b):
  struct.pack_into('<I',h,head+i*width+offpos,len(payload));payload.extend(updates.get(i,x))
 if nm in ('PEOPLETALK.DAT','TOWNTALK.DAT'):struct.pack_into('<I',h,4,len(payload))
 return bytes(h+payload)
def archive(files):
 h=bytearray(start[:16+48*len(files)]);h.extend(bytes(align(len(h))-len(h)))
 for i,(name,b) in enumerate(files.items()):
  assert h[16+48*i:16+48*i+40].split(b'\0')[0].decode()==name
  p=len(h);struct.pack_into('<II',h,16+48*i+40,len(b),p);h.extend(b);h.extend(bytes(align(len(h))-len(h)))
 assert dsarc(h)==files
 return bytes(h)
def yk_literal(b):
 d=bytearray()
 for i in range(0,len(b),127):
  v=b[i:i+127];d.append(len(v));d.extend(v)
 ret=b'YKCMP_V1'+struct.pack('<III',4,20+len(d),len(b))+d
 assert ykcmp(ret)==b
 return bytes(ret)
def patch_iso(name,files,font,compress=None,elf=None):
 newstart=(compress or yk_literal)(archive(files));assert dsarc(ykcmp(newstart))==files
 with orig_iso.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
  catalog=list(iso_files(f));_,off,size=next(x for x in catalog if x[0].endswith('/DATA.DAT'))
  assert not any(p>off for _,p,n in catalog)
  ent=pspfs(mm[off:off+size]);h=mm[off:off+16+32*len(ent)]
  append=bytearray();first=align(len(mm),2048)
  def add_file(label,dst):
   pos=first+len(append);assert (pos-off)%512==0;append.extend(dst);append.extend(bytes(align(len(append),512)-len(append)))
   index=list(ent).index(label);old=ent[label];assert struct.unpack_from('<II',h,16+32*index+24)==(old[1],old[0])
   return off+16+32*index+24,struct.pack('<II',len(dst),pos-off)
  changes=[add_file('START.KS4',newstart),add_file('FONT.ARC',font)]
  append.extend(bytes(align(len(append),2048)-len(append)));newsize=first+len(append)-off;total=off+newsize
  def both(p,n):return struct.pack('<I',p//2048)+struct.pack('>I',p//2048)+struct.pack('<I',n)+struct.pack('>I',n)
  pat=both(off,size);q=mm.find(pat,0,0x10000);assert q>=0
  # directory records can be located beyond 0x10000 in this UMD; validate exact uniqueness.
  assert mm.find(pat,q+1,0x100000)<0
  changes.append((q,both(off,newsize)))
  # Optional native executable hook; preserve encrypted BOOT.BIN and all remaining files.
  if elf is not None:
   _,ep,el=next(t for t in catalog if t[0].endswith('/SYSDIR/EBOOT.BIN'))
   epat=both(ep,el);eq=mm.find(epat,0,0x10000);assert eq>=0
   if len(elf)<=el:changes.extend([(eq,both(ep,len(elf))),(ep,elf)])
   else:
    epos=first+len(append);assert epos%2048==0;append.extend(elf);append.extend(bytes(align(len(append),2048)-len(append)));changes.append((eq,both(epos,len(elf))))
   total=first+len(append)
  changes.append((16*2048+80,struct.pack('<I',total//2048)+struct.pack('>I',total//2048)))
  changes.sort()
  delta=B/(name+'.xdelta')
  with delta.open('wb') as g:
   g.write(bytes.fromhex('d6c3c40000'))
   for startpos in range(0,len(mm),8<<20):
    endpos=min(len(mm),startpos+(8<<20));cur=startpos;parts=[]
    for p,d in changes:
     if p+len(d)<=startpos or p>=endpos:continue
     a=max(p,startpos);z=min(p+len(d),endpos)
     if a>cur:parts.append(('copy',a-cur,cur))
     parts.append(('add',z-a,d[a-p:z-p]));cur=z
    if cur<endpos:parts.append(('copy',endpos-cur,cur))
    g.write(encode_window(parts))
   tail=bytes(first-len(mm))+append
   for i in range(0,len(tail),8<<20):
    part=tail[i:i+(8<<20)];g.write(encode_window([('add',len(part),part)]))
  target=B/(name+'.iso');d=delta.read_bytes()
  with target.open('wb') as g:
   for w in windows(d):
    for pos,n,add,source_off in w:
     assert g.tell()==pos;g.write(d[add:add+n] if add is not None else mm[source_off:source_off+n])
  with target.open('rb') as f2:
   listing=list(iso_files(f2));assert len(listing)==len(catalog);_,o,z=next(x for x in listing if x[0].endswith('/DATA.DAT'));assert (o,z)==(off,newsize);f2.seek(o);dat=f2.read(z)
   resources=pspfs(dat);assert list(resources)==list(ent)
   for n in resources:
    a,v=resources[n];old_a,old_v=ent[n]
    if n=='START.KS4':assert dsarc(ykcmp(dat[a:a+v]))==files
    elif n=='FONT.ARC':assert dat[a:a+v]==font
    else:assert (a,v)==(old_a,old_v) and dat[a:a+v]==mm[off+old_a:off+old_a+old_v]
   del dat
  print('delta size',delta.stat().st_size,'ISO',target.stat().st_size)
  return target,delta
if __name__=='__main__':
 r=list(csv.DictReader((B/'master/GAME_SCRIPT_MASTER_ES_V4.tsv').open(),delimiter='\t'))
 font=(B/'FONT_ES.ARC').read_bytes();m=json.loads((B/'FONT_MAP.json').read_text())['custom']
 def encode(t):
  return b''.join(bytes.fromhex(m[c]) if c in m else c.encode('cp932') for c in t)
 # test one full scene, keep all other original records.
 b=base_files['TALK.DAT'];i,s,h,o,x=next(q for q in records('TALK.DAT',b) if q[0]==1030)
 rr=[a for a in r if a['scene']=='TALK-1030'];buf=bytearray(x)
 for a in reversed(rr):
  p=int(a['record_offset']);n=int(a['byte_length']);raw=encode(a['jp']);assert x[p:p+n]==raw
  buf[p:p+n]=encode(a['es'])
 files=base_files.copy();files['TALK.DAT']=rebuild_table('TALK.DAT',{1030:bytes(buf)})
 patch_iso('PK_FONT_POC',files,font)
