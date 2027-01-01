"""A13: validate punctuation at the actual original dialogue page boundaries.
Rebuild only the modified dialogue table from the verified A03 master."""
import csv,json,re,sys,collections
from pathlib import Path
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'v6'))
import build_a03 as a
fix={
'TALK-1034-007':'¡C-Claro que sí! Y-Yo...',
'TALK-1040-004':'¡He de restaurar cuanto antes mi Inframundo por completo',
'TALK-1052-039':'¡Buaaaaa! ¡¡MAMÁÁÁ!!',
'TALK-1065-028':'¡Ahora mismo lo único que quiero, con toda mi alma,',
'TALK-1076-008':'(¡Aquel Rey Demonio Zetta que había doblegado por la fuerza',
'TALK-1076-029':'¡¿Si tú mismo podrías morir,',
'TALK-1076-030':'y estás pensando en Salomé...?!)',
'TALK-1076-063':'(¡Grr...! ¡¿Es que no tengo poder suficiente?!',
'TALK-1080-026':'¿Que nunca más recuperaré mi forma original...?',
'TALK-1120-022':'¡M-Maldición! ¡¡SE ME HA TRABADO LA LENGUA!!',
'TALK-1120-028':'¡¿S-Salomé?! ¿Por qué estás aquí...?',
'TALK-1124-034':'(El poder mágico de hace un momento...',
'TALK-1124-035':'¡¿No es muy fuerte, pero es el mismo que poseo yo...?! )'.replace('! )','!)'),
'TALK-1102-011':'Esta sensación... ¡¿No soy yo...?!',
'TALK-1076-043':'(¡Soy Pram! ¡Una Reina Demonio prodigiosa!',
'TALK-1076-065':'(¡Yo soy Pram! ¡Una Reina Demonio prodigiosa!',
}
# Prefer a natural syntactic scope: conditional statement followed by surprised question.
fix['TALK-1076-029']='¡¿Podrías morir tú mismo'
fix['TALK-1076-030']='y aun así estás pensando en Salomé...?!)'
fix['TALK-1124-035']='¡¿Es débil, pero es igual al mío...?! )'.replace('! )','!)')
# Preserve deliberate idiomatic ellipsis and stammering.
original={x['id']:x['es'] for x in a.R}
changes=[]
for x in a.R:
 if x['id'] in fix and x['es']!=fix[x['id']]:
  changes.append({'id':x['id'],'before':x['es'],'after':fix[x['id']]})
  x['es']=fix[x['id']]
g=collections.defaultdict(list)
for x in a.R:g[x['source'],x['record_index'],x['page']].append(x)
def check(t):
 t=t.replace('Escribir ???','Escribir [ID oculto]')
 # The order must be nested: ¡¿...?!, ¿¡...!?, paired emphatic repeats.
 stack=[];err=[]
 for c in t:
  if c in '¡¿':stack.append(c)
  elif c in '!?':
   wanted={'!':'¡','?':'¿'}[c]
   if not stack or stack[-1]!=wanted:err.append(('close',c))
   else:stack.pop()
 return err+ [('open',c) for c in stack]
bad=[]
for k,v in g.items():
 t=' '.join(x['es'] for x in v)
 e=check(t)
 if e:bad.append((k,v[0]['id'],t,e))
# report exact remaining unmatched combinations (do not add symbols to placeholders).
print('pages',len(g),'rows',len(a.R),'changes',len(changes),'unmatched',len(bad))
for v in bad:print(v)
(B/'TEXT_A13.json').write_text(json.dumps({'rows':len(a.R),'pages':len(g),'changes':changes,'remaining':bad,'placeholder':'Escribir ???'},ensure_ascii=False,indent=2))
with (B/'GAME_SCRIPT_MASTER_ES_A13.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(a.R[0]),delimiter='\t');w.writeheader();w.writerows(a.R)
if bad:sys.exit(1)
out=a.make_talk('TALK.DAT')
assert not a.issues,a.issues
assert a.sources['TALK.DAT']==sum(x['source']=='TALK.DAT' for x in a.R)
(B/'native/TALK.DAT').write_bytes(out)
old=(W/'v6/TALK.DAT.es').read_bytes()
before=dict((i,x) for i,_,_,_,x in a.records('TALK.DAT',old))
after=dict((i,x) for i,_,_,_,x in a.records('TALK.DAT',out))
modified=[i for i in before if before[i]!=after[i]]
expected=sorted(set(int(x['record_index']) for x in a.R if x['id'] in {c['id'] for c in changes}))
assert sorted(modified)==expected,(modified,expected)
print('talk verified',len(out),len(old),'records modified',modified,'limits',a.maxima)
