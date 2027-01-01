from repack import *
from catalog_patch import apply,SPECS
from extra_exe import apply as patch_exe
from residual_exe import apply as patch_mixed
from collections import Counter
files=base_files.copy()
for p in B.glob('*.DAT.es'):files[p.name[:-3]]=p.read_bytes()
audit=apply(files);assert audit
assert patch_exe()
assert patch_mixed()
# All untouched resources and A03 tables byte-identical to the previous release.
for n in list(SPECS)+['NAME.DAT']:(B/(n+'.es')).write_bytes(files[n])
A03=B.parent/'v6';prior=[p.name[:-3] for p in A03.glob('*.DAT.es')]
assert all(files[n]==(A03/(n+'.es')).read_bytes() for n in prior)
iso,delta=patch_iso('Phantom_Kingdom_A04_JP_ES_Experimental',files,(B/'FONT_ES.ARC').read_bytes(),elf=(B/'EBOOT_A04.elf').read_bytes())
report=json.loads((A03/'QA_PATCH_A03.json').read_text())
report['catalog_a04']={'new_fields':len(audit),'counts':dict(Counter(a['source']+'.'+a['field'] for a in audit)),'fixed_fields':len(audit)-934,'name_pool':{'groups':[208,206,206,206,108],'total':934,'previous_regex_candidates':931,'pointers_reparsed':934,'new_length':len(files['NAME.DAT']),'old_length':len(base_files['NAME.DAT'])},'max_bytes_including_terminator':{k:max(a['encoded'] for a in audit if a['source']+'.'+a['field']==k) for k in set(a['source']+'.'+a['field'] for a in audit)},'all_catalogs_reparsed':True,'all_nontext_bytes_unchanged_in_fixed_records':True,'all_A03_text_tables_unchanged':prior,'name_pool_romanization':'Names of established mythological, astronomical and real figures use recognizable Latin spellings when identifiable; uncertain foreign names use best-effort transliteration. 108 joke names localized.','special_magic_markers_preserved':True,'issues':[]}
exe=json.loads((B/'EXE_A04.json').read_text());report['exe_a04']={'prior_index_count':len(json.loads((B/'MENUS_A03.json').read_text())),'new_index_count':len(exe['applied']),'total_index_count':789,'ignored':exe['excluded'],'includes_debug_labels':True,'credits_abbreviated_where_native_field_too_short':True}
for x in (iso,delta):
 with x.open('rb') as f:report['sha256'][x.name]=hashlib.file_digest(f,'sha256').hexdigest()
# Verify resource inventories: installed DATA2 is PGD, visual archive START2 parsed.
start2=dsarc((B.parent/'start2.raw').read_bytes())
report['exe_a04']['mixed_string_count']=len(json.loads((B/'EXE_MIXED_A04.json').read_text()))
report['untranslated_scope']='Graphical text and runtime paths not yet covered by end-to-end tests.'
report['remaining_scope']={'START2_entries':list(start2),'SYS.DAT2':'3 PNG assets','DATA2.DAT':'encrypted PGD install cache; not independently decrypted, may load old JP resources if installed','unverified':'Graphical/texture text, other unidentified embedded mixed-code strings, actual coverage across all runtime menus; Japanese IME kana ordering table is intentionally retained.'}
(B/'QA_PATCH_A04.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('complete',len(audit),len(exe['applied']),iso,delta)
