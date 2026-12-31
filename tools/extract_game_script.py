#!/usr/bin/env python3
"""Extract editable dialogue metadata from a user-supplied Phantom Kingdom Portable JP ISO.
Only stdlib; no downloads, no ISO modifications. Generated corpus is local by default.
"""
import argparse, collections, csv, hashlib, json, pathlib, re, struct, zipfile

U32=lambda b,p: struct.unpack_from('<I',b,p)[0]
U16=lambda b,p: struct.unpack_from('<H',b,p)[0]
def sha(b): return hashlib.sha256(b).hexdigest()
def iso_files(f):
    f.seek(16*2048); pvd=f.read(2048)
    if pvd[1:6]!=b'CD001': raise ValueError('ISO9660 signature missing')
    def walk(rec,prefix):
        f.seek(U32(rec,2)*2048); data=f.read(U32(rec,10)); i=0
        while i<len(data):
            n=data[i]
            if not n: i=(i//2048+1)*2048; continue
            r=data[i:i+n]; i+=n
            name=r[33:33+r[32]]
            if name in (b'\0',b'\1'): continue
            path=prefix+'/'+name.decode('ascii').split(';')[0]
            if r[25]&2: yield from walk(r,path)
            else: yield path,U32(r,2)*2048,U32(r,10)
    yield from walk(pvd[156:190],'')
def pspfs(b):
    if b[:8]!=b'PSPFS_V1': raise ValueError('PSPFS_V1 signature missing')
    out={}
    for i in range(U32(b,8)):
        name,size,off=struct.unpack_from('<24sII',b,16+i*32)
        name=name.split(b'\0')[0].decode('ascii')
        if name in out or off+size>len(b): raise ValueError(f'Invalid PSPFS entry: {i}')
        out[name]=(off,size)
    return out
def ykcmp(b):
    if b[:8]!=b'YKCMP_V1': raise ValueError('YKCMP signature missing')
    typ,packed,raw=struct.unpack_from('<III',b,8)
    if typ!=4 or packed>len(b): raise ValueError('Unsupported YKCMP format')
    out=bytearray(); i=20
    while i<packed:
        c=b[i]; i+=1
        if c<128:
            out+=b[i:i+c]; i+=c; continue
        if c<192: n=(c>>4)-7; dist=(c&15)+1
        elif c<224: n=(c&31)+2; dist=b[i]+1; i+=1
        else: n=((c&31)<<4 | b[i]>>4)+3; dist=((b[i]&15)<<8 | b[i+1])+1; i+=2
        if dist>len(out): raise ValueError('Invalid YKCMP backreference')
        pattern=out[-dist:]
        out+=(pattern*((n+dist-1)//dist))[:n]
    if i!=packed or len(out)!=raw: raise ValueError('YKCMP size mismatch')
    return bytes(out)
def dsarc(b):
    if b[:8]!=b'DSARC FL': raise ValueError('DSARC FL signature missing')
    out={}
    for i in range(U32(b,8)):
        name,size,off=struct.unpack_from('<40sII',b,16+i*48)
        name=name.split(b'\0')[0].decode('ascii')
        if name in out or off+size>len(b): raise ValueError(f'Invalid DSARC entry: {i}')
        out[name]=b[off:off+size]
    return out

PAIR=rb'[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]'
MARKED=re.compile(rb'(?=\x01((?:'+PAIR+rb'|[\x20-\x7e\xa1-\xdf])+)\x00)')
FULLWIDTH=re.compile(rb'(?:'+PAIR+rb')+')
LONG=re.compile(rb'(?:'+PAIR+rb'){6,}')
MODES={'TALK.DAT':(8,32,0),'PEOPLETALK.DAT':(8,8,4),'TOWNTALK.DAT':(8,8,4),'SCRIPT.DAT':(4,4,0)}

def records(name,b):
    head,width,offpos=MODES[name]; n=U32(b,0)
    table_end=head+n*width
    start=table_end+(n*4 if name=='SCRIPT.DAT' else 0)
    offsets=[U32(b,head+i*width+offpos) for i in range(n)]+[len(b)-start]
    if offsets!=sorted(offsets) or offsets[0]!=0 or len(set(offsets[:-1]))!=n: raise ValueError(f'Bad index: {name}')
    if name in ('PEOPLETALK.DAT','TOWNTALK.DAT') and U32(b,4)!=len(b)-start: raise ValueError(f'Bad payload size: {name}')
    for i,(a,z) in enumerate(zip(offsets,offsets[1:])):
        hdr=b[head+i*width:head+(i+1)*width]
        src_id=U32(b,table_end+i*4) if name=='SCRIPT.DAT' else U32(hdr,4) if name=='TALK.DAT' else U32(hdr,0) if name=='PEOPLETALK.DAT' else U16(hdr,0)
        yield i,src_id,hdr,start+a,b[start+a:start+z]

def spans(name,x):
    """Known markers. Text starts at byte offset a, excludes NUL delimiter.
    Script commands 0x3132 and 0x3270 have fixed and sized strings respectively."""
    hits=[]
    if name=='SCRIPT.DAT':
        for m in re.finditer(rb'\x32\x31|\x70\x32',x):
            p=m.end()
            if m[0]==b'\x32\x31': length=49
            else:
                if p>=len(x): continue
                length=x[p]; p+=1
            z=p+length-1
            if length<2 or z>=len(x) or x[z]!=0 or b'\0' in x[p:z]: continue
            hits.append((p,z,m[0].hex()))
    else:
        for m in MARKED.finditer(x):
            a,z=m.span(1); raw=m[1]
            # At least one full-width CP932 character, including layout-only spaces.
            # Isolated ASCII/halfwidth bytes are indistinguishable from numeric operands here.
            if not re.search(PAIR,raw): continue
            hits.append((a,z,'01'))
    verified=[]
    for a,z,marker in sorted(hits):
        raw=x[a:z]
        try: text=raw.decode('cp932')
        except UnicodeDecodeError: continue
        if not text or not all(ord(c)>=32 for c in text): continue
        if verified and a<verified[-1][1]: raise ValueError('Overlapping text candidates')
        verified.append((a,z,marker,text))
    return verified

def event_index(b):
    n=U32(b,0)
    if len(b)!=16+n*84: raise ValueError('Unexpected EVENT.DAT size')
    for i in range(n):
        off=16+i*84; r=b[off:off+84]
        title=r[20:].split(b'\0',1)[0].decode('cp932','strict')
        yield {'record_index':i,'event_id_raw':U32(r,0),'event_number_raw':r[0],
               'field_08':U32(r,8),'field_12':U32(r,12),'chapter_confirmed':'',
               'title_jp':title,'title_es':'','offset':off}

FIELDS=['id','source','record_index','source_id','context_id_raw','variant_raw','chapter','scene','speaker_code_candidate','speaker','voice_code_candidate','page_candidate','line_candidate','offset','record_offset','byte_length','marker','following_control','status','jp','es','notes']
PUBLIC_FIELDS=[k for k in FIELDS if k != 'jp']
def output_tsv(path,fields,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rows)
def extract(iso,out,metadata_only=False):
    out.mkdir(parents=True,exist_ok=True)
    with iso.open('rb') as f:
        listing=list(iso_files(f))
        _,off,size=next(v for v in listing if v[0]=='/PSP_GAME/USRDIR/DATA.DAT')
        f.seek(off); container=f.read(size)
        ent=pspfs(container)
        start_off,start_sz=ent['START.KS4']
        expanded=ykcmp(container[start_off:start_off+start_sz])
        files=dsarc(expanded)
    summary={'format_version':1,'archive':'PSP_GAME/USRDIR/DATA.DAT/START.KS4','archive_entries':len(ent),
        'start_entries':len(files),'start_decompressed_bytes':len(expanded),'start_sha256':sha(expanded),'tables':{},
        'limitations':['Chapter/speaker human names not verified; source IDs are not chapter labels.',
                       'Page/line and speaker/voice values are candidates, not engine-confirmed.',
                       'SCRIPT text is identified by two validated opcodes; other unparsed commands remain.',
                       'Encrypted DATA2.DAT and text in executables are outside this extraction.']}
    all_rows=[]; index=[]; all_records=[]; controls=collections.Counter()
    for name in MODES:
        b=files[name]; rows=[]; failures=[]; rcount=0; nonempty=0
        for i,source_id,hdr,offset,raw in records(name,b):
            rcount+=1; ss=spans(name,raw); nonempty+=bool(ss)
            # Independently check for unaccounted long Japanese runs.
            for m in LONG.finditer(raw):
                if not any(a<=m.start() and m.end()<=z for a,z,_,_ in ss):
                    failures.append({'record_index':i,'relative_offset':m.start(),'length':len(m[0])})
            rid=f'{name[:-4]}-{i:04d}'
            index.append({'record_id':rid,'source':name,'record_index':i,'source_id':source_id,
                          'offset':offset,'length':len(raw),'text_segments':len(ss),'sha256':sha(raw)})
            # The raw spans and control bytes make the original bytes reversible locally.
            if not metadata_only:
                all_records.append({'record_id':rid,'record_header_hex':hdr.hex(),'payload_offset':offset,
                    'payload_sha256':sha(raw),'payload_hex':raw.hex()})
            prev=0; page=1; line=1; speaker='';voice=''
            for j,(a,z,marker,txt) in enumerate(ss,1):
                gap=raw[prev:a]
                # Speaker-like opcode: 05 + u16 before text or voice-like opcode.
                match=re.search(rb'\x05(..)(?:\x06..)?\x01$',gap,re.S)
                if name=='TALK.DAT' and match: speaker=int.from_bytes(match[1],'little')
                match=re.search(rb'\x06(..)\x01$',gap,re.S)
                if name=='TALK.DAT' and match: voice=int.from_bytes(match[1],'little')
                following=raw[z:z+2].hex(); controls[(name,following)]+=1
                row={'id':f'{rid}-{j:03d}','source':name,'record_index':i,'source_id':source_id,
                     'context_id_raw':U16(hdr,8) if name=='TALK.DAT' else '',
                     'variant_raw':U16(hdr,2) if name=='TOWNTALK.DAT' else '',
                     'chapter':'','scene':rid,'speaker_code_candidate':speaker,'speaker':'',
                     'voice_code_candidate':voice,'page_candidate':page,'line_candidate':line,
                     'offset':offset+a,'record_offset':a,'byte_length':z-a,'marker':marker,
                     'following_control':following,'status':'layout' if not txt.strip() else 'pending',
                     'jp':txt,'es':'','notes':''}
                if raw[a:z].decode('cp932').encode('cp932')!=raw[a:z]:
                    row['notes']='Noncanonical CP932; preserve original raw bytes'
                if raw[a:z]!=b[offset+a:offset+z]: raise AssertionError('Offset mismatch')
                rows.append(row);prev=z
                if following=='0001': line+=1
                else: page+=1;line=1;voice=''
        all_rows.extend(rows)
        summary['tables'][name]={'bytes':len(b),'sha256':sha(b),'records_total':rcount,
            'records_with_text':nonempty,'records_without_text':rcount-nonempty,'segments':len(rows),
            'layout_segments':sum(r['status']=='layout' for r in rows),
            'unaccounted_long_pair_runs':len(failures),'unaccounted_run_locations':failures}
        if not metadata_only: output_tsv(out/(name[:-4]+'.tsv'),FIELDS,rows)
    assert len({r['id'] for r in all_rows})==len(all_rows)
    summary['total_records']=len(index); summary['total_segments']=len(all_rows)
    summary['total_layout_segments']=sum(r['status']=='layout' for r in all_rows)
    summary['control_histogram']={f'{name}:{ctrl}':n for (name,ctrl),n in sorted(controls.items())}
    events=list(event_index(files['EVENT.DAT']));summary['event_records']=len(events)
    ef=list(events[0]); output_tsv(out/'EVENT_INDEX.tsv',[k for k in ef if not metadata_only or k != 'title_jp'],events)
    output_tsv(out/'RECORD_INDEX.tsv',list(index[0]),index)
    output_tsv(out/'GAME_SCRIPT_INDEX.tsv',PUBLIC_FIELDS,all_rows)
    (out/'AUDIT.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if not metadata_only:
        output_tsv(out/'GAME_SCRIPT_MASTER.tsv',FIELDS,all_rows)
        with (out/'RECORDS_RAW.jsonl').open('w',encoding='utf-8') as f:
            for r in all_records: f.write(json.dumps(r,ensure_ascii=False)+'\n')
        # Readable scene-by-scene master, TSV remains source of truth for editing.
        by=collections.defaultdict(list)
        for r in all_rows: by[r['source']].append(r)
        for name,rs in by.items():
            with (out/(name[:-4]+'.md')).open('w',encoding='utf-8') as f:
                f.write('# '+name+'\n\n')
                last=None
                for r in rs:
                    if r['scene']!=last:
                        last=r['scene'];f.write(f"\n## {last} — ID {r['source_id']}\n\n")
                    f.write(f"**{r['id']}** · offset {r['offset']} · página candidata {r['page_candidate']}\n\n{r['jp']}\n\nES: \n\n")
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('iso',type=pathlib.Path);p.add_argument('-o','--out',type=pathlib.Path,default=pathlib.Path('local_game_script'))
    p.add_argument('--metadata-only',action='store_true',help='No source text or raw game bytes in output')
    a=p.parse_args(); result=extract(a.iso,a.out,a.metadata_only)
    print(json.dumps({k:v for k,v in result.items() if k not in ('tables','control_histogram')},indent=2))
if __name__=='__main__':main()
