from pathlib import Path
import struct,json,math
B=Path(__file__).resolve().parent
BASE=0x08804000
def i(op,rs,rt,imm):return (op<<26)|(rs<<21)|(rt<<16)|(imm&65535)
def r(rs,rt,rd,sa,fn):return (rs<<21)|(rt<<16)|(rd<<11)|(sa<<6)|fn
def j(va):return 0x08000000|((va>>2)&0x3ffffff)
def pack(words):return struct.pack('<'+'I'*len(words),*words)
def build_pair():
 import font
 src=json.loads((B.parent/'fontkit/FONTB_METRICAS.json').read_text());classes={r['char']:r['kerning_class'] for r in src['rows']};mat=src['kerning']['matrix_74x32_packed']
 aliases={v:c for c,v in font.mapping.items()};chars={i:chr(i) for i in range(32,127)};chars.update({128+(v&255)-64:c for v,c in aliases.items()})
 glyphs={}
 for idx,c in chars.items():
  gidx=font.index[ord(c)] if ord(c) in font.index else len(font.raw)-len(aliases)+list(aliases.values()).index(c)
  if idx>=128:gidx=len(font.raw)-len(aliases)+list(aliases.values()).index(c)
  g=font.get(gidx);_,left,w=font.raw[gidx];adv=left+w+1 if c!=' ' else 3
  bits=[[(x,y) for x in range(14) if g.getpixel((x,y))] for y in range(16)]
  glyphs[idx]=(c,adv,bits)
 n=160;stride=n//4;tab=bytearray(n*stride);nonzero=0;maxk=0
 for a,(ca,adv,ga) in glyphs.items():
  for b,(cb,_,gb) in glyphs.items():
   if ca==' ' or cb==' ':continue
   x,y=classes.get(ca,0),classes.get(cb,0)
   k=(mat[x*32+y//4]>>(2*(y%4)))&3
   # Retain donor pair class adjustment when native pixels permit at least one free column.
   cap=3
   for u,v in zip(ga,gb):
    if u and v:cap=min(cap,adv+min(q[0] for q in v)-max(q[0] for q in u)-2)
   k=max(0,min(k,cap))
   tab[a*stride+b//4]|=k<<(2*(b%4));nonzero+=bool(k);maxk=max(maxk,k)
 out={'widths':{c:adv for c,adv,_ in glyphs.values()},'index':{c:k for k,c in chars.items()},'pairs_nonzero':nonzero,'matrix_rows':n,'matrix_stride':stride,'matrix_max_adjustment':maxk,'method':'A09AZ class matrix, clamped by native glyph pixel collision test; packed runtime 2-bit pairs'}
 (B/'PAIR_METRICS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(B/'PAIR_MATRIX.bin').write_bytes(tab)
 print('optical pairs',nonzero,'max',maxk)
 return tab
def make():
 tab=build_pair()
 b=bytearray((B.parent/'EBOOT.decrypted.elf').read_bytes())
 phoff=struct.unpack_from('<I',b,28)[0];pes,num=struct.unpack_from('<HH',b,42);assert (phoff,pes,num)==(52,32,3)
 ph=[struct.unpack_from('<8I',b,phoff+pes*k) for k in range(num)]
 va=(max(p[2]+p[5] for p in ph if p[0]==1)+0xff)&~0xff;hook=BASE+va
 off=(len(b)+3)&~3
 code=[];labels={};fix=[]
 def emit(*w):code.extend(w)
 def label(s):labels[s]=len(code)
 def branch(op,rs,rt,dst):fix.append((len(code),op,rs,rt,dst));emit(0,0)
 # Current code -> ASCII or F6 direct pair index; other Japanese codes keep original behavior.
 emit(i(0x25,29,10,0x2c),i(0x0b,10,11,0x7f));branch(5,11,0,'adjust')
 emit(r(0,10,11,8,2),i(9,0,12,0xf6));branch(5,11,12,'done')
 emit(i(0xc,10,10,0xff),i(9,10,10,64)) # F640 => index 128
 label('adjust')
 # calculate native proportional advance and retain current pair index t2
 emit(i(0x23,3,11,0x18),r(0,4,12,2,0),r(11,12,11,0,0x21),i(0x24,11,12,7),i(0x24,11,11,6),r(11,12,16,0,0x21),i(9,16,16,1))
 # Next char is at the advanced stream pointer; handle ASCII and F6 aliases only.
 emit(i(0x23,29,15,0x34),i(0x24,15,11,0),i(0x0b,11,12,0x7f));branch(5,12,0,'pair')
 emit(i(9,0,12,0xf6));branch(5,11,12,'done')
 emit(i(0x24,15,11,1),i(9,11,11,64))
 label('pair')
 emit(i(0x0b,10,12,160));branch(4,12,0,'done')
 emit(i(0x0b,11,12,160));branch(4,12,0,'done')
 # row*40 + next//4, extract 2-bit adjustment
 emit(r(0,10,12,5,0),r(0,10,13,3,0),r(12,13,12,0,0x21),r(0,11,13,2,2),r(12,13,12,0,0x21))
 data_address_pos=len(code);emit(0,0)
 emit(r(12,13,12,0,0x21),i(0x24,12,12,0),i(0xc,11,11,3),r(0,11,11,1,0),r(11,12,12,0,6),i(0xc,12,12,3),r(16,12,16,0,0x23))
 label('done');emit(r(4,5,0,0,0x1a),j(0x0890dfe4),0)
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 da=hook+len(code)*4;code[data_address_pos]=i(0xf,0,13,da>>16);code[data_address_pos+1]=i(0xd,13,13,da&65535)
 payload=pack(code)+tab
 b.extend(bytes(off-len(b)));b.extend(payload)
 struct.pack_into('<H',b,44,4);assert not any(b[phoff+pes*num:phoff+pes*(num+1)])
 struct.pack_into('<8I',b,phoff+pes*num,1,off,va,va,len(payload),len(payload),5,4)
 def patch(addr,old,new):
  pos=addr-BASE+0xc0;assert b[pos:pos+len(old)]==old
  b[pos:pos+len(new)]=new
 patch(0x0890dfdc,bytes.fromhex('240005341a008500'),pack([j(hook),i(0x0d,0,5,36)]))
 patch(0x0890d590,bytes.fromhex('07003126'),pack([i(9,17,17,3)]))
 (B/'EBOOT_ES.elf').write_bytes(b);print('hook',hex(hook),'ELF',len(b),'extra',len(payload))
 return bytes(b)
if __name__=='__main__':make()
