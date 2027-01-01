from repack import *
from audit_game_script import dispatch,script_commands
from collections import defaultdict,Counter
import re,math
R=list(csv.DictReader((B/'master/GAME_SCRIPT_MASTER_ES_V4.tsv').open(),delimiter='\t'))
M=json.loads((B/'FONT_MAP.json').read_text())['custom']
P=json.loads((B/'PAIR_METRICS.json').read_text());matrix=(B/'PAIR_MATRIX.bin').read_bytes()
font_data=(B/'FONT_ES.BIN').read_bytes();native={c:(l,w) for c,l,w in struct.iter_unpack('<HBB',font_data[4:])}
MAX_BYTES=54;MAX_PX=326
def enc(t,pad=True):
 b=b''.join(bytes.fromhex(M[c]) if c in M else c.encode('cp932') for c in t)
 assert b'\0' not in b and b'A' not in b[::2],(t,b.hex()) if False else ''
 # Non-ASCII code's trail may be A; it can align to the first byte of pair because preceding ASCII can shift.
 # In that case native TALK's special 0x41 substitution would be triggered. Encode problematic pair by shifting
 # alignment with a non-rendering? Instead pad before the lead with a regular space only when the trail is A.
 # See safe_encode below.
 if pad and len(b)%2:b+=b' '
 return b
def safe_encode(t,pad=True):
 # 0x41 as first byte of a pair invokes the game's replacement variable. For a two-byte glyph whose
 # trailing byte is 0x41 (é etc.), ensure lead is at even offset. A spacer would distort words: map aliases
 # away from trail 0x41, and reject any other collision (other source symbols may use CP932 trail 0x41).
 b=b''.join(bytes.fromhex(M[c]) if c in M else c.encode('cp932') for c in t)
 if pad and len(b)%2:b+=b' '
 assert all(b[k]!=0x41 for k in range(0,len(b),2)),(t,b.hex())
 assert 0 not in b
 return b
def width(t):
 w=0;prev=None
 for c in t:
  if c==' ':a=3
  elif c in P['widths']:a=P['widths'][c]
  else:a=14
  if prev is not None and prev in P['index'] and c in P['index']:
   x=P['index'][prev];y=P['index'][c];a-=(matrix[x*40+y//4]>>(2*(y%4)))&3
  w+=a;prev=c
 return w
def fits(t):return len(safe_encode(t))<=MAX_BYTES and width(t)+(3 if len(safe_encode(t,False))%2 else 0)<=MAX_PX
def wrap(t):
 # Dynamic programming: fewest lines, then balance line lengths to avoid a stranded last word.
 words=t.split()
 if not words:return ['']
 expanded=[]
 for word in words:
  while not fits(word):
   n=1
   while n<len(word) and fits(word[:n+1]):n+=1
   expanded.append(word[:n]);word=word[n:]
  if word:expanded.append(word)
 words=expanded;n=len(words);dp=[None]*(n+1);dp[n]=(0,0,[])
 for a in range(n-1,-1,-1):
  for z in range(a+1,n+1):
   line=' '.join(words[a:z])
   if not fits(line):break
   k,c,rest=dp[z];v=(k+1,c+((MAX_PX-width(line))**2 if rest else (max(0,55-width(line))**2 if a else 0)),[line]+rest)
   if dp[a] is None or v[:2]<dp[a][:2]:dp[a]=v
 return dp[0][2]
# Rows per record, validated against the original byte ranges.
G=defaultdict(list)
for a in R:G[a['source'],int(a['record_index'])].append(a)
for g in G.values():g.sort(key=lambda a:int(a['record_offset']))
def rawend(a):return int(a['record_offset'])+int(a['byte_length'])
def rows_text(g):return ' '.join(a['es'].strip() for a in g if a['es'].strip())
def node(lines,split_pages=False):
 chunks=[];breaks=set()
 if split_pages:
  breaks=set(range(3,len(lines),3))
 for k,t in enumerate(lines):
  if k in breaks:chunks.append(b'\x02')
  b=safe_encode(t);assert len(b)<=MAX_BYTES and width(t)<=MAX_PX
  chunks.append(b'\x01'+b+b'\0')
 return b''.join(chunks)
issues=[];audit=[];extra=Counter();stats=Counter();sources=Counter();maxima={}
def track(nm,lines):
 for t in lines:
  b=safe_encode(t);stats[nm]+=1
  maxima[nm]=[max(maxima.get(nm,[0,0])[0],len(b)),max(maxima.get(nm,[0,0])[1],width(t))]
def replace_run(nm,i,x,g,is_menu=False):
 t=rows_text(g)
 if not t:return x[int(g[0]['record_offset'])-1:rawend(g[-1])+1]
 # preserve each blank as original blank marker; group split at blank before this function.
 lines=wrap(t)
 if is_menu or g[0]['kind']=='choice':
  if len(lines)>1:
   issues.append((nm,i,g[0]['id'],'CHOICE',t,len(lines)))
   return x[int(g[0]['record_offset'])-1:rawend(g[-1])+1]
 elif nm=='PEOPLETALK.DAT' and len(lines)>3:
  issues.append((nm,i,g[0]['id'],'NPC',t,len(lines)))
  return x[int(g[0]['record_offset'])-1:rawend(g[-1])+1]
 elif nm=='TOWNTALK.DAT' and len(lines)>3:
  issues.append((nm,i,g[0]['id'],'TOWN',t,len(lines)))
  return x[int(g[0]['record_offset'])-1:rawend(g[-1])+1]
 if nm=='TALK.DAT':extra[nm]+=max(0,(len(lines)-1)//3)
 if nm=='PEOPLETALK.DAT' and len(lines)<len(g):
  lines+=['']*(len(g)-len(lines))
 track(nm,lines);sources[nm]+=len(g)
 audit.append({'source':nm,'record':i,'ids':','.join(a['id'] for a in g),'output_lines':len(lines),'max_bytes':max(map(lambda t:len(safe_encode(t)),lines)),'max_px':max(map(width,lines)),'added_pages':(len(lines)-1)//3 if nm=='TALK.DAT' else 0})
 return node(lines,nm=='TALK.DAT')
def make_talk(nm):
 updates={}
 for i,s,h,o,x in records(nm,base_files[nm]):
  g=G[nm,i]
  if not g:continue
  for a in g:
   p=int(a['record_offset']);z=rawend(a);assert x[p:z].decode('cp932')==a['jp'] and x[p-1]==1 and x[z]==0
  if nm=='PEOPLETALK.DAT':
   # Include trailing blank text commands in the original three slots.
   # Rebuild exactly the original number (3); all original non-text bytes remain unchanged.
   start=int(g[0]['record_offset'])-1;end=rawend(g[-1])+1
   while x[end:end+2]==b'\x01\0':end+=2
   t=rows_text(g);lines=wrap(t)
   if len(lines)>3:issues.append((nm,i,g[0]['id'],'NPC',t,len(lines)));continue
   lines+=['']*(3-len(lines));track(nm,lines);sources[nm]+=len(g)
   updates[i]=x[:start]+node(lines)+x[end:]
   audit.append({'source':nm,'record':i,'ids':','.join(a['id'] for a in g),'output_lines':3,'max_bytes':max(map(lambda t:len(safe_encode(t)),lines)),'max_px':max(map(width,lines)),'added_pages':0})
   continue
  runs=[];cur=[]
  menu_at=x.find(b'\x14') if nm=='TOWNTALK.DAT' else -1
  def menu(a):return nm=='TOWNTALK.DAT' and menu_at>=0 and int(a['record_offset'])>menu_at
  for a in g:
   if cur and (rawend(cur[-1])+2!=int(a['record_offset']) or menu(a) or menu(cur[-1]) or a['kind']!='line' or cur[-1]['kind']!='line' or not a['es'].strip() or not cur[-1]['es'].strip()):runs.append(cur);cur=[]
   cur.append(a)
  if cur:runs.append(cur)
  buf=bytearray(x)
  for v in reversed(runs):
   p=int(v[0]['record_offset'])-1;z=rawend(v[-1])+1
   if not rows_text(v):sources[nm]+=len(v);continue
   buf[p:z]=replace_run(nm,i,x,v,menu(v[0]))
  updates[i]=bytes(buf)
 return rebuild_table(nm,updates)
def make_script():
 nm='SCRIPT.DAT';ops=dispatch(B.parent/'re-out/PK_PSP');updates={}
 for i,s,h,o,x in records(nm,base_files[nm]):
  if not G[nm,i]:continue
  mp={int(a['record_offset']):a for a in G[nm,i]};seen=set()
  def rec(d,base=0):
   p=0;out=bytearray()
   while p<len(d):
    op,n=d[p:p+2];head=2
    if op==7:n+=d[p+2]*256;head=3
    pl=d[p+head:p+head+n];assert len(pl)==n and op in ops
    if op==7:
     k=8*pl[0];pl=pl[:k]+rec(pl[k:],base+p+head+k);out+=bytes([7])+struct.pack('<H',len(pl))+pl
    elif op==0x32:
     a=mp[base+p+head];assert pl[-1]==0 and pl[:-1].decode('cp932')==a['jp'];seen.add(a['id'])
     lines=wrap(a['es']);track(nm,lines);sources[nm]+=1;extra[nm]+=len(lines)-1
     for t in lines:
      b=safe_encode(t)+b'\0';out+=bytes([op,len(b)])+b
     audit.append({'source':nm,'record':i,'ids':a['id'],'output_lines':len(lines),'max_bytes':max(map(lambda t:len(safe_encode(t)),lines)),'max_px':max(map(width,lines)),'added_pages':0})
    else:out+=d[p:p+head+n]
    p+=head+n
   assert p==len(d)
   return bytes(out)
  updates[i]=rec(x);assert len(seen)==len(mp)
  list(script_commands(updates[i],ops))
 return rebuild_table(nm,updates)
if __name__=='__main__':
 files=base_files.copy()
 for nm in ('TALK.DAT','PEOPLETALK.DAT','TOWNTALK.DAT'):files[nm]=make_talk(nm)
 files['SCRIPT.DAT']=make_script()
 from aux_menus import apply,SPECS
 apply(files)
 for nm in SPECS:(B/(nm+'.es')).write_bytes(files[nm])
 print('coverage',sources,'output lines',stats,'max',maxima,'extra',extra)
 print('issues',len(issues));(B/'ISSUES_A02.json').write_text(json.dumps(issues,ensure_ascii=False,indent=2))
 for v in issues:print(v)
 if issues:raise SystemExit('review issues before build')
 for nm in MODES:(B/(nm+'.es')).write_bytes(files[nm])
 report={'source_rows':dict(sources),'expected_rows':dict(Counter(a['source'] for a in R)),'output_lines':dict(stats),'max_bytes_pixels':maxima,'extra_pages_talk':extra['TALK.DAT'],'extra_instructions_script':extra['SCRIPT.DAT'],'line_limit_bytes':54,'buffer_bytes':56,'width_budget_px':MAX_PX,'padding':'even bytes; 0x41 substitution avoided','pair_table':P['pairs_nonzero'],'issues':issues}
 assert report['source_rows']==report['expected_rows']
 (B/'QA_PATCH_A02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 with (B/'REINSERTION_A02.tsv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(audit[0]),delimiter='\t');w.writeheader();w.writerows(audit)
 patch_iso('Phantom_Kingdom_A02_JP_ES_Experimental',files,(B/'FONT_ES.ARC').read_bytes(),elf=(B/'EBOOT_ES.elf').read_bytes())
