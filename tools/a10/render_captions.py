from pathlib import Path
import sys, json,struct,collections
import numpy as np
from PIL import Image
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'v10'))
import caption_render as cr
from typography import family_textmask
cr.textmask=family_textmask
from caption_render import plane,render,iso_files,pspfs
def datafile(p):
 with p.open('rb') as f:
  _,off,z=next(t for t in iso_files(f) if t[0].endswith('/DATA.DAT'));f.seek(off);return f.read(z)
src=datafile(W/'v9/Phantom_Kingdom_A06_JP_ES_Experimental.iso');srcmap=pspfs(src)
target=datafile(W/'v10/Phantom_Kingdom_A09_JP_ES_Experimental.iso');targetmap=pspfs(target)
old=json.loads((W/'v10/CAPTION_MASTER_A07.json').read_text());txt=json.loads((B/'caption_text_es.json').read_text())
by=collections.defaultdict(list)
for r in old:by[r['asset']].append(r)
only=set(sys.argv[1:])
master=[r for r in json.loads((B/'CAPTION_MASTER_A10.json').read_text()) if r['asset'] not in only] if only else []
done=set();fail=[r for r in json.loads((B/'CAPTION_FAILURES_A10.json').read_text()) if r[0] not in only] if only else []
for nm,rows in by.items():
 if only and nm not in only:continue
 so,sz=srcmap[nm];to,tz=targetmap[nm];original=src[so:so+sz];out=bytearray(target[to:to+tz]);assert len(original)==len(out)
 for r in rows:
  gi=r['id'];p=int(r['offset'],16);cap=r['capacity'];tmp=bytearray(original)
  try:
   enc,hq,indices,_,mi,changes,clut=render(tmp,p,gi,txt[str(gi)],1)
   assert len(enc)<=cap,('capacity',len(enc),cap)
   assert np.array_equal(plane(enc)[0],indices)
   out[p:p+cap]=enc.ljust(cap,b'\0')
   for oo in {int(x[0],16) for x in r['metadata_changes']+changes}:out[oo:oo+2]=tmp[oo:oo+2]
   if gi not in done:
    hq.save(B/'hq'/f'caption_{gi:02}.png');Image.fromarray(clut[indices],'RGBA').save(B/'preview'/f'caption_{gi:02}.png');done.add(gi)
   master.append({**r,'encoded_bytes':len(enc),'metadata_changes':changes,'text':txt[str(gi)],'native_scale':1})
   print('OK',nm,gi,len(enc),cap,flush=True)
  except Exception as e:
   fail.append((nm,gi,str(e)));print('FAIL',nm,gi,e,flush=True)
 (B/'native'/nm).write_bytes(out)
(B/'CAPTION_MASTER_A10.json').write_text(json.dumps(master,ensure_ascii=False,indent=2))
(B/'CAPTION_FAILURES_A10.json').write_text(json.dumps(fail,ensure_ascii=False,indent=2))
print('complete',len(master),'errors',len(fail))
