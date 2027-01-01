"""Validate A03 against original glyphs and A02; no game bytes exported."""
import json,struct,hashlib
from pathlib import Path
from PIL import Image,ImageChops
from imy import *
from collections import Counter
B=Path(__file__).parent
def arc(p):
 b=p.read_bytes(); d={}
 for i in range(6):
  s=28+48*i;n=b[s:s+40].split(b'\0')[0].decode();size,off=struct.unpack_from('<II',b,s+40);d[n]=b[off:off+size]
 return d
def gettable(b):
 n=struct.unpack_from('<I',b)[0];return {code:(i,l,w) for i,(code,l,w) in enumerate(struct.iter_unpack('<HBB',b[4:4+n*4]))}
def atlas(d):
 return [pix(unswizzle(decode(d[f'FONT_{i:02}.IMY']))) for i in range(5)]
orig=arc(B/'FONT.ARC');new=arc(B/'FONT_ES.ARC');a=atlas(orig);b=atlas(new);ot=gettable(orig['FONT.BIN']);nt=gettable(new['FONT.BIN'])
m=json.loads((B/'FONT_MAP.json').read_text())
def g(at,i):
 p,x,y=i//576,(i%576%36)*14,(i%576//36)*16
 return at[p].crop((x,y,x+14,y+16))
changed=[hex(k) for k in ot if ImageChops.difference(g(a,ot[k][0]),g(b,nt[k][0])).getbbox()]
assert not changed
checks={}
for c in 'ÁÉÍÓÚÑÜ':
 q=m['metrics'][c];body=g(a,ot[ord(q['base'])][0]);cur=g(b,q['glyph_index'])
 assert q['y_offset_native_px']==-2
 assert not ImageChops.difference(body.crop((0,0,14,14)),cur.crop((0,2,14,16))).getbbox()
 assert cur.crop((0,0,14,2)).getbbox() and not cur.crop((0,2,14,3)).getbbox()
 checks[c]={'body_preserved':True,'separate_accent':True,'draw_offset_native_px':-2,'code':q['code']}
for c in '¡¿':
 q=m['metrics'][c];s=g(a,ot[ord(q['base'])][0]);box=s.getbbox();cur=g(b,q['glyph_index'])
 assert not ImageChops.difference(s.crop(box).transpose(Image.Transpose.ROTATE_180),cur.crop(box)).getbbox()
 checks[c]={'rotation_degrees':180,'code':q['code']}
elf=(B/'EBOOT_ES.elf').read_bytes();origelf=(B.parent/'EBOOT.decrypted.elf').read_bytes();addrs=[0x08985df0,0x08985df8,0x0881c034,0x0881c03c]
fps={}
for va in addrs:
 p=va-0x08804000+0xc0
 assert elf[p:p+4]==origelf[p:p+4]
 fps[hex(va)]=elf[p:p+4].hex()
report=json.loads((B/'QA_PATCH_A03.json').read_text());report.update({'font_runtime':'Native 4bpp atlas; A09AZ optical pairs adapted to native pixel extents; space 3px, uppercase accent offset in 3 renderers; code aliases unchanged; byte writer preserved.','glyph_verification':{'original_glyph_bitmap_count':len(ot),'original_glyph_bitmaps_changed':changed,'corrected_aliases':checks,'runtime_diagnostic':{'version':'PPSSPP 2.0.2 Headless','same_text_both_versions':True,'test_only_first_dialogue':True,'captures':'diag_A02/62.png and diag_A03/62.png','visual_result':'Opening question point orientation and acute accents clearly visible; capital letter bodies retain native baseline.'}},'fps':{'shipped':'Original native limiter (30 FPS gameplay), normal speed. A02 60fps removed.','unchanged_original_words':fps,'experimental_scheduler_gate':'Rejected: alternate scheduler gate interferes with title input; consecutive samples change only clock/copyright region, not evidence of 60 unique gameplay frames. No experimental 60fps delta distributed.','next_step':'Separate update timing from rendering, verify input edges and per-animation timing before claiming 60fps.'},'menus':{'executable':dict(Counter(x['status'] for x in json.loads((B/'MENUS_A03.json').read_text()))),'structured':dict(Counter(x['status'] for x in json.loads((B/'AUX_MENU_A03.json').read_text())))},'untranslated_scope':'Unintegrated auxiliary resources and graphical text, and some embedded strings not in the menu audit; full UI coverage is not certified.'})
(B/'QA_PATCH_A03.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({'checks':checks,'original_glyphs':len(ot),'fps':fps,'menus':report['menus']},ensure_ascii=False,indent=2))
