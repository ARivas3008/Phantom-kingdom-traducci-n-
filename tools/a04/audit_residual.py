"""Scan CP932 NUL-terminated strings (including mixed ASCII/Spanish aliases)."""
from pathlib import Path
import re, json, sys
b=Path(sys.argv[1]).read_bytes()
rx=re.compile(rb'(?<=\x00)((?:[\x20-\x7e]|[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]){1,})\x00')
known_kana={0x184030,0x1be270,0x1be326,0x1c3580,0x1c3636}
known_binary={0x197da6}
rows=[]
for off,size in ((0x180a00,0xe9c8),(0x18f400,0x4fbc7)):
 for m in rx.finditer(b[off:off+size]):
  try:t=m[1].decode('cp932')
  except UnicodeDecodeError:continue
  kana=len(re.findall('[ぁ-ゖァ-ヺ]',t)); kanji=len(re.findall('[一-龯]',t))
  if kana+kanji<2:continue
  p=off+m.start(1)
  status='kana_input_table' if p in known_kana else 'nontext_binary' if p in known_binary else 'unresolved'
  rows.append({'offset':hex(p),'byte_length':len(m[1]),'status':status})
print(json.dumps({'sections':[[hex(o),hex(n)] for o,n in ((0x180a00,0xe9c8),(0x18f400,0x4fbc7))],'matches':rows,'unresolved':sum(r['status']=='unresolved' for r in rows),'limitations':'NUL-bounded printable CP932; excludes one-character candidates and other encodings, graphics and encrypted cache. No claim of total runtime coverage.'},indent=2))
