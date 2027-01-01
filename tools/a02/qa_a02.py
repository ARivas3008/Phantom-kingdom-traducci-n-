from repack import *
from audit_game_script import talk_commands,plain_commands
from collections import Counter
from PIL import Image
import hashlib,json
from menus import encode
from aux_menus import SPECS
report=json.loads((B/'QA_PATCH_A02.json').read_text())
def leads(c):return 0x81<=c<=0x9f or 0xe0<=c<=0xfc
def units(b):
 p=0
 while p<len(b):
  n=2 if leads(b[p]) else 1
  assert p+n<=len(b)
  assert n==1 or b[p+1] in range(0x40,0xfd) and b[p+1]!=0x7f
  yield b[p:p+n]
  p+=n
# Compare original pair-based writer with codepoint-prefix semantics of A02.
stats=Counter()
for _,_,_,_,rec in records('TALK.DAT',(B/'TALK.DAT.es').read_bytes()):
 for k in talk_commands(rec):
  if k[0]!='text':continue
  data=rec[k[2]:k[3]]
  if not data:continue
  stats['lines']+=1;off=0;old_bad=False
  for unit in units(data):
   if len(unit)==2 and off%2==1:
    old_bad=True;stats['A01_pair_boundary_splits']+=1
   off+=len(unit);assert off<=54;stats['complete_A02_prefixes']+=1
  assert off==len(data)
  stats['lines_with_A01_split_risk']+=old_bad
report['progressive_writer']=dict(stats)
report['progressive_writer']['scope']='Static codepoint-prefix audit of A02 bank; old fixed-pair writer exposes incomplete multibyte glyphs. Actual scene and tutorial exercised in PPSSPP.'
# Verify executable menu exact translated bytes and placeholder invariants.
b=(B/'EBOOT_ES.elf').read_bytes()
menu=json.loads((B/'MENUS_A02.json').read_text())
for a in menu:
 assert a['status']=='applied'
 p=a['offset'];data=encode(a['es']);assert b[p:p+len(data)+1]==data+b'\0'
aux=json.loads((B/'AUX_MENU_A02.json').read_text())
for a in aux:
 assert a['status']=='applied'
 n=a['source'];stride,fs=SPECS[n];x,z=fs[a['field']];p=8+a['record']*stride+x
 raw=(B/(n+'.es')).read_bytes()
 assert raw[p:p+len(encode(a['es']))+1]==encode(a['es'])+b'\0'
report['menu_integration']={'executable':len(menu),'structured':dict(Counter(a['source'] for a in aux)),'all_fixed_slots_verified':True,'untranslated_executable_candidates':791-len(menu),'remaining':'HUD/texture labels, item and technique catalogs, random names, stage names, events, movie subtitles; debug and candidate strings not yet integrated'}
report['font_runtime']='Generic render: optical native advances and 3px spaces. Proportional renderer 0882828c and measurement 08828d00 share Latin advance and pair table. Fullwidth Latin mapped in these 3 font paths. Fixed grid renderer/measurement kept native; no separate cursor port. Source 4bpp atlas retained.'
report['untranslated_scope']=report['menu_integration']['remaining']
for v in ['Phantom_Kingdom_A02_60FPS_JP_ES_Experimental.iso','Phantom_Kingdom_A02_60FPS_JP_ES_Experimental.xdelta']:
 report['sha256'][v]=hashlib.file_digest((B/v).open('rb'),'sha256').hexdigest()
def frame_info(paths):
 hs=[hashlib.sha256(Image.open(x).tobytes()).hexdigest() for x in paths]
 return {'sample_count':len(hs),'adjacent_image_changes':sum(a!=b for a,b in zip(hs,hs[1:])),'unique_images':len(set(hs))}
report['fps_experiment']={'patch_words':{'08985df0':[3,0],'08985df8':[1,0],'0881c034':['li a0,4','li a0,1'],'0881c03c':['li a0,2','li a0,1']},'window_seconds':'1s, 60 screenshot samples; adjacent changes are lower bound on rendered motion, not GPU telemetry','title':{},'combat':{},'warning':'Temporal speed of animations is different. 60fps experimental variant not certified at normal gameplay speed.'}
for fps in [30,60]:
 report['fps_experiment']['title'][fps]=frame_info(sorted((B/f'frames{fps}').glob('c*.png')))
 paths=sorted((B/f'combatframes{fps}').glob('*.png'))
 if len(paths)==60:report['fps_experiment']['combat'][fps]=frame_info(paths)
report['ppsspp']='2.0.2 Linux headless; clean profile, title, first Raiden encounter, tutorial menus and movement/attack option; 60 variant booted to Raiden and tutorial. No real PSP or Android test.'
(B/'QA_PATCH_A02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({k:report[k] for k in ('progressive_writer','menu_integration','fps_experiment')},ensure_ascii=False,indent=2))
