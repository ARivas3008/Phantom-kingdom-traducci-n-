import pathlib,csv,re,collections,json,os
BASE=pathlib.Path(__file__).parent
SRC=pathlib.Path(os.environ.get('PK_SOURCE_MASTER',(BASE/'fuente_v2/GAME_SCRIPT_MASTER.tsv' if (BASE/'fuente_v2/GAME_SCRIPT_MASTER.tsv').is_file() else BASE.parent/'game_script_v2/GAME_SCRIPT_MASTER.tsv')))
def read(p):
 with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def write(p,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
profile={r['voice_id']:r for r in read(BASE/'SPEAKER_VOICES.tsv')}
portrait={'560':'zetta','410':'pram','420':'alex','470':'salome','9870':'salome','580':'petta','450':'kingdark','460':'seedle','9830':'mickey','9831':'orferia','9832':'dryzen','440':'valvoga','9850':'babylon','430':'babylon','9851':'babylon_young','9880':'trenia','9881':'trenia','9892':'marona','400':'castille','510':'laharl','530':'etna','540':'flonne','500':'asagi','260':'raiden','620':'corn','9890':'mediator','520':'prinny','630':'deathsaber'}
exact_special={
'TALK-1038-003':('alex','respuesta inmediata de Zetta'),
'TALK-1041-012':('seedle','entrada y reconocimiento de Zetta'),
'TALK-1041-013':('seedle','misma intervención anterior'),
'TALK-1048-001':('salome','respuesta nominal de Zetta'),
'TALK-1052-028':('pram','pensamiento y respuesta inmediatamente posterior'),
'TALK-1056-048':('alex','reconocimiento inmediato'),
'TALK-1071-029':('alex','reconocimiento inmediato'),
'TALK-1102-006':('baal','Trenia identifica al antagonista y su posesión del cuerpo de Zetta en TALK-1103'),
'TALK-1102-009':('baal','Trenia identifica al antagonista y su posesión del cuerpo de Zetta en TALK-1103'),
'TALK-1105-006':('baal','Laharl lo nombra al final del intercambio'),
'TALK-1105-009':('baal','mismo intercambio'),
'TALK-1065-032':('system','grito simultáneo Zetta/Alex; no se distingue un emisor'),
'TALK-1065-033':('system','grito simultáneo Zetta/Alex; no se distingue un emisor'),
'TALK-1082-001':('system','grito de llegada Marona/Castille; no se distingue emisor'),
'TALK-1082-002':('system','efecto de caída'),
'TALK-1090-008':('system','Etna y Flonne contestan juntas, Laharl usa plural'),
}
town_roles={1:'zetta',2:'zetta',3:'zetta',4:'merchant',5:'mechanic',6:'scientist',7:'healer',8:'skill',9:'painter',14:'machine',15:'machine',16:'machine',17:'machine',18:'machine',20:'machine',30:'system',40:'system',100:'zetta'}
guest_mapping={int(x['source_id']):x for x in read(BASE/'NPC_GUEST_MAPPING.tsv')}
assert set(guest_mapping)==set(range(1000,1016))
choice_town_records={0,1,2,3,4,5,6,7,8,11,16,21,26,54,56}
rows=read(SRC);ids=set();counts=collections.Counter()
# V2 pair scanner combined two single-byte ASCII-space commands into one false string.
# Verify raw bytes before normalizing while preserving the old ID for the first command.
fix=next(r for r in rows if r['id']=='TALK-1052-NEW-0678')
assert fix['jp']==' \x00\x01 ' and fix['byte_length']=='4'
raw=BASE.parent/'TALK.DAT'
if raw.exists():
 p=int(fix['offset']);assert raw.read_bytes()[p-1:p+5]==bytes.fromhex('012000012000')
fix.update(jp=' ',byte_length='1',status='layout',notes='V3: espacio ASCII; separador original 01 20 00')
second=dict(fix,id='TALK-1052-NEW-067b',offset=str(int(fix['offset'])+3),record_offset=str(int(fix['record_offset'])+3),line=str(int(fix['line'])+1))
rows.insert(rows.index(fix)+1,second)
# SCRIPT 2342/2344 contain explicit embedded name labels.
script_speaker={}
for x in rows:
 if x['source']=='SCRIPT.DAT' and x['record_index'] in ('2342','2344'):
  if x['jp'].strip().startswith('【'):
   script_speaker[x['record_index']]='etna' if 'エトナ' in x['jp'] else 'zetta'
  x['_script_voice']=script_speaker[x['record_index']]

for r in rows:
 id=r['id'];nm=r['source'];s=int(r['source_id']);sp=r['speaker_portrait'];i=int(r['record_index']);t=r['jp'];v='system';status='rol_sistema';evidence=''
 if nm=='TALK.DAT':
  if r['kind']=='choice':v='choice';status='opcion_del_jugador';evidence='opcode 14'
  elif id in ('TALK-1108-007','TALK-1108-012'):
   v='prinny_baal';status='atribucion_contextual';evidence='Zetta identifica explícitamente a Baal con nueva forma; derrota menciona pingüino en 1110'
  elif i in (1096,1097) and sp=='430':
   v='babylon_young';status='atribucion_contextual';evidence='el viaje al pasado de 1096 continúa sin cambio de escena temporal'
  elif sp in portrait:
   v=portrait[sp];status='identificado_por_retrato' if sp not in ('260','520','9890') else {'260':'identificado_por_autopresentacion','520':'retrato_compartido_confirmar_variante','9890':'rol_narrativo'}[sp]
   evidence='opcode 05 + CHAR/retrato y diálogo directo'
  elif id in exact_special:
   v,evidence=exact_special[id];status='atribucion_contextual' if v!='system' else 'rol_o_voz_multiple'
  elif sp in ('65534','65535'):
   if i in (1031,1043,1044,1120) and ('アホ魔王' in t or 'しぶと' in t or 'バカさ' in t):
    v='book';status='texto_escrito';evidence='profecía leída'
   elif i in (1032,1033,1034,1076) and (t.strip().startswith(('予言者','邪神','魔王城','新たなる','追伸','あなたにスリル','背徳者サロメを'))):
    v='book';status='inscripcion';evidence='deseo escrito; autor indicado en frase'
   elif i==1052 and '願い' in t:
    v='book';status='notificacion_del_libro';evidence='mensaje de rechazo'
   else:v='system';status='sistema_narracion_o_efecto';evidence='código especial; texto de ayuda/resultado/acción'
  else:v='zetta' if i in (939,940,942) else 'system';status='narrador_tutorial_probable' if v=='zetta' else 'sistema_sin_retrato';evidence='registro tutorial concordante con Zetta; sin retrato'
 elif nm=='TOWNTALK.DAT':
  if i in choice_town_records and int(r['line'])>1:
   v='choice';status='opcion_del_jugador';evidence='menú dinámico; líneas tras pregunta'
  else:v=town_roles.get(s,'system');status='rol_ciudad';evidence=f'ID ciudad {s}; función explícita'
 elif nm=='PEOPLETALK.DAT':
  if s in guest_mapping:
   g=guest_mapping[s];v=g['voice_id'];status='identificado_por_clase_y_ejecutable';evidence=f"CHAR.DAT clase {g['class_id']}, EBOOT {g['branch']} -> {g['store']}, talk ID {s}; lectura 088cda70–088cda80"
  elif s==9999:v='system';status='dummy';evidence='registro de prueba'
  else:v='npc';status='NPC_dinamico';evidence='EBOOT 088cda0c–088cdb70: grupo de progreso y contador de diálogo; asignado a actor dinámico (0xCBA)'
 else:
  if '_script_voice' in r:
   v=r.pop('_script_voice');status='identificado_por_etiqueta_script';evidence='comando 0x32: encabezado explícito de personaje'
  elif i==2620:v='crowd';status='voz_colectiva';evidence='gritos del evento, sin actor individual'
  else:v='system';status='texto_motor';evidence='comando 0x32 sin metadato de hablante'
 if r['status']=='layout':status='maquetacion'
 name=profile[v]['nombre_es']
 if id in ('TALK-1065-032','TALK-1065-033'):name='Zetta y/o Alex'
 if id=='TALK-1082-001':name='Marona y/o Castille'
 if id=='TALK-1090-008':name='Etna y Flonne'
 if id in ('TALK-1102-006','TALK-1102-009','TALK-1105-006','TALK-1105-009'):name='Baal (en el cuerpo de Zetta)'
 if v=='npc':name=f'NPC dinámico {s} (var. {r["variant"] or 0})'
 if v=='guest_unknown':name=f'Invitado reclutable {s} (identidad pendiente)'
 if nm=='PEOPLETALK.DAT' and s==1009:name='Zetta (unidad reclutable)'
 r.update(voice_id=v,speaker_es=name,attribution_status=status,attribution_evidence=evidence,translation_status='pendiente',context_flags='',context_notes='')
 ids.add(id);counts[status]+=1
 if r['status']=='layout':r['es']=r['jp'];r['translation_status']='layout_preservado'
# Plain text blocks repeat exact original order within record. Validate row count against record.
by=collections.defaultdict(list)
for r in rows:by[r['scene']].append(r)
for file in sorted((BASE/'bloques').glob('*.txt')):
 lines=file.read_text(encoding='utf-8').splitlines(); active=None; vals=[]
 def apply():
  if active is None:return
  target=by[active]
  assert len(vals)==len(target),(file.name,active,len(vals),len(target))
  for r,es in zip(target,vals):
   assert r['translation_status'] in ('pendiente','layout_preservado'),(file.name,r['id'],'duplicate')
   if r['status']=='layout':assert es=='~',(r['id'],es);continue
   assert es.strip() and es!='~',(file.name,r['id'])
   r['es']=es;r['translation_status']='traducido_borrador_contextual'
 for line in lines:
  if line.startswith('### '):apply();active=line[4:].strip();assert active in by;vals=[]
  else:
   assert active is not None and line.strip(),(file.name,line)
   vals.append(line)
 apply()
ctx=BASE/'CONTEXT_NOTES.tsv'
if ctx.exists():
 index={r['id']:r for r in rows}
 for item in read(ctx):
  r=index[item['id']]
  r['context_flags']='; '.join(filter(None,(r['context_flags'],item['tipo'])))
  r['context_notes']=' | '.join(filter(None,(r['context_notes'],item['nota'])))
candidate_file=BASE/'CONTEXT_CANDIDATES.tsv'
cand=collections.defaultdict(list)
if candidate_file.exists():
 for x in read(candidate_file):cand[x['id']].append(x['tipo'])
npc_file=BASE/'NPC_VOICE_PROFILES.tsv'
npc_turn={x['scene']:x for x in read(npc_file)} if npc_file.exists() else {}
for r in rows:
 r['context_review_status']='maquetacion' if r['status']=='layout' else 'nota_contextual_especifica' if r['context_notes'] else 'candidato_lexico_revision' if cand[r['id']] else 'traducido_en_contexto_sin_nota_especifica'
 r['lexical_flags']='; '.join(cand[r['id']])
 r['turn_voice_register']=npc_turn[r['scene']]['registro'] if r['scene'] in npc_turn else profile[r['voice_id']]['registro']
write(BASE/'GAME_SCRIPT_MASTER_ES.tsv',rows)
write(BASE/'SPEAKER_ATTRIBUTION.tsv',[{k:r[k] for k in ('id','source','scene','source_id','speaker_portrait','voice_id','speaker_es','attribution_status','attribution_evidence')} for r in rows])
d={'rows':len(rows),'unique_ids':len(ids),'attributions':dict(counts),'translation_status':dict(collections.Counter(r['translation_status'] for r in rows)),'group_status':{g:dict(collections.Counter(r['translation_status'] for r in rows if r['group']==g)) for g in sorted({r['group'] for r in rows})}}
(BASE/'AUDIT_V3.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(d,ensure_ascii=False,indent=2))
