"""A14: audit the actual cumulative image; standardize shared terminology and titles."""
from pathlib import Path
import sys,json,csv,collections,struct,re
B=Path(__file__).resolve().parent;W=B.parent
sys.path[:0]=[str(W/'v6'),str(W/'v7'),str(W/'game_script_v2/tools')]
import build_a03 as a
from menus import encode
from extract_game_script import iso_files,pspfs,dsarc,ykcmp
base=W/'v13/Phantom_Kingdom_A13_JP_ES_Experimental.iso'
with base.open('rb') as f:
 files=list(iso_files(f));_,o,z=next(v for v in files if v[0].endswith('/DATA.DAT'));f.seek(o);data=f.read(z);ent=pspfs(data);p,n=ent['START.KS4'];parts=dsarc(ykcmp(data[p:p+n]));del data
 _,o,z=next(v for v in files if v[0].endswith('/EBOOT.BIN'));f.seek(o);elf=bytearray(f.read(z))
report=[];notes=[]
def edit(buf,p,cap,old,new,resource,identity,jp):
 raw=encode(new)+b'\0';prev=bytes(buf[p:p+cap]);expected=encode(old)
 assert prev.split(b'\0')[0]==expected,(resource,identity,old,prev.hex(),expected.hex())
 assert len(raw)<=cap,(resource,identity,new,len(raw),cap)
 assert not any(prev[len(expected)+1:]),(resource,identity,'nonzero padding')
 buf[p:p+cap]=raw.ljust(cap,b'\0')
 if old!=new:report.append(dict(resource=resource,identity=identity,source=jp,before=old,after=new,capacity=cap,bytes=len(raw)))
# Shared event titles. 30 use a single canonical display string; 1 has a narrow
# 8-byte hard limit and retains the full event title in the catalog.
titles={
0:'Sale un ladrón',2:'¡Tanque taladro!',3:'¿El edificio?',4:'¿Paso cerrado?',5:'¿Crear armas?',6:'Fiesta',
8:'¡Médico! ¡Médico!',9:'¡Gran comilona!',10:'¿Sombra al acecho?',11:'Dormido',12:'Poder mágico',
13:'Al paraíso',14:'Mala suerte...',15:'Llega una arquera',16:'¡Den cuerpos!',17:'Reforestar',
21:'¡Gran poder!',23:'Y no quedó ninguno...',25:'Muchos Prinnies',26:'Un descanso',28:'¡Suministros!',
29:'Así es la batalla',30:'Deseo final',31:'Reposo',32:'Creando héroes Prinny',34:'Sala del tesoro',
37:'¡Por la fuerza!',38:'¡Duelo de cocina!',41:'¡Ataque divino!',42:'Rey nocturno: vampiros',44:'Creando objetos...'}
# Short fields: retain all source-specific nuance in expanded title when abbreviation
# is inevitable; title must remain semantically identifiable and never misname a class.
short_only={6,9,13,16,41,42}
# 41 explicitly 魔神 rather than generic demon: preserve exact official glossary in long view.
titles[41]='¡Dioses demonio!' # may exceed budget; shorter label below
titles[41]='Dioses Demonio'
titles[10]='¿Sombra cerca?'
titles[0]='Sale un ladrón'
titles[3]='¿Al edificio?'
titles[16]='¡Donantes!'
titles[34]='Sala del tesoro'
cat=list(csv.DictReader((W/'v7/CATALOG_MASTER_A04.tsv').open(),delimiter='\t'))
ex=json.loads((W/'v7/MENUS_A03.json').read_text())+json.loads((W/'v7/EXE_A04.json').read_text())['applied']+json.loads((W/'v7/EXE_MIXED_A04.json').read_text())
event=bytearray(parts['EVENT.DAT']);count=0
for x in cat:
 if x['source']!='EVENT.DAT':continue
 ix=int(x['record'])
 if ix not in titles:continue
 y=next(y for y in ex if y['jp']==x['jp'])
 t=titles[ix];print(ix,t,len(encode(t))+1,y['capacity'])
 edit(elf,y['offset'],y['capacity'],y['es'],t,'EBOOT.BIN',hex(y['offset']),y['jp'])
 if ix not in short_only:
  edit(event,int(x['offset']),int(x['capacity']),x['es'],t,'EVENT.DAT',ix,x['jp'])
  x['es']=t;x['encoded']=str(len(encode(t))+1);x['pixels']=str(a.width(t));count+=1
 else:
  if ix==42:
   full='El rey de la noche: los vampiros'
   edit(event,int(x['offset']),int(x['capacity']),x['es'],full,'EVENT.DAT',ix,x['jp']);x['es']=full;x['encoded']=str(len(encode(full))+1);x['pixels']=str(a.width(full))
  notes.append({'event':ix,'full':x['es'],'compact':t,'reason':'fixed executable field limit / specific nuance'})
(B/'native/EVENT.DAT').write_bytes(event)
# Correct in-game results format; preserve format argument and alignment marker.
for y in ex:
 if y['offset'] in [0x1830fc,0x1830d8]:
  edit(elf,y['offset'],y['capacity'],y['es'],y['es'].replace('Bonus','Bono'),'EBOOT.BIN',hex(y['offset']),y['jp'])
# Fix inconsistencies in the dynamic attack/item table.
for src,idx,field,new in [('MAGIC.DAT',202,'nombre','Megabono'),('MITEM.DAT',208,'descripcion','Lanza: Lanza del Dios de la Destrucción de los mitos.')]:
 x=next(x for x in cat if x['source']==src and int(x['record'])==idx and x['field']==field)
 buf=bytearray(parts[src]);edit(buf,int(x['offset']),int(x['capacity']),x['es'],new,src,idx,x['jp']);(B/'native'/src).write_bytes(buf)
 x['es']=new;x['encoded']=str(len(encode(new))+1);x['pixels']=str(a.width(new))
# Native names indexed by pool pointer, not by the original absolute offset.
name=parts['NAME.DAT'];ns=struct.unpack_from('<5H',name);nt=sum(ns);start=10+2*nt
oldptr=struct.unpack_from(f'<{nt}H',name,10);newptr=[None]*nt;blob=bytearray()
for idx,p in sorted(enumerate(oldptr),key=lambda x:x[1]):
 raw=name[start+p:name.index(0,start+p)]
 if idx==663:
  x=next(x for x in cat if x['source']=='NAME.DAT' and int(x['record'])==idx)
  assert raw==encode(x['es'])
  new=encode('Charis');report.append(dict(resource='NAME.DAT',identity=idx,source=x['jp'],before=x['es'],after='Charis',bytes=len(new)+1,capacity=21));x['es']='Charis';x['encoded']=str(len(new)+1);x['pixels']=str(a.width('Charis'));raw=new
 newptr[idx]=len(blob);blob.extend(raw+b'\0')
name2=name[:10]+struct.pack(f'<{nt}H',*newptr)+blob
for idx,p in enumerate(newptr):
 s=name2[start+p:name2.index(0,start+p)]
 assert s==(encode('Charis') if idx==663 else name[start+oldptr[idx]:name.index(0,start+oldptr[idx])])
(B/'native/NAME.DAT').write_bytes(name2)
# Recover A13 master and check the full record universe, including other dialogue resources.
prior=list(csv.DictReader((W/'v13/GAME_SCRIPT_MASTER_ES_A13.tsv').open(),delimiter='\t'))
assert [x['id'] for x in prior]==[x['id'] for x in a.R]
for x,y in zip(a.R,prior):x['es']=y['es']
# Source-directed grammar and idiom audit. For NPC rows, every occurrence
# of the honorific is a third-person reference, not a vocative.
# Preserve titles and relationship/register; use article/contraction in Spanish.
first=set()
for x in a.R:
 k=(x['source'],x['record_index'],x['page'])
 old=x['es'];t=old
 if x['source']=='PEOPLETALK.DAT':
  # Possessive is already determinative, e.g. «nuestro señor».
  t=re.sub(r'(?i)\b(mi|tu|su|nuestro|nuestra|vuestro|vuestra) Señor(a)?\b',lambda m:m.group(1)+' señor'+(m.group(2) or ''),t)
  t=re.sub(r'\b(a|de) Señor\b',lambda m:('al' if m.group(1)=='a' else 'del')+' señor',t)
  t=re.sub(r'\b(a|de) Señora\b',lambda m:m.group(1)+' la señora',t)
  t=re.sub(r'\bSeñor(a)?\b',lambda m:('la señora' if m.group(1) else 'el señor'),t)
  if k not in first:t=re.sub(r'^([¿¡]?)(el|la)( señora?\b)',lambda m:m.group(1)+m.group(2).capitalize()+m.group(3),t)
 if x['id']=='TOWNTALK-0000-007':t='Preguntas a Zetta' # menu choice width; no redundant title.
 if x['id']=='PEOPLETALK-0001-002':t='podía dominar el universo con su magia...'
 if x['id']=='PEOPLETALK-0105-001':t='Está claro que la señora Salomé vive para el señor Zetta.'
 if x['id']=='PEOPLETALK-0205-001':t='Dicen que, tiempo después de dejar'
 if x['id']=='PEOPLETALK-0205-002':t='al señor Zetta, el poder mágico de la señora Salomé'
 if x['id']=='PEOPLETALK-0316-002':t='Ay... ¡Qué envidia me da el señor Zetta!'
 if x['id']=='TALK-1109-004':t=t.replace('sin lugar a duda,','sin lugar a dudas,')
 if t!=old:
  report.append(dict(resource=x['source'],identity=x['id'],before=old,after=t,source=x['jp']))
  x['es']=t
 first.add(k)
# Scan page-wise: name omission vs. direct-address equivalence, no false positives.
g=collections.defaultdict(list)
for x in a.R:g[x['source'],x['record_index'],x['page']].append(x)
proper=[('ゼタ','Zetta'),('プラム','Pram'),('サロメ','Salomé'),('アレク','Alex'),('バビロン','Babylon'),('シードル','Seedle'),('ペタ','Petta'),('トレニア','Trenia'),('ヴァルヴォガ','Valvoga')]
names=[];missing=[]
for k,v in g.items():
 jp=' '.join(x['jp'] for x in v);es=' '.join(x['es'] for x in v)
 for j,s in proper:
  if j in jp and not(j=='ペタ' and 'ペタン' in jp):
   names.append((v[0]['id'],s))
   if s.lower() not in es.lower():missing.append((v[0]['id'],s,es))
 # Strict paired punctuation, but intentional unknown placeholders remain literal.
 stack=[]
 for c in es.replace('???',''):
  if c in '¡¿':stack.append(c)
  elif c in '!?':
   assert stack and stack.pop()=={'!':'¡','?':'¿'}[c],(k,es)
 assert not stack,(k,es)
# Rebuild all tables, then compare only intended changed record IDs.
for src in ['TALK.DAT','PEOPLETALK.DAT','TOWNTALK.DAT','SCRIPT.DAT']:
 rebuilt=a.make_script() if src=='SCRIPT.DAT' else a.make_talk(src)
 assert not a.issues,a.issues
 before={i:v for i,_,_,_,v in a.records(src,parts[src])}
 after={i:v for i,_,_,_,v in a.records(src,rebuilt)}
 assert before.keys()==after.keys()
 change_ids={x['identity'] for x in report if x['resource']==src}
 expected={int(x['record_index']) for x in a.R if x['id'] in change_ids}
 changed={i for i in before if before[i]!=after[i]}
 assert changed==expected,(src,changed,expected)
 assert a.sources[src]==sum(x['source']==src for x in a.R)
 if changed:(B/'native'/src).write_bytes(rebuilt)
(B/'native/EBOOT_A14.elf').write_bytes(elf)
with (B/'CATALOG_MASTER_A14.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(cat[0]),delimiter='\t');w.writeheader();w.writerows(cat)
with (B/'GAME_SCRIPT_MASTER_ES_A14.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(a.R[0]),delimiter='\t');w.writeheader();w.writerows(a.R)
(B/'TERMINOLOGY_A14.json').write_text(json.dumps({'edits':report,'titles_common':count,'title_compact_variants':notes,'all_dialogue_records_reconstructed':True,'dialogue_rows':len(a.R),'pages':len(g),'name_mentions':len(names),'name_context_exceptions':missing,'line_maxima':a.maxima,'table_rows':len(cat),'placeholder':'???'},ensure_ascii=False,indent=2))
print('PASS',len(report),'changes',len(names),'page mentions',missing,a.maxima)
