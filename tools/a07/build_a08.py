"""A08: localized region plaque family, native 4bpp and original CLUT."""
from caption_render import *
from hashlib import file_digest
import shutil,mmap
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
base=B/'Phantom_Kingdom_A07_JP_ES_Experimental.iso'
target=B/'Phantom_Kingdom_A08_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta')
jp=next(W.glob('*.iso'))
names=['Inframundo de Zetta','Inframundo de Pram','Inframundo de Valvoga','Inframundo de Babylon','Inframundo de Alex','Más Allá de Seedle','Inframundo de Salomé']
oldslots=[(0,128,80,32),(80,128,96,32),(0,160,168,32),(0,192,112,32),(112,192,96,32),(0,224,112,32),(112,224,96,32)]
copies=[('ANM0103.DAT',0x22870),('ANM0108.DAT',0x180e0),('ANM0501.DAT',0x83490),('ANM2103.DAT',0x210c0)]
changes=[];assets=[]
with base.open('rb') as f:
 _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(z);ent=pspfs(data)
 for nm,p in copies:
  o,z=ent[nm];b=data[o:o+z];a,oldend=plane(b[p:]);q,t,i,rows,m,ofs=meta(b,p);cap=t-p
  recs=[(x,r) for x,r in rows if r[1]==768];assert [tuple(r[2:6]) for x,r in recs]==oldslots
  pal=np.frombuffer(b[q+m[10]+192:q+m[10]+256],np.uint8).reshape(16,4)
  for ink,inds in [(15,list(range(16))),(15,[0,3,6,9,12,15]),(14,[0,4,8,12,15]),(13,[0,4,8,12,15])]:
   new=a.copy();new[128:]=0;hq=Image.new('L',(256*S,128*S))
   for k,txt in enumerate(names):
    yy=18*k;mask=textmask(txt,248,18,ink,1.0,font=SERIF);hq.paste(mask,(0,yy*S))
    v=np.asarray(mask.resize((248,18),Image.Resampling.LANCZOS),np.float32)
    ii=np.array(inds);new[128+yy:128+yy+18,:248]=ii[np.abs(v[:,:,None]-pal[ii,3][None,None,:]).argmin(axis=2)]
   enc=encode(b[p:],new)
   if len(enc)<=cap:break
  assert len(enc)<=cap,(len(enc),cap);assert np.array_equal(a[:128],new[:128]);assert np.array_equal(plane(enc)[0],new)
  changes.append((off+o+p,enc.ljust(cap,b'\0')))
  fields=[]
  for k,(x,r) in enumerate(recs):
   uv=(0,128+k*18,248,18);changes.append((off+o+x+4,struct.pack('<4H',*uv)));fields.append({'offset':hex(x+4),'old':r[2:6],'new':uv})
  assets.append({'asset':nm,'offset':hex(p),'capacity':cap,'encoded_size':len(enc),'ink_height':ink,'indices':inds,'uv':fields})
  print(assets[-1])
  if nm=='ANM0103.DAT':
   hq.save(B/'hq/region_plaques_HQ.png')
   Image.fromarray(pal[new]).save(B/'preview/region_plaques_native.png')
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
 with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()
report={'version':'A08','base':'A07','source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'assets':assets,'names':names,'full_delta_verified':True}
(B/'QA_PATCH_A08.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('PASS',report['patch_bytes'],report['patch_sha256'])
