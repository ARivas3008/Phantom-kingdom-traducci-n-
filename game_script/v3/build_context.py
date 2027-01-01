import csv,re,pathlib,collections
base=pathlib.Path(__file__).parent
def read(p):return list(csv.DictReader(open(p,encoding='utf8'),delimiter='\t'))
def write(p,rows):
 with p.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
rows=read(base/'GAME_SCRIPT_MASTER_ES.tsv');by={r['id']:r for r in rows}
notes=[]
for n in read(base/'CONTEXT_RANGES.tsv'):
 key=n['rango']
 if key[0].isdigit():key='TALK-'+key
 if ':' in key:
  start,end=key.split(':');stem,no=start.rsplit('-',1)
  keys=[f'{stem}-{i:03d}' for i in range(int(no),int(end)+1)]
 else:keys=[key]
 for k in keys:
  assert k in by,(key,k)
  notes.append(dict(id=k,tipo=n['tipo'],nota=n['nota'],estado='revisado_contextualmente'))
write(base/'CONTEXT_NOTES.tsv',notes)
manual={n['id'] for n in notes}
rules=[
 ('metanarrativa',r'ラスボス|主人公|新作|番組|スタッフロール|ゲーム界|ゲーム中|レベル９９９９|スタッフ|予約特典|マルチエンディング|メーカー|ＲＰＧ|リセット|プレイ|エピソード'),
 ('idioma_posible',r'片腹|血祭り|骨が折|宝の持ち腐れ|一肌脱|竹馬の友|百発百中|恋路|化けの皮|胸を締め|尻にしか|シリにしか|自業自得|天下一品|一触即発|頭のネジ|図に乗|愛想をつか|腕がな|死活問題|口をはさ|口を挟|気に入|気を取り直|顔を立|足を引|手を貸|気をつか|腹を立|手に汗|命知らず|身の振り|調子に乗|備えあれば|手も足も|目の前|思い知|負け惜しみ|悪あがき|お払い箱'),
 ('palabra_juego_posible',r'ぺたぺた|腐っても|辛口|過信|確信|肝っ玉|肝のサイズ|ナンマンダブ|デール|モグール|コンヒャイン|ママーン|ペタンコ|ダジャレ|洒落'),
 ('cultura_referencia_posible',r'悪代官|暑中見舞|先輩|春の訪れ|そして誰もいなくなった|竹馬|温泉|義理|人情|お父様|お母様|お兄ちゃん|神様|ナンマンダブ|バチが当た|正義の味方|へぇぇーんしん|変身|不死鳥|ファンクラブ'),
 ('motivo_recurrente',r'アホ魔王|バカさ加減|食べ物の恨み|宇宙最強|我が魔力|最強の魔王|女の覚悟|２０８４６|６４１３|全知全能の書|ゼタビ|ペタビ|偽りの最強|いつわりの最強|サロメ.*弟子'),
 ('dialecto_registro',r'ワシ|我輩|オレ様|ボク|ワタクシ|オラ|おめぇ|てめぇ|おぬし|まいど|おおきに|やさかい|ですわ|ませ|お父様|仰|しばく|っス|ッス|っす|スか|じゃろ|じゃのぅ|じゃねぇ|おるぞ|ごきげんよう'),
 ('glifo_nativo',r'[￥♪㎜㎝★㍉㌔㌢㍍㌘㌧㌃㌶㍑ⅣⅤⅥⅦⅧⅨ⑪⑫⑬⑭⑮⑯⑰○△□×]'),
 ('tono_indirecto',r'冗談|なんちゃって|なんてね|な～んて|皮肉|からか|嫌味|せいぜい|まさか|ふふっ|くっくっ|ご挨拶ね|どうかしら|どうかね'),
]
candidates=[]
for r in rows:
 if r['status']=='layout':continue
 for cat,pat in rules:
  matches=list(dict.fromkeys(re.findall(pat,r['jp'])))
  if matches:candidates.append(dict(id=r['id'],scene=r['scene'],tipo=cat,marcadores=' / '.join(matches),estado='nota_contextual_existente' if r['id'] in manual else 'candidato_lexico_no_confirmado',nota='Marcador automático de revisión; no equivale a una referencia comprobada.'))
write(base/'CONTEXT_CANDIDATES.tsv',candidates)
# Voice evidence per dynamic record: lexical markers describe the dialogue, not the actor.
groups=collections.defaultdict(list)
for r in rows:
 if r['group']=='NPC':groups[r['scene']].append(r)
npc=[]
for scene,rs in groups.items():
 t=' '.join(r['jp'] for r in rs);state=rs[0]['attribution_status']
 cats=[]
 for name,p in [('cortés',r'です|ます|ください|でしょう|ございます'),('coloquial',r'じゃん|ちゃ|だよ|だろ|よね|かな|ねー|だっけ|なんて'),('vulgar/informal',r'ねぇ|やが|しばく|クソ|っつ|ッス|っす|ペッ'),('ceremonioso',r'我々|わたくし|御|お仕え|様'),('emocional',r'！|♪|￥|ふふ|はは|はぁ|うぅ'),('didáctico',r'レベル|キャラメイク|アイテム|戦闘|転生|マナ|装備|インバイト|マップ|戦車')]:
  m=list(dict.fromkeys(re.findall(p,t)))
  if m:cats.append((name,'/'.join(m)))
 if not cats:cats=[('neutro o mínimo','sin marcador claro')]
 npc.append(dict(scene=scene,source_id=rs[0]['source_id'],speaker_es=rs[0]['speaker_es'],status=state,registro='; '.join(x[0] for x in cats),marcas='; '.join(x[1] for x in cats),pauta='Ajustar el tratamiento y el humor a este turno; la voz dinámica no es una identidad fija.' if state=='NPC_dinamico' else 'Aplicar ficha de voz individual o conservar silencio.'))
write(base/'NPC_VOICE_PROFILES.tsv',npc)
print('Notas de contexto:',len(notes),'IDs únicos:',len(manual),'candidatos:',len(candidates),'IDs candidatos:',len({r['id'] for r in candidates}),'perfiles NPC:',len(npc))
