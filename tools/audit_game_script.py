#!/usr/bin/env python3
"""V2 audit of the local Japanese ISO. Requires PPSSPP's re-decrypt/re-module outputs.
No source game text is exported in --metadata-only mode.
"""
import argparse, collections, csv, json, pathlib, re, struct
from extract_game_script import *
BASIC={2:0,3:0,4:0,5:2,6:2,7:0,8:0,9:2,10:2,11:3,12:3,13:0,14:0,15:0,16:0,17:0,18:0,19:0,0x65:3,0xc9:1,0xfa:1,0xfb:0,0xfc:0,0xfd:0,0xfe:0,0xff:0}
JP=re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
def read_tsv(p):
    with p.open(encoding='utf-8') as f: return list(csv.DictReader(f,delimiter='\t'))
def tsv(p,rows,omit=()):
    if rows: output_tsv(p,[k for k in rows[0] if k not in omit],rows)
def dispatch(re_dir):
    asm=next(re_dir.rglob('088ac460*.asm')).read_text(); ops={}; last=None
    for line in asm.splitlines():
        m=re.search(r'= ([0-9a-f]{8}) <[^>]+>',line)
        if m:last=m[1]
        m=re.search(r'sw\s+a0, 0x([0-9A-F]+)\(a1\)',line)
        if m and last:ops[int(m[1],16)//4]=last
    assert len(ops)==157
    ops[0x7a]='088a6da4'
    return ops
def script_commands(x,ops,base=0,depth=0):
    p=0
    while p<len(x):
        assert p+2<=len(x)
        op,n=x[p:p+2];h=2
        if op==7:
            assert p+3<=len(x);n+=x[p+2]*256;h=3
        assert op in ops and p+h+n<=len(x),(base+p,op,n,len(x))
        pl=x[p+h:p+h+n]
        yield base+p,op,n,h,pl,depth
        if op==7:
            assert pl and pl[0]>0
            a=8*pl[0]
            assert a<=len(pl),(base+p,a,len(pl))
            yield from script_commands(pl[a:],ops,base+p+h+a,depth+1)
        p+=h+n
    assert p==len(x)
def talk_commands(x,base=0,branch=''):
    p=0;sp=None;vc=None;page=1;line=1
    while p<len(x):
        q=p;op=x[p];p+=1
        if op==1:
            a=p
            while p<len(x) and x[p]!=0:p+=2
            assert p<len(x) and x[p]==0,(base+q,'unterminated')
            yield ('text',base+q,base+a,base+p,sp,vc,page,line,'line',branch)
            p+=1;line+=1
        elif op==0x14:
            n=x[p];p+=1;assert 1<=n<=16
            yield ('control',base+q,op,n,1,branch)
            for opt in range(n):
                k=x.find(b'\x01',p);assert k>=0
                z=x.find(b'\x00',k+1);assert z>=0
                option=str(base+q)+':'+str(opt+1)
                yield ('text',base+k,base+k+1,base+z,sp,vc,page,line,'choice',option)
                end=x.find(b'\xff',z+1);fd=x.find(b'\xfd',z+1,end if end>=0 else len(x))
                if fd>=0 and opt==n-1:end=fd
                assert end>=0
                yield from talk_commands(x[z+1:end],base+z+1,option)
                p=end+1
            if x[p-1]==0xfd:continue
            end=x.find(b'\xfd',p);assert end>=0;p=end+1
        elif op in BASIC or 0x15<=op<0x65:
            n=BASIC.get(op,0);assert p+n<=len(x)
            arg=int.from_bytes(x[p:p+n],'little')
            if op==5:sp=arg
            if op==6:vc=arg
            yield ('control',base+q,op,arg,n,branch);p+=n
            if op in (2,3):page+=1;line=1;vc=None
        else:raise ValueError((base+q,hex(op)))
def plain_commands(name,x):
    p=0;page=1;line=1
    while p<len(x):
        q=p;op=x[p];p+=1
        if op==1:
            a=p;z=x.find(b'\0',a)
            if z<0 and name=='PEOPLETALK.DAT' and p==len(x):
                yield ('anomaly',q,'dangling final marker, no text bytes');break
            assert z>=0,(name,q,x[q:].hex())
            yield ('text',q,a,z,None,None,page,line,'line','');p=z+1;line+=1
        elif op==0 and name=='PEOPLETALK.DAT':continue
        elif op==255:page+=1;line=1;yield ('control',q,op,0,0,'')
        elif name=='TOWNTALK.DAT' and op in (0x14,0x1e):
            n=0 if op==0x14 else 2;assert p+n<=len(x)
            yield ('control',q,op,int.from_bytes(x[p:p+n],'little'),n,'');p+=n
        else:raise ValueError((name,q,hex(op)))
def categorise(name,i,s):
    if name=='TALK.DAT':
        if 928<=i<=997:return ('ayuda','',s,'documentado_id')
        if 998<=i<=1029:return ('tutorial','',s,'candidato')
        if 1030<=i<=1081:
            ch=s//100; scene=s%100
            return ('finales_alternativos' if s in (907,908,909,910,911,912) else 'historia_principal',ch,scene,'orden_id_no_playthrough')
        if 1082<=i<=1118:return ('eventos_opcionales','',s,'orden_id_no_playthrough')
        if 1120<=i<=1134:return ('historia_Petta',s//100-30,s%100,'orden_id_no_playthrough')
        return ('sistema_y_enrutamiento','',s,'sin_asignar')
    if name=='PEOPLETALK.DAT':return ('NPC',s//100,s%100,'grupo_progreso_NPC' if s!=9999 else 'dummy')
    if name=='TOWNTALK.DAT':return ('ciudad','',s,'id')
    if name=='SCRIPT.DAT':return ('script_motor','',s,'id')
    raise ValueError(name)
def candidate_name(x):
    return x.split(b'\0',1)[0].decode('cp932','strict')
def speaker_map(files):
    b=files['CHAR.DAT'];mp=collections.defaultdict(set)
    for i in range(U32(b,0)):
        r=b[8+i*338:8+(i+1)*338]
        mp[U16(r,132)].add(candidate_name(r[:22]))
    return mp
SPECIAL_PORTRAITS={9830:('ミッキー','TALK-103/201: nombre en intervenciones vecinas'),9831:('オルフェリア','TALK-203: nombre de ambas cabezas, TALK-909: habla de Mickey y Draizen'),9832:('ドライゼン','TALK-105: se identifica por su nombre'),9850:('バビロン','TALK-201: identificación directa'),9851:('バビロン（若年）','TALK-1017: identificación directa, versión joven'),9870:('サロメ','TALK-905: identificación directa'),9880:('トレニア','TALK-907: identidad del libro y diálogo continuo'),9881:('トレニア','TALK-907: identificación directa'),9890:('調停者','TALK-801: rol explícito, nombre propio no establecido'),9892:('マローネ','TALK-1001: identificación directa')}
def resolve_speaker(sp,mp):
    if sp is None:return '', '', 'no_indicado'
    if sp in (0,65534,65535):return sp,'','sin_retrato_o_especial'
    if sp>10000:sp-=10000
    if sp in SPECIAL_PORTRAITS:
        return sp,SPECIAL_PORTRAITS[sp][0],'retrato_contexto_rol' if sp==9890 else 'retrato_contexto_identificado'
    vals=sorted(mp.get(sp,set())-{''})
    return sp,' / '.join(vals), 'retrato_CHAR_unico' if len(vals)==1 else 'retrato_CHAR_ambiguo' if vals else 'retrato_sin_nombre_CHAR'
def aux_text(files):
    specs={'CHAR.DAT':(338,[('nombre',0,22),('titulo',22,43),('descripcion',43,101)]),
    'DUNGEON.DAT':(100,[('nombre',0,32)]),'MAGIC.DAT':(112,[('nombre',12,34),('descripcion',34,96)]),
    'MITEM.DAT':(208,[('nombre',0,21),('descripcion',21,78)]),'PROTECTION.DAT':(80,[('nombre',1,23),('descripcion',23,80)]),
    'WISH.DAT':(136,[('nombre',9,72),('descripcion',72,136)])}
    rows=[]
    for nm,(width,fields) in specs.items():
        b=files[nm];assert len(b)==8+U32(b,0)*width
        for i in range(U32(b,0)):
            for field,a,z in fields:
                off=8+i*width+a;v=b[off:8+i*width+z].split(b'\0')[0]
                if not v:continue
                try:t=v.decode('cp932');q='campo_estructurado'
                except UnicodeDecodeError:t=v.decode('cp932','replace');q='revisar_codificacion'
                rows.append(dict(source=nm,record_index=i,field=field,offset=off,byte_length=len(v),status=q,jp=t,es=''))
    for e in event_index(files['EVENT.DAT']):
        rows.append(dict(source='EVENT.DAT',record_index=e['record_index'],field='titulo',offset=e['offset']+20,byte_length=len(e['title_jp'].encode('cp932')),status='campo_estructurado',jp=e['title_jp'],es=''))
    # NAME.DAT: candidates from runs of pairs at NUL boundaries, no assumptions about group structure.
    b=files['NAME.DAT']
    for m in re.finditer(rb'(?<=\x00)((?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]){2,})\x00',b):
        try:t=m[1].decode('cp932')
        except UnicodeDecodeError:continue
        if JP.search(t):rows.append(dict(source='NAME.DAT',record_index='',field='nombre_candidato',offset=m.start(1),byte_length=len(m[1]),status='candidato',jp=t,es=''))
    return rows
def exe_text(elf,re_dir):
    b=elf.read_bytes();assert b[:4]==b'\x7fELF'
    # Use ELF sections, actual loader base and disassembly xrefs; not fixed file offsets.
    shoff=U32(b,32); entsize=U16(b,46); n=U16(b,48); names=U16(b,50)
    sh=[struct.unpack_from('<10I',b,shoff+i*entsize) for i in range(n)]
    nb=b[sh[names][4]:sh[names][4]+sh[names][5]]
    sec={nb[r[0]:].split(b'\0')[0].decode():r for r in sh}
    # This PRX has stripped section names. Identify the verified data sections by index and geometry.
    if '.rodata' not in sec:
        assert len(sh)==53 and sh[37][4:6]==(0x180a00,0xe9c8) and sh[39][4:6]==(0x18f400,0x4fbc7)
        sec['.rodata'],sec['.data']=sh[37],sh[39]
    refs=collections.Counter()
    for p in re_dir.rglob('*.asm'):
        for m in re.finditer(r';\s*=\s*([0-9a-fA-F]{8})(?:\s|$)',p.read_text(errors='replace')):
            refs[int(m[1],16)]+=1
    rows=[];covered=[]
    for name in ('.rodata','.data'):
        r=sec[name];va=0x08804000+r[3];off,size=r[4:6];data=b[off:off+size]
        def add(i,kind,refcount):
            end=data.find(b'\0',i,min(len(data),i+2048))
            if end<0 or end==i:return
            raw=data[i:end]
            try:t=raw.decode('cp932')
            except UnicodeDecodeError:return
            if not JP.search(t) or not all(c.isprintable() or c in '\n\r\t' for c in t):return
            rows.append(dict(section=name,offset=off+i,address=f'{va+i:08x}',byte_length=len(raw),references=refcount,status=kind,jp=t,es=''))
            covered.append((off+i,off+end))
        for addr,c in sorted(refs.items()):
            if va<=addr<va+size:add(addr-va,'referencia_disassembly',c)
        for m in re.finditer(rb'(?<=\x00)((?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]){2,})\x00',data):
            i=m.start(1)
            if any(a<=off+i<z for a,z in covered):continue
            add(i,'candidato_sin_referencia',0)
    return rows
def scan_resources(container,ent):
    rows=[];errors=[];hits=[]
    rx=re.compile(rb'(?<=\x00)((?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]){4,})\x00')
    def scan(x,nm,layer):
        for m in rx.finditer(x):
            try:t=m[1].decode('cp932')
            except UnicodeDecodeError:continue
            kana=sum(0x3040<=ord(c)<=0x30ff for c in t)
            if kana>=2 and kana/len(t)>=.25 and len(set(t))>=3:
                hits.append(dict(resource=nm,layer=layer,offset=m.start(1),length=len(m[1]),jp=t))
    parts=sorted(n for n in ent if re.fullmatch(r'START2_\d+\.DAT',n));joined=b''.join(container[ent[n][0]:sum(ent[n])] for n in parts);part_offsets={};pos=0
    for n in parts:part_offsets[n]=pos;pos+=ent[n][1]
    for nm,(p,s) in ent.items():
        x=container[p:p+s];k=0;dbytes=0;before=len(hits)
        # START2 is split at arbitrary boundaries; read blocks through next part.
        scan_data=joined[part_offsets[nm]:] if nm in part_offsets else x
        for m in re.finditer(b'YKCMP_V1',x):
            a=m.start()
            try:
                typ,pack,raw=struct.unpack_from('<III',scan_data,a+8)
                if typ!=4 or pack<20 or pack>len(scan_data)-a or raw>64*1024*1024:raise ValueError('invalid bounds')
                d=ykcmp(scan_data[a:a+pack]);k+=1;dbytes+=len(d)
                if nm!='START.KS4':scan(d,nm,f'ykcmp@{a}')
            except Exception as e:errors.append(dict(resource=nm,offset=a,error=str(e)))
        if nm.endswith('.DAT') and not nm.startswith(('START2_','ANM','MP','SE','VOICE')):scan(x,nm,'raw')
        rows.append(dict(resource=nm,size=s,container_offset=p,extension=nm.rsplit('.',1)[-1],ykcmp_blocks=k,decoded_bytes=dbytes,candidate_count=len(hits)-before))
    return rows,errors,hits
def audit(iso,elf,re_dir,out,public,old=None):
    out.mkdir(parents=True,exist_ok=True)
    with iso.open('rb') as f:
        inventory=list(iso_files(f));_,o,n=next(r for r in inventory if r[0].endswith('/DATA.DAT'))
        f.seek(o);container=f.read(n)
    ent=pspfs(container);p,n=ent['START.KS4'];files=dsarc(ykcmp(container[p:p+n]))
    ops=dispatch(re_dir);mp=speaker_map(files)
    if old is None:
        # Reconstruct V1 IDs using its original span ordering even on a clean checkout.
        stable={(nm,i,a):f'{nm[:-4]}-{i:04d}-{j:03d}' for nm in MODES for i,s,h,o,x in records(nm,files[nm]) for j,(a,z,m,t) in enumerate(spans(nm,x),1)}
    else:stable={(r['source'],int(r['record_index']),int(r['record_offset'])):r['id'] for r in read_tsv(old)}
    rows=[];scenes=[];cmds=[];edges=[];errors=[];counts={};hist=collections.Counter();talkhist=collections.Counter();speaker_counts=collections.Counter()
    for nm in MODES:
        b=files[nm];c=collections.Counter()
        for i,s,h,o,x in records(nm,b):
            if nm=='PEOPLETALK.DAT':s=U16(h,0)
            group,ch,scene,confidence=categorise(nm,i,s)
            rid=f'{nm[:-4]}-{i:04d}';c['records']+=1
            req=exc='';ctx=variant=''
            if nm=='TALK.DAT':
                ctx=U16(h,8);variant=U16(h,10)
                req=','.join(str(U16(h,16+2*j)) for j in range(min(U16(h,12),4)))
                exc=','.join(str(U16(h,24+2*j)) for j in range(min(U16(h,14),4)))
            elif nm in ('TOWNTALK.DAT','PEOPLETALK.DAT'):variant=U16(h,2)
            row_start=len(rows)
            rr=dict(record_id=rid,source=nm,record_index=i,source_id=s,group=group,chapter_or_npc_group=ch,scene_order=scene,order_status=confidence,context_id=ctx,variant=variant,required_flags=req,excluded_flags=exc,offset=o,byte_length=len(x),sha256=sha(x),text_segments=0,blank_commands=0)
            def add(a,z,sp,vc,page,line,kind,branch,marker):
                if a==z:c['blank_commands']+=1;rr['blank_commands']+=1;return
                raw=x[a:z];t=raw.decode('cp932','strict')
                code,names,prob=resolve_speaker(sp,mp)
                if kind=='choice':prob='opcion_del_jugador';names='Jugador (opción)'
                if nm=='PEOPLETALK.DAT':
                    prob='NPC_dinamico_o_invitado';names=f'NPC de grupo {ch}, turno {scene}, variante {variant}' if s!=9999 else 'Registro dummy'
                    if s==1000:names='Castille (contexto)';prob='NPC_contexto_candidato'
                    if s==1002:names='Flonne (contexto)';prob='NPC_contexto_candidato'
                    if s==1010:names='Prinny (contexto)';prob='NPC_contexto_candidato'
                elif nm=='TOWNTALK.DAT':prob='interlocutor_ciudad_dinamico';names=f'Interlocutor ciudad {s}, variante {variant}'
                elif nm=='SCRIPT.DAT':prob='texto_script_sin_retrato';names='Motor/script (sin hablante explícito)'
                elif prob=='sin_retrato_o_especial':names='Sin retrato / narración o efecto'
                elif prob=='no_indicado':names='Sin hablante explícito'
                r=dict(id=stable.get((nm,i,a),f'{rid}-NEW-{a:04x}'),source=nm,record_index=i,source_id=s,group=group,chapter_or_npc_group=ch,scene_order=scene,order_status=confidence,scene=rid,context_id=ctx,variant=variant,required_flags=req,excluded_flags=exc,speaker_code_raw='' if sp is None else sp,speaker_portrait=code,speaker=names,speaker_status=prob,voice_code='' if vc is None else vc,page=page,line=line,kind=kind,branch=branch,offset=o+a,record_offset=a,byte_length=z-a,marker=marker,status='layout' if not t.strip() else 'pending',jp=t,es='',notes='')
                assert b[o+a:o+z]==raw
                rows.append(r);rr['text_segments']+=1;c['segments']+=1;speaker_counts[(nm,prob)]+=1
            if nm=='SCRIPT.DAT':
                for q,op,n,head,pl,depth in script_commands(x,ops):
                    c['instructions']+=1;hist[op]+=1;c['conditional_blocks']+=(op==7)
                    target=''
                    if op in (0x21,0x22,0x23,0x27) and len(pl)>=3:
                        target=int.from_bytes(pl[:3],'little')
                        edges.append(dict(source=nm,record_id=rid,source_id=s,relative_offset=q,opcode=f'{op:02x}',target_table='TALK.DAT' if op==0x27 else 'SCRIPT.DAT',target_id_raw=target,branch='',confidence='raw_operand_may_be_variable'))
                    if op==0x32:
                        assert pl and pl[-1]==0 and b'\0' not in pl[:-1]
                        add(q+head,q+head+len(pl)-1,None,None,'','','text_script','','32')
                    cmds.append(dict(record_id=rid,source_id=s,relative_offset=q,absolute_offset=o+q,opcode=f'{op:02x}',handler='0x'+ops[op],payload_length=n,depth=depth,target_id_raw=target))
                c['parsed_payload_bytes']+=len(x)
            else:
                gen=talk_commands(x) if nm=='TALK.DAT' else plain_commands(nm,x)
                for item in gen:
                    if item[0]=='text':
                        _,q,a,z,sp,vc,page,line,kind,branch=item
                        add(a,z,sp,vc,page,line,kind,branch,'01')
                    elif item[0]=='anomaly':errors.append(dict(source=nm,record_id=rid,offset=o+item[1],note=item[2]))
                    else:
                        _,q,op,arg,n,branch=item;talkhist[(nm,op)]+=1
                        if nm=='TALK.DAT' and op in (9,10,11,12):
                            edges.append(dict(source=nm,record_id=rid,source_id=s,relative_offset=q,opcode=f'{op:02x}',target_table={9:'FLAG_SET',10:'FLAG_CLEAR',11:'SCRIPT.DAT',12:'TALK.DAT'}[op],target_id_raw=arg,branch=branch,confidence='engine_handler'))
            for match in LONG.finditer(x):
                if not any(r['record_offset']<=match.start() and match.end()<=r['record_offset']+r['byte_length'] for r in rows[row_start:]):
                    errors.append(dict(source=nm,record_id=rid,offset=o+match.start(),note='unaccounted_long_CP932_run'))
            scenes.append(rr)
        counts[nm]=dict(c)
    assert len({r['id'] for r in rows})==len(rows)
    assert set(stable.values()) <= {r['id'] for r in rows}, 'V1 IDs lost'
    order={'historia_principal':0,'finales_alternativos':1,'historia_Petta':2,'eventos_opcionales':3,'tutorial':4,'ayuda':5,'NPC':6,'ciudad':7,'sistema_y_enrutamiento':8,'script_motor':9}
    rows.sort(key=lambda r:(order[r['group']],r['chapter_or_npc_group'] or 0,r['scene_order'],r['record_index'],r['record_offset']))
    scenes.sort(key=lambda r:(order[r['group']],r['chapter_or_npc_group'] or 0,r['scene_order'],r['record_index']))
    # All IDs including routing records participate in target lookup.
    targets=collections.defaultdict(list)
    for r in scenes:targets[r['source'],r['source_id']].append(r['record_id'])
    for e in edges:
        e['target_records']=';'.join(targets.get((e['target_table'],e['target_id_raw']),[]))
    aux=aux_text(files);exe=exe_text(elf,re_dir);resources,res_errors,res_hits=scan_resources(container,ent)
    summary=dict(format_version=2,iso_inventory=[dict(path=a,offset=b,size=c) for a,b,c in inventory],tables=counts,total_records=len(scenes),total_segments=len(rows),layout_segments=sum(r['status']=='layout' for r in rows),new_segments=len(rows)-len(stable),prior_ids_preserved=len(stable),script_dispatch_registered=157,script_used_opcodes=len(hist),script_opcode_counts={f'{k:02x}':v for k,v in sorted(hist.items())},talk_control_counts={f'{n}:{k:02x}':v for (n,k),v in sorted(talkhist.items())},speaker_status={f'{n}:{s}':v for (n,s),v in sorted(speaker_counts.items())},scene_groups=dict(collections.Counter(r['group'] for r in scenes)),resources=len(resources),start_files=list(files),decoded_ykcmp_blocks=sum(r['ykcmp_blocks'] for r in resources),resource_scan_errors=res_errors,resource_text_candidates=len(res_hits),aux_text_rows=len(aux),aux_status=dict(collections.Counter(r['status'] for r in aux)),executable_text_rows=len(exe),executable_status=dict(collections.Counter(r['status'] for r in exe)),edge_count=len(edges),anomalies=errors,limitations=['Framing of SCRIPT instructions is complete, not all handlers semantically decoded.','Portrait IDs are display resources, not proof of a specific speaking character; aliases and dynamic speakers unresolved.','Scene order inferred from IDs, not all routes replayed.','Auxiliary text scan and executable references are not exhaustive proof of every text, especially visual textures, compressed formats other than YKCMP, or encrypted DATA2.DAT.','One trailing NPC marker lacks terminator but has no text bytes.','START2 split parts joined for blocks crossing file boundaries.'])
    tsv(out/'GAME_SCRIPT_INDEX.tsv',rows,('jp','speaker','es','notes'))
    tsv(out/'SCENE_INDEX.tsv',scenes)
    # The two selector records of 950 and flag prerequisites prove the final route fork.
    routes=[dict(route='seleccion_normal',source_id=950,required='906',excluded='907,910,3797',next_id=907,meaning='ruta final buena',evidence='TALK-1074 0c'),
            dict(route='seleccion_alternativa',source_id=950,required='906,3797',excluded='907,910',next_id=910,meaning='ruta final alternativa',evidence='TALK-1075 0c'),
            dict(route='buena',source_id=907,required='906',excluded='907,999',next_id=908,meaning='desenlace principal',evidence='TALK-1076 09/0c'),
            dict(route='buena',source_id=908,required='907',excluded='908,999',next_id=909,meaning='transición al epílogo',evidence='TALK-1077 09/0c'),
            dict(route='buena',source_id=909,required='908',excluded='909,999',next_id='',meaning='epílogo; flag 999',evidence='TALK-1078 09'),
            dict(route='alternativa',source_id=910,required='906',excluded='910,999',next_id='911/912',meaning='combate final alternativo',evidence='TALK-1079 y cabeceras'),
            dict(route='alternativa_victoria',source_id=911,required='910',excluded='911,999',next_id='',meaning='victoria; final no bueno',evidence='TALK-1080 contexto y flag 999'),
            dict(route='alternativa_derrota',source_id=912,required='910',excluded='912,999',next_id='',meaning='derrota; final no bueno',evidence='TALK-1081 contexto')]
    for route in routes:
        assert any(r['source']=='TALK.DAT' and r['source_id']==route['source_id'] and r['required_flags']==route['required'] and r['excluded_flags']==route['excluded'] for r in scenes)
    tsv(out/'ENDING_ROUTES.tsv',routes)
    tsv(out/'SCRIPT_OPCODE_INDEX.tsv',[dict(opcode=f'{op:02x}',handler='0x'+ops[op],count=hist[op]) for op in sorted(ops)])
    tsv(out/'REFERENCE_INDEX.tsv',edges);tsv(out/'RESOURCE_INVENTORY.tsv',resources)
    tsv(out/'EBOOT_TEXT_INDEX.tsv',exe,('jp','es'));tsv(out/'AUXILIARY_TEXT_INDEX.tsv',aux,('jp','es'))
    tsv(out/'SPEAKER_INDEX.tsv',[dict(portrait=sp,characters=len(names),speaker=' / '.join(sorted(names)),evidence='CHAR.DAT offset 132') for sp,names in sorted(mp.items())]+[dict(portrait=sp,characters=1,speaker=nm,evidence=ev) for sp,(nm,ev) in SPECIAL_PORTRAITS.items()],('speaker',) if public else ())
    (out/'AUDIT_V2.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    if not public:
        tsv(out/'GAME_SCRIPT_MASTER.tsv',rows);tsv(out/'SCRIPT_COMMANDS.tsv',cmds);tsv(out/'EBOOT_TEXT.tsv',exe);tsv(out/'AUXILIARY_TEXT.tsv',aux)
        for group in order:
            selected=[r for r in rows if r['group']==group]
            tsv(out/(group+'.tsv'),selected)
            if not selected:continue
            with (out/(group+'.md')).open('w',encoding='utf-8') as f:
                f.write('# '+group+'\n\n');last=None
                for r in selected:
                    if r['scene']!=last:
                        last=r['scene'];f.write(f"\n## {last} | ID {r['source_id']} | capítulo/grupo {r['chapter_or_npc_group']} | escena {r['scene_order']}\n\n")
                    f.write(f"**{r['id']}** — {r['speaker'] or r['speaker_status']} ({r['speaker_portrait']})\n\n{r['jp']}\n\nES: \n\n")
    return summary
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('iso',type=pathlib.Path);ap.add_argument('--elf',type=pathlib.Path,required=True);ap.add_argument('--re-dir',type=pathlib.Path,required=True);ap.add_argument('-o','--out',type=pathlib.Path,required=True);ap.add_argument('--metadata-only',action='store_true');ap.add_argument('--old-master',type=pathlib.Path);a=ap.parse_args()
    print(json.dumps(audit(a.iso,a.elf,a.re_dir,a.out,a.metadata_only,a.old_master),ensure_ascii=False,indent=2))
