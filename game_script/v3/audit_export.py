"""Auditoría reproducible del máster traducido. No certifica reinserción ni ejecución."""
from pathlib import Path
import csv, json, collections, re, os, hashlib, unicodedata
B=Path(__file__).resolve().parent
def read(p):
 with open(p,encoding='utf8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def write(p,rows):
 with open(p,'w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
source=Path(os.environ.get('PK_SOURCE_MASTER',str(B/'fuente_v2/GAME_SCRIPT_MASTER.tsv' if (B/'fuente_v2/GAME_SCRIPT_MASTER.tsv').is_file() else B.parent/'game_script_v2/GAME_SCRIPT_MASTER.tsv')))
original=read(source); rows=read(B/'GAME_SCRIPT_MASTER_ES.tsv')
old={r['id']:r for r in original}; new={r['id']:r for r in rows}
assert len(old)==len(original)==5080 and len(new)==len(rows)==5081
assert not set(old)-set(new)
assert set(new)-set(old)=={'TALK-1052-NEW-067b'}
fixed='TALK-1052-NEW-0678'
for k,o in old.items():
 n=new[k]
 if k==fixed:
  assert o['jp']==' \x00\x01 ' and n['jp']==' ' and n['byte_length']=='1'
  assert int(new['TALK-1052-NEW-067b']['offset'])==int(n['offset'])+3
 for f in ('source','scene','record_index','source_id','page','line','offset','record_offset','required_flags','excluded_flags','speaker_portrait','voice_code','jp','byte_length'):
  if k==fixed and f in ('jp','byte_length'):continue
  assert o[f]==n[f],(k,f)
layout=[r for r in rows if r['translation_status']=='layout_preservado']
translated=[r for r in rows if r['translation_status']=='traducido_borrador_contextual']
assert len(layout)==90 and len(translated)==4991
assert all(r['es']==r['jp'] for r in layout)
assert all(r['es'].strip() and r['speaker_es'] and r['voice_id'] and r['attribution_evidence'] for r in translated)
assert len({r['scene'] for r in rows})==582
jp_re=re.compile('[\u3041-\u309f\u30a1-\u30fa\u30fc-\u30ff\u3400-\u9fff]')
residual=[r['id'] for r in translated if jp_re.search(r['es'])]
assert not residual,residual
glyphs='￥♪㎜㎝★㍉㌔㌢㍍㌘㌧㌃㌶㍑ⅣⅤⅥⅦⅧⅨ⑪⑫⑬⑭⑮⑯⑰○△□×'
g=collections.defaultdict(lambda:[collections.Counter(),collections.Counter()])
for r in rows:
 for j,t in enumerate((r['jp'],r['es'])):g[r['scene']][j].update(c for c in t if c in glyphs)
missing=[(k,dict(a-b)) for k,(a,b) in g.items() if a-b]
assert not missing,missing
# Risk only: original byte length is not a verified textbox limit.
risk=[]
for r in translated:
 try:n=len(r['es'].encode('cp932')); enc='cp932'
 except UnicodeEncodeError:n=len(r['es'].encode('utf8'));enc='utf8_no_cp932'
 orig=int(r['byte_length'])
 if n>orig or enc!='cp932':
  risk.append(dict(id=r['id'],scene=r['scene'],original_bytes=orig,estimated_es_bytes=n,encoding=enc,diagnostic='requires_font_encoding_and_page_validation'))
write(B/'QA_LENGTH_RISK.tsv',risk)
audit=json.loads((B/'AUDIT_V3.json').read_text())
notes=read(B/'CONTEXT_NOTES.tsv'); cases=read(B/'CONTEXT_RANGES.tsv'); candidates=read(B/'CONTEXT_CANDIDATES.tsv')
audit.update(source_rows=len(original),source_ids_retained=len(old),added_layout_id='TALK-1052-NEW-067b',scenes=582,translated_non_layout_percent=100.0,missing_source_ids=0,empty_translations=0,japanese_residual_ids=residual,missing_native_glyphs_per_scene=missing,used_voice_profiles=len({r['voice_id'] for r in rows}),context_cases=len(cases),context_note_ids=len({r['id'] for r in notes}),context_note_text_ids=len({r['id'] for r in notes if new[r['id']]['translation_status']!='layout_preservado'}),context_candidate_flags=len(candidates),lexical_candidate_ids=len({r['id'] for r in candidates}),context_review_status=dict(collections.Counter(r['context_review_status'] for r in rows)),dynamic_npc_scene_profiles=len(read(B/'NPC_VOICE_PROFILES.tsv')),guest_class_mappings=len(read(B/'NPC_GUEST_MAPPING.tsv')),encoding_or_length_diagnostics=len(risk),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),master_sha256=hashlib.sha256((B/'GAME_SCRIPT_MASTER_ES.tsv').read_bytes()).hexdigest(),runtime_playtest=False,scope='TALK.DAT, PEOPLETALK.DAT, TOWNTALK.DAT y texto inline identificado en SCRIPT.DAT; no incluye traducción de recursos auxiliares/gráficos')
(B/'AUDIT_V3.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(audit,ensure_ascii=False,indent=2))
# Readable Spanish script; do not reorder within a source record.
groups=collections.defaultdict(list)
for r in rows: groups[(r['group'],r['chapter_or_npc_group'])].append(r)
titles={'historia_principal':'Historia principal','historia_Petta':'Historia de Petta','finales_alternativos':'Finales alternativos','eventos_opcionales':'Eventos opcionales','NPC':'NPC','ciudad':'Ciudad','tutorial':'Tutorial','ayuda':'Ayuda','script_motor':'Diálogos del motor'}
D=B/'guion';D.mkdir(exist_ok=True)
index=['# Phantom Kingdom Portable — Game Script ES V3','','Borrador contextual bilingüe. El orden dentro de la escena es el del original; la cronología de rutas usa el índice estático y no un recorrido completo del juego. Las voces inciertas se conservan como tales.','','| Sección | Registros |','|---|---:|']
for (group,ch),rr in groups.items():
 name=group+('_'+ch.zfill(2) if ch else '')+'.md'
 title=titles[group]+(' — grupo '+ch if ch else '')
 index.append(f'| [{title}](guion/{name}) | {len(rr)} |')
 out=['# '+title,'','Versión española. IDs y páginas referenciados al máster bilingüe; consultar sus columnas de atribución y notas para evidencia.','']
 last=None; page=None
 for r in rr:
  if r['scene']!=last:
   last=r['scene'];page=None;out.extend(['',f'## {last} — ID {r["source_id"]}',f'Condiciones: requeridas {r["required_flags"] or "—"}; excluidas {r["excluded_flags"] or "—"}; variante {r["variant"] or "—"}.',''])
  if r['page']!=page:
   page=r['page'];out.extend(['',f'**Página {page}**',''])
  if r['translation_status']=='layout_preservado':out.append(f'- `{r["id"]}`: [maquetación conservada]')
  else:out.append(f'- `{r["id"]}` **{r["speaker_es"]}**: {r["es"]}')
 (D/name).write_text('\n'.join(out)+'\n')
(B/'GAME_SCRIPT_ES.md').write_text('\n'.join(index)+'\n')
