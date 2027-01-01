from repack import *
from audit_game_script import talk_commands,plain_commands,script_commands,dispatch
from collections import Counter
import json,hashlib,csv
report=json.loads((B/'QA_PATCH_A02.json').read_text())
checks={};ops=dispatch(B.parent/'re-out/PK_PSP')
for nm in MODES:
 old=base_files[nm];new=(B/(nm+'.es')).read_bytes();rc=Counter()
 for x0,x1 in zip(records(nm,old),records(nm,new),strict=True):
  i,s,h,o,x=x0;ii,ss,hh,oo,y=x1;assert (i,s)==(ii,ss);rc['records']+=1
  if nm=='SCRIPT.DAT':
   a=list(script_commands(x,ops));b=list(script_commands(y,ops))
   def controls(items):
    return [(op,p[:8*p[0]] if op==7 else p,depth) for off,op,n,head,p,depth in items if op!=0x32]
   assert controls(a)==controls(b),(nm,i)
   for off,op,n,head,p,depth in b:
    if op==0x32:assert n<=55 and p[-1]==0 and b'\0' not in p[:-1];rc['text_commands']+=1
  else:
   parse=talk_commands if nm=='TALK.DAT' else lambda z:plain_commands(nm,z)
   a=list(parse(x));b=list(parse(y))
   def ctr(items):
    return [(k[2],k[3]) for k in items if k[0]=='control' and not (nm=='TALK.DAT' and k[2]==2)]
   assert ctr(a)==ctr(b),(nm,i,ctr(a),ctr(b))
   for k in b:
    if k[0]=='text':assert k[3]-k[2]<=54,(nm,i,k);rc['text_commands']+=1
   if nm=='TALK.DAT':
    old2=sum(k[0]=='control' and k[2]==2 for k in a);new2=sum(k[0]=='control' and k[2]==2 for k in b);assert new2>=old2;rc['added_page_controls']+=new2-old2
   else:
    assert [k[0] for k in a].count('anomaly')==[k[0] for k in b].count('anomaly')
 checks[nm]=dict(rc)
report['control_integrity']=checks
for p in [orig_iso,B/'Phantom_Kingdom_A02_JP_ES_Experimental.iso',B/'Phantom_Kingdom_A02_JP_ES_Experimental.xdelta']:
 with p.open('rb') as f:report.setdefault('sha256',{})[p.name]=hashlib.file_digest(f,'sha256').hexdigest()
report['font_runtime']='MIPS hook 0890dfdc: native proportional metrics + A09AZ optical pairs with collision clamp; 0890d590: word space 3px. Original JP codepoints except ASCII unaffected by hook.'
report['untranslated_scope']='Non-TALK auxiliary structured menu/item/character/graphics resources, executable embedded text, and prerendered video subtitles not integrated.'
(B/'QA_PATCH_A02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
