"""Translate the 72 locked gallery thumbnails with their native palette and original number."""
from caption_render import *
from scipy.ndimage import binary_dilation,distance_transform_edt,convolve,maximum_filter
from imy_native import unpack,info
import shutil,mmap,hashlib
sys.path.insert(0,str(W/'fontkit'));from compose import compose;from vcdiff import windows
from extract_game_script import dsarc
base=B/'Phantom_Kingdom_A08_JP_ES_Experimental.iso';target=B/'Phantom_Kingdom_A09_JP_ES_Experimental.iso';delta=target.with_suffix('.xdelta');jp=next(W.glob('*.iso'))
with base.open('rb') as f:
 _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(z);ent=pspfs(data)
 o,z=ent['CGMODE.DAT'];old=data[o:o+z];parts=dsarc(old);newparts=parts.copy()
 print('original container',z,'entries',len(parts))
 assets=[]
 for nm,b in parts.items():
  if not nm.startswith('THUM_NP'):continue
  a,p=unpack(b);assert a.shape==(56,80)
  used=np.unique(a);assert (p[used,0]==p[used,1]).all() and (p[used,0]==p[used,2]).all()
  rgb=p[a,0].astype(float)
  # Remove the previous inscription only in its band. The underlying gray
  # emblem is retained elsewhere, including the original thumbnail number.
  mask=rgb>80;mask[:18]=False;mask[32:]=False
  mask=binary_dilation(mask,iterations=2);mask[:18]=False;mask[32:]=False
  ind=distance_transform_edt(mask,return_distances=False,return_indices=True)
  v=rgb.copy();v[mask]=rgb[tuple(ind)][mask]
  kernel=np.array([[0,.25,0],[.25,0,.25],[0,.25,0]])
  for _ in range(180):v[mask]=convolve(v,kernel,mode='nearest')[mask]
  bg=a.copy();bg[mask]=used[np.abs(v[mask,None]-p[used,0][None,:]).argmin(axis=1)]
  hq=textmask('Bloqueado',80,14,10,1.0,font=SERIF)
  alpha=np.asarray(hq.resize((80,14),Image.Resampling.LANCZOS),dtype=float)/255
  outer=np.asarray(Image.fromarray(maximum_filter(np.asarray(hq),size=13)).resize((80,14),Image.Resampling.LANCZOS),dtype=float)/255
  gray=p[bg[18:32],0].astype(float)
  gray=gray*(1-outer*.75);gray=gray*(1-alpha)+255*alpha
  out=bg.copy();ix=used[np.abs(gray[:,:,None]-p[used,0][None,None,:]).argmin(axis=2)]
  out[18:32]=np.where((outer>0)|(alpha>0),ix,bg[18:32])
  assert np.array_equal(out[:18],a[:18]) and np.array_equal(out[32:],a[32:])
  enc=encode(b,out);assert np.array_equal(plane(enc)[0],out);assert np.array_equal(unpack(enc)[1],p)
  newparts[nm]=enc;assets.append({'name':nm,'size_before':len(b),'size_after':len(enc),'number_preserved':True})
  if nm in ('THUM_NP01.IMY','THUM_NP02.IMY','THUM_NP72.IMY'):
   hq.save(B/'hq'/f'{nm}_HQ.png');Image.fromarray(p[out]).save(B/'preview'/f'{nm}_ES.png')
 hdr=(16+48*len(parts)+511)//512*512;arc=bytearray(old[:hdr])
 for i,(nm,v) in enumerate(newparts.items()):
  struct.pack_into('<II',arc,16+i*48+40,len(v),len(arc));arc.extend(v);arc.extend(bytes((-len(arc))%512))
 print('new container',len(arc));assert len(arc)<=z and dsarc(arc)==newparts
 assert len(assets)==72
 changes=[(off+o,bytes(arc).ljust(z,b'\0'))]
 # Verify CGMODE.DAT is absent from DATA2.DAT installed cache using prior full audit.
 assert 'CGMODE.DAT' not in (W/'v9/DATA2_INDEX_A06.tsv').read_text()
del data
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
report={'version':'A09','base':'A08','locked_gallery_thumbnails':assets,'source_sha256':digest(jp),'target_sha256':digest(target),'patch_sha256':digest(delta),'patch_bytes':delta.stat().st_size,'full_delta_verified':True}
(B/'QA_PATCH_A09.json').write_text(json.dumps(report,indent=2));print('PASS',report['patch_bytes'])
