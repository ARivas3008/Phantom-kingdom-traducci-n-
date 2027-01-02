"""A15 lossless pagination: layout is separate from translation and storage."""
from pathlib import Path
import sys,csv,collections,json
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'v6'));import build_a03 as a
R=list(csv.DictReader((W/'v14/GAME_SCRIPT_MASTER_ES_A14.tsv').open(),delimiter='\t'))
# Private editorial recovery list; do not publish actual game dialogue.
fix=json.loads((B/'RESTORE_A15.json').read_text())
assert [x['id'] for x in R]==[x['id'] for x in a.R]
restored=[]
for x,y in zip(a.R,R):
 x['es']=fix.get(y['id'],y['es'])
 if x['es']!=y['es']:restored.append({'id':x['id'],'before':y['es'],'after':x['es']})
assert len(restored)==len(fix)
# Both limits include any encoding alignment pad; neither includes the NUL.
LIMITS={'TALK.DAT':54,'PEOPLETALK.DAT':62,'TOWNTALK.DAT':62,'SCRIPT.DAT':54,'choice':31,'story_choice':54}
PX=326
audit=[];page_repairs=[]
def normal(t):return ' '.join(t.split())
def cost(t,pad=True):
 b=a.safe_encode(t,pad);return len(b),a.width(t)+(3 if pad and len(a.safe_encode(t,False))%2 else 0)
def layout(t,limit,px=PX,pad=True):
 words=t.split()
 if not words:return ['']
 # DP guarantees minimum lines; penalize poor balance without altering words.
 n=len(words);dp=[None]*(n+1);dp[n]=(0,0,[])
 for i in range(n-1,-1,-1):
  for j in range(i+1,n+1):
   s=' '.join(words[i:j]);b,w=cost(s,pad)
   if b>limit or w>px:break
   if dp[j] is None:continue
   k,c,tail=dp[j]
   v=(k+1,c+((px-w)**2 if tail else max(0,65-w)**2),[s]+tail)
   if dp[i] is None or v[:2]<dp[i][:2]:dp[i]=v
 if dp[0] is None:raise ValueError(('unrepresentable word',limit,t))
 lines=dp[0][2]
 assert normal(' '.join(lines))==normal(t)
 return lines
def make_node(lines,paginate,pad=True):
 out=bytearray()
 for i,t in enumerate(lines):
  if paginate and i and i%3==0:out.append(2)
  out+=b'\x01'+a.safe_encode(t,pad)+b'\0'
 return bytes(out)
def register(src,i,g,lines,mode):
 lim=LIMITS[mode];pad=mode!='choice'
 assert all(cost(t,pad)[0]<=lim and cost(t,pad)[1]<=PX for t in lines)
 assert normal(' '.join(lines))==normal(a.rows_text(g)),(src,i,g[0]['id'])
 audit.append(dict(source=src,record=i,ids=[x['id'] for x in g],mode=mode,lines=len(lines),pages=(len(lines)+2)//3 if mode not in ('choice','story_choice') else 1,max_bytes=max(cost(t,pad)[0] for t in lines),max_pixels=max(cost(t,pad)[1] for t in lines),inserted_continuations=(len(lines)-1)//3 if mode not in ('choice','story_choice') else 0,lossless=True))
def story_capacity(x,i,repair=True):
 from audit_game_script import talk_commands
 slots=collections.defaultdict(list);edits=[]
 for t in talk_commands(x):
  if t[0]=='control':
   op=t[2];branch=t[-1]
   # 0x65 has a duration and a transition mode. Its native handler clears
   # the display at the end of the wait (mode 0 fades; mode !=0 resets).
   if op in (2,3,0x14) or (op==0x65 and t[3]&0xffff) or (0x15<=op<0x65 and t[3]):
    slots[branch]=[]
   continue
  if t[8]!='line':continue
  branch=t[9];lst=slots[branch];raw=x[t[2]:t[3]]
  blank=not raw.replace(b'\x81\x40',b'').strip(b' ')
  if len(lst)==3:
   if not repair:raise ValueError(('fourth physical line',i,t[1]))
   if blank:
    edits.append((t[1],t[3]+1,b''));page_repairs.append({'record':i,'offset':t[1],'action':'remove_excess_blank'});continue
   alternatives=[v for v in lst if v[2]]
   if alternatives:
    v=alternatives[-1];edits.append((v[0],v[1],b''));lst.remove(v);page_repairs.append({'record':i,'offset':v[0],'action':'remove_blank_to_preserve_text'})
   else:
    edits.append((t[1],t[1],b'\x02'));lst=[];slots[branch]=lst;page_repairs.append({'record':i,'offset':t[1],'action':'native_continuation'})
  lst.append((t[1],t[3]+1,blank))
 if not edits:return x
 b=bytearray(x)
 for p,z,v in sorted(edits,reverse=True):b[p:z]=v
 b=bytes(b);story_capacity(b,i,False)
 # No visible characters lost. Only padding rows and continuation controls.
 def content(v):return [v[t[2]:t[3]] for t in talk_commands(v) if t[0]=='text' and v[t[2]:t[3]].replace(b'\x81\x40',b'').strip(b' ')]
 assert content(x)==content(b),i
 return b
def make_table(src):
 updates={}
 for i,s,h,o,x in a.records(src,a.base_files[src]):
  g=a.G[src,i]
  if not g:continue
  for z in g:
   p=int(z['record_offset']);end=a.rawend(z)
   assert x[p:end].decode('cp932')==z['jp'] and x[p-1]==1 and x[end]==0
  if src=='PEOPLETALK.DAT':
   p=int(g[0]['record_offset'])-1;end=a.rawend(g[-1])+1
   while x[end:end+2]==b'\x01\0':end+=2
   # Native NPC records have exactly the three text slots and final FF.
   lines=layout(a.rows_text(g),LIMITS[src])
   if len(lines)<3:lines+=['']*(3-len(lines))
   register(src,i,g,lines,src)
   updates[i]=x[:p]+make_node(lines,True)+x[end:]
   continue
  runs=[];cur=[]
  menu_at=x.find(b'\x14') if src=='TOWNTALK.DAT' else -1
  def menu(z):return src=='TOWNTALK.DAT' and menu_at>=0 and int(z['record_offset'])>menu_at
  for z in g:
   if cur and (a.rawend(cur[-1])+2!=int(z['record_offset']) or menu(z) or menu(cur[-1]) or z['kind']!='line' or cur[-1]['kind']!='line' or not z['es'].strip() or not cur[-1]['es'].strip()):runs.append(cur);cur=[]
   cur.append(z)
  if cur:runs.append(cur)
  buf=bytearray(x)
  for v in reversed(runs):
   p=int(v[0]['record_offset'])-1;end=a.rawend(v[-1])+1
   mode='choice' if menu(v[0]) else ('story_choice' if v[0]['kind']=='choice' else src)
   t=a.rows_text(v)
   if not t:
    register(src,i,v,[''],mode);continue
   lines=layout(t,LIMITS[mode],pad=mode!='choice')
   if mode in ('choice','story_choice') and len(lines)>1:
    raise ValueError(('choice requires different native layout, not truncation',v[0]['id'],cost(t),t))
   register(src,i,v,lines,mode)
   buf[p:end]=make_node(lines,mode not in ('choice','story_choice'),pad=mode!='choice')
  updates[i]=story_capacity(bytes(buf),i) if src=='TALK.DAT' else bytes(buf)
 return a.rebuild_table(src,updates)
if __name__=='__main__':
 for src in ('TALK.DAT','PEOPLETALK.DAT','TOWNTALK.DAT'):
  (B/src).write_bytes(make_table(src))
 # Audit SCRIPT using the established A14 native command rewriter; it is not
 # the same text box renderer and is not converted to TALK page commands.
 a.make_script()
 for x in a.audit:
  if x['source']=='SCRIPT.DAT':
   audit.append(dict(source=x['source'],record=x['record'],ids=x['ids'].split(','),mode='SCRIPT.DAT',lines=x['output_lines'],pages=None,max_bytes=x['max_bytes'],max_pixels=x['max_px'],inserted_continuations=0,lossless=True))
 seen=collections.Counter(z for x in audit for z in x['ids'])
 assert seen==collections.Counter(x['id'] for x in R),(len(seen),len(R))
 with (B/'GAME_SCRIPT_MASTER_ES_A15.tsv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(a.R[0]),delimiter='\t');w.writeheader();w.writerows(a.R)
 stats={}
 for mode in LIMITS:
  v=[x for x in audit if x['mode']==mode];stats[mode]=dict(groups=len(v),rows=sum(len(x['ids']) for x in v),lines=sum(x['lines'] for x in v),max_bytes=max(x['max_bytes'] for x in v),max_pixels=max(x['max_pixels'] for x in v),continuations=sum(x['inserted_continuations'] for x in v),multi_page_groups=sum((x['pages'] or 0)>1 for x in v))
 for x in audit:
  if any(z in fix for z in x['ids']):print(x)
 report=dict(version='A15',rows=len(R),restored=restored,limits=LIMITS,width_budget_px=PX,stats=stats,all_row_ids_covered_once=True,unmapped_or_overflow=0,groups=audit,physical_page_repairs=page_repairs)
 (B/'DISTRIBUTION_A15.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 print(json.dumps(stats,indent=2))
