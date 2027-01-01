"""A04: exact structured catalog translation and independent offset-pool validation."""
from repack import *
from menus import encode
from catalog_data import T
from collections import Counter
from build_a03 import width
import re,csv,json,unicodedata
R=list(csv.DictReader((B.parent/'game_script_v2/AUXILIARY_TEXT.tsv').open(),delimiter='\t'))
SPECS={'MAGIC.DAT':(8,112,{'nombre':(12,34),'descripcion':(34,91)}),'MITEM.DAT':(8,208,{'nombre':(0,21),'descripcion':(21,78)}),'DUNGEON.DAT':(8,100,{'nombre':(0,32)}),'EVENT.DAT':(16,84,{'titulo':(20,84)})}
cat={'岩':'Roca','石':'Piedra','木':'Árbol','花':'Flor','草':'Hierba','短剣':'Daga','剣':'Espada','刀':'Katana','ビーム剣':'Haz','斧':'Hacha','フライパン':'Sartén','鉄球':'Bola de hierro','ヌンチャク':'Nunchaku','小槌':'Martillo','槍':'Lanza','突剣':'Estoque','注射器':'Jeringa','釣り竿':'Caña','ライフル':'Rifle','火炎放射器':'Lanzallamas','ガトリング':'Gatling','バズーカ':'Bazuca','魔砲':'Cañón mágico','スパナ':'Llave','スコップ':'Pala','リモコン':'Control','爆弾':'Bomba','ドリル':'Taladro','魔法書':'Libro mágico','ロッド':'Vara','うちわ':'Abanico','磁石':'Imán','太鼓':'Tambor','パイ':'Tarta','風船':'Globo','箱':'Caja','ローブ':'Túnica','軽鎧':'Arm. ligera','重鎧':'Arm. pesada','盾':'Escudo','マント':'Capa','兜':'Yelmo','帽子':'Sombrero','ベルト':'Cinturón','くつ':'Calzado','オーブ':'Orbe','リング':'Anillo','めがね':'Gafas','筋肉':'Músculo','お守り':'Amuleto','秘宝':'Tesoro','装甲':'Blindaje','弾薬':'Munición','タンク':'Depósito','エンジン':'Motor','バリア':'Barrera','増幅器':'Amplificador','ＯＳ':'SO','ハンドル':'Volante','消費アイテム':'Consumible','ＵＦＯ':'OVNI','特殊':'Especial'}
icons=set('ⅦⅥⅨⅧ㌃㌶㍑㍗㍉㌔㍍㌢㌧㌘')
# No Kana/CJK except preserved special CP932 effects.
jpchars=re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
F=B/'catalog_overrides.tsv'
overrides={}
if F.exists():
 for l in csv.DictReader(F.open(),delimiter='\t'):overrides[l['key'],int(l['unique_index'])]=l['es']
def latin(s):
 # Foreign marks unavailable in the Spanish glyph atlas: retain spelling without those marks.
 return "".join(c if c in "áéíóúñüÁÉÍÓÚÑÜ¡¿" or ord(c)<128 or c in icons or c=="♪" else (unicodedata.normalize("NFD",c)[0] if unicodedata.combining(unicodedata.normalize("NFD",c)[-1]) else c) for c in s)
def entry(key,idx,jp):
 s=overrides.get((key,idx),T[key,idx])
 if key=='MITEM.DAT.descripcion':
  p=jp.split('：')[0];assert p in cat,(idx,jp)
  s=cat[p]+': '+s
 if key=='MAGIC.DAT.descripcion':
  pre=''.join(c for c in jp[:1] if c in icons)
  suff=''.join(c for c in jp[1:] if c in icons)
  s=pre+s+(' '+suff if suff else '')
  assert [x for x in s if x in icons]==[x for x in jp if x in icons],(key,idx,jp,s)
 return latin(s)
def apply(files):
 audit=[];fail=[]
 for n,(head,stride,fields) in SPECS.items():
  b=bytearray(base_files[n]);allowed=bytearray(len(b));nc=struct.unpack_from('<I',b)[0];assert len(b)==head+nc*stride
  for field,(st,en) in fields.items():
   key=n+'.'+field
   rows=[a for a in R if a['source']==n and a['field']==field]
   uniq=list(dict.fromkeys(a['jp'] for a in rows));indices={s:i for i,s in enumerate(uniq)}
   assert len(rows)==nc and all((key,i) in T for i in range(len(uniq)))
   for a in rows:
    idx=int(a['record_index']);jp=a['jp'];u=indices[jp];p=head+idx*stride+st;cap=en-st;z=p+cap
    assert p==int(a['offset']) and b[p:z].split(b'\0')[0].decode('cp932')==jp
    old=jp.encode('cp932');assert len(old)<cap and not any(b[p+len(old):z])
    s=entry(key,u,jp);assert not jpchars.search(s),(key,u,s)
    try:raw=encode(s)
    except UnicodeEncodeError as e:fail.append((key,u,'encoding',s,str(e)));continue
    if len(raw)+1>cap:
     fail.append((key,u,len(raw)+1,cap,s));continue
    b[p:z]=raw+b'\0'*(cap-len(raw));allowed[p:z]=b'\1'*cap
    assert b[p:z].split(b'\0')[0]==raw
    audit.append(dict(source=n,record=idx,field=field,unique_index=u,offset=p,jp=jp,es=s,capacity=cap,encoded=len(raw)+1,pixels=width(s),status='applied'))
  assert all(a==z or allowed[i] for i,(a,z) in enumerate(zip(b,base_files[n])))
  files[n]=bytes(b)
 # Five indexed name groups. Keep every pointer and name ID. Repack only the string pool;
 # offsets are 16-bit relative to the pool, no fixed original slot constraint.
 n='NAME.DAT';b=base_files[n];ns=struct.unpack_from('<5H',b);nt=sum(ns);assert nt==934
 start=10+nt*2;old=struct.unpack_from(f'<{nt}H',b,10);blob=b[start:]
 assert sorted(old)==[0]+[i+1 for i,c in enumerate(blob[:-1]) if c==0]
 byoff={};offset=0
 for g,count in enumerate(ns):
  for k in range(count):
   p=old[offset];x=blob[p:blob.index(0,p)];jp=x.decode('cp932');s=overrides.get((f'NAME.{g}',k),T[f'NAME.{g}',k]);assert not jpchars.search(s)
   s=latin(s);raw=encode(s);assert b'\0' not in raw
   # original maximum available characters checked across all names (engine name buffers).
   if len(raw)>20:fail.append((f'NAME.{g}',k,len(raw)+1,21,s))
   byoff[p]=(raw,offset,g,k,jp,s);offset+=1
 newblob=bytearray();ptr=[None]*nt
 for p,(raw,idx,g,k,jp,s) in sorted(byoff.items()):
  ptr[idx]=len(newblob);newblob.extend(raw+b'\0')
  audit.append({'source':n,'record':idx,'field':f'grupo_{g}','unique_index':k,'offset':start+p,'jp':jp,'es':s,'capacity':21,'encoded':len(raw)+1,'pixels':width(s),'status':'applied'})
 assert len(newblob)<65536
 files[n]=b[:10]+struct.pack(f'<{nt}H',*ptr)+newblob
 # Independent reparse of all pointers and all translated strings after relocation.
 for oldp, (raw,idx,g,k,jp,s) in byoff.items():
  p=struct.unpack_from('<H',files[n],10+idx*2)[0]+start
  assert files[n][p:files[n].index(0,p)]==raw
 (B/'CATALOG_FAIL.json').write_text(json.dumps(list(dict.fromkeys(fail)),ensure_ascii=False,indent=2))
 if fail:
  print('FAIL unique',len(set(fail)))
  for f in list(dict.fromkeys(fail)):print(*f,sep='\t')
  return None
 print('catalogs translated',dict(Counter((x['source']+'.'+x['field']) for x in audit)))
 with (B/'CATALOG_MASTER_A04.tsv').open('w',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(audit[0]),delimiter='\t');w.writeheader();w.writerows(audit)
 return audit
if __name__=='__main__':apply(base_files.copy())
