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
  offset=font.metrics.get(c,{}).get('y_offset_native_px',0) if idx>=128 else 0
  bits=[[(x,y) for x in range(14) if 0<=y-offset<16 and g.getpixel((x,y-offset))] for y in range(-2,16)]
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
 emit(i(9,0,12,0x82));branch(4,11,12,'next_fullwidth')
 emit(i(9,0,12,0xf6));branch(5,11,12,'done')
 emit(i(0x24,15,11,1),i(9,11,11,64))
 branch(4,0,0,'pair')
 label('next_fullwidth')
 emit(i(0x24,15,11,1),i(9,11,12,-0x60),i(0x0b,12,12,26))
 branch(5,12,0,'next_upper')
 emit(i(9,11,12,-0x81),i(0x0b,12,12,26));branch(4,12,0,'done')
 emit(i(9,11,11,-0x20));branch(4,0,0,'pair')
 label('next_upper');emit(i(9,11,11,-0x1f))
 label('pair')
 emit(i(0x0b,10,12,160));branch(4,12,0,'done')
 emit(i(0x0b,11,12,160));branch(4,12,0,'done')
 # row*40 + next//4, extract 2-bit adjustment
 emit(r(0,10,12,5,0),r(0,10,13,3,0),r(12,13,12,0,0x21),r(0,11,13,2,2),r(12,13,12,0,0x21))
 data_address_pos=len(code);emit(0,0)
 emit(r(12,13,12,0,0x21),i(0x24,12,12,0),i(0xc,11,11,3),r(0,11,11,1,0),r(11,12,12,0,6),i(0xc,12,12,3),r(16,12,16,0,0x23))
 label('done');emit(r(4,5,0,0,0x1a),j(0x0890dfe4),0)
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Append a complete-character writer. 0x3848 now counts bytes, not 2-byte units.
 writer=hook+len(code)*4
 labels={};fix=[]
 emit(i(0xc,6,6,0xff),i(9,0,8,0x41))
 branch(4,6,8,'substitution')
 # t0 = cursor already advanced past first byte; t1 = number of bytes in codepoint.
 emit(i(0x23,16,8,0),i(9,0,9,1),i(0x0b,6,10,0x81))
 branch(5,10,0,'write')
 emit(i(0x0b,6,10,0xa0))
 branch(5,10,0,'lead')
 emit(i(0x0b,6,10,0xe0))
 branch(5,10,0,'write')
 emit(i(0x0b,6,10,0xfd))
 branch(4,10,0,'write')
 label('lead')
 emit(i(0x24,8,11,0))
 branch(4,11,0,'badlead')
 emit(i(9,8,8,1),i(0x2b,16,8,0),i(9,0,9,2))
 branch(4,0,0,'write')
 label('badlead');emit(i(9,0,6,0x3f))
 label('write')
 # Calculate 56-byte line address and byte cursor; never write outside the line.
 emit(i(0x21,21,10,0x384a),i(0x21,21,12,0x3848),r(0,10,13,6,0),r(0,10,14,3,0),r(13,14,13,0,0x23),r(13,21,13,0,0x21),r(13,12,13,0,0x21),r(12,9,14,0,0x21),i(0x0b,14,15,56))
 branch(4,15,0,'finish')
 emit(i(0x28,13,6,0x3858),i(9,0,15,2))
 branch(5,9,15,'terminate')
 emit(i(0x28,13,11,0x3859))
 label('terminate')
 emit(r(13,9,13,0,0x21),i(0x28,13,0,0x3858),i(0x29,21,14,0x3848))
 label('finish');emit(j(0x0889a27c),0)
 label('substitution')
 # Original A<n> control: keep native lookup, change original offset/count to bytes.
 emit(i(0x23,16,4,0),i(9,4,5,1),j(0x0889a1fc),0)
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Additional proportional renderer and its measurement route share one exact
 # Latin advance function. Fixed cells retain original widths to preserve the
 # dimensions of grids (including CJK/input selection).
 adv_hook=hook+len(code)*4
 labels={};fix=[];refs=[]
 # t0 current code, t1 pointer to next; return t2 advance, or zero for non-Latin.
 emit(i(0x0b,8,11,0x7f));branch(5,11,0,'current')
 emit(r(0,8,11,8,2),i(9,0,12,0xf6));branch(5,11,12,'unsupported')
 emit(i(0xc,8,8,0xff),i(9,8,8,64))
 label('current')
 emit(i(0x0b,8,11,160));branch(4,11,0,'unsupported')
 x=len(code);refs.append((x,'widths',13));emit(0,0)
 emit(r(13,8,13,0,0x21),i(0x24,13,10,0))
 branch(4,10,0,'return')
 emit(i(0x24,9,11,0),i(0x0b,11,12,0x7f));branch(5,12,0,'next')
 emit(i(9,0,12,0x82));branch(4,11,12,'fw_next')
 emit(i(9,0,12,0xf6));branch(5,11,12,'return')
 emit(i(0x24,9,11,1),i(9,11,11,64));branch(4,0,0,'next')
 label('fw_next')
 emit(i(0x24,9,11,1),i(9,11,12,-0x60),i(0x0b,12,12,26));branch(5,12,0,'fw_upper')
 emit(i(9,11,12,-0x81),i(0x0b,12,12,26));branch(4,12,0,'return')
 emit(i(9,11,11,-0x20));branch(4,0,0,'next')
 label('fw_upper');emit(i(9,11,11,-0x1f))
 label('next')
 emit(i(0x0b,11,12,160));branch(4,12,0,'return')
 emit(r(0,8,12,5,0),r(0,8,13,3,0),r(12,13,12,0,0x21),r(0,11,13,2,2),r(12,13,12,0,0x21))
 x=len(code);refs.append((x,'pairs',13));emit(0,0)
 emit(r(12,13,12,0,0x21),i(0x24,12,12,0),i(0xc,11,11,3),r(0,11,11,1,0),r(11,12,12,0,6),i(0xc,12,12,3),r(10,12,10,0,0x23))
 label('return');emit(r(31,0,0,0,8),0)
 label('unsupported');emit(r(31,0,0,0,8),i(9,0,10,0))
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Float operations COP1: fmt=S=16 fadd=0, fmul=2, fdiv=3; CVT.S.W fmt=W=20.
 def cop(fn,fd,fs,ft=0,fmt=16):return (0x11<<26)|(fmt<<21)|(ft<<16)|(fs<<11)|(fd<<6)|fn
 def mtc(rt,fs):return (0x11<<26)|(4<<21)|(rt<<16)|(fs<<11)
 def jal(va):return j(va)|0x04000000
 # Renderer: nominal advance in f13, current X in f12; proportional font scale = point size/14.
 render_hook=hook+len(code)*4
 emit(i(0x25,29,8,0x10),jal(adv_hook),i(0x23,29,9,0))
 labels={};fix=[];branch(4,10,0,'render_native')
 emit(mtc(10,13),cop(0x20,13,13,fmt=20),i(0x31,16,0,0x20),cop(3,0,0,20),cop(2,13,13,0))
 label('render_native');emit(cop(0,12,13,12),i(0x39,16,12,8),j(0x08828610),0)
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Measurement: same advance and scale; preserve next-byte a0 and f24 accumulator.
 measure_hook=hook+len(code)*4
 emit(i(0x25,29,8,0x20),jal(adv_hook),i(0x23,29,9,0x10))
 labels={};fix=[];branch(4,10,0,'measure_native')
 emit(mtc(10,12),cop(0x20,12,12,fmt=20),i(0x31,16,0,0x20),cop(3,0,0,26),cop(2,12,12,0))
 branch(4,0,0,'measure_sum')
 label('measure_native');emit(cop(0,12,12,28))
 label('measure_sum');emit(cop(0,24,12,24),j(0x08829024),0)
 for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Normalize full-width Latin before lookup, without rewriting source text.
 def normalize_at(stack_offset,return_addr):
  addr=hook+len(code)*4
  labels.clear();fix.clear()
  emit(i(0xd,0,9,0x8260),r(4,9,10,0,0x23),i(0x0b,10,10,26));branch(5,10,0,'upper')
  emit(i(0xd,0,9,0x8281),r(4,9,10,0,0x23),i(0x0b,10,10,26));branch(4,10,0,'store')
  emit(i(0xd,0,9,0x8220),r(4,9,4,0,0x23));branch(4,0,0,'store')
  label('upper');emit(i(0xd,0,9,0x821f),r(4,9,4,0,0x23))
  label('store');emit(i(0x29,29,4,stack_offset),r(5,0,4,0,0x21),j(return_addr),0)
  for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
  return addr
 normalize_generic=normalize_at(0x2c,0x0890dfb0)
 normalize_render=normalize_at(0x10,0x088283e0)
 normalize_measure=normalize_at(0x20,0x08828fb8)
 # Preserve the native capital body exactly. Seven accent aliases have the
 # atlas body shifted down 2 native rows, and their draw origin is raised by
 # the corresponding scaled amount. No modification to the logical cursor.
 def cap_guard(slot,dst):
  emit(i(0x25,29,8,slot),i(0xd,0,9,0xf649),r(8,9,8,0,0x23),i(0x0b,8,8,7))
  branch(4,8,0,dst)
 def resolve():
  for loc,op,rs,rt,dst in fix:code[loc]=i(op,rs,rt,labels[dst]-loc-1)
 # Main generic renderer: actual Y is twice the logical coordinate, and
 # the destination height = 2*trunc(7*f22). Round 1/8 of logical height.
 y_generic=hook+len(code)*4;labels={};fix=[]
 emit(i(0x2b,4,17,4),r(19,0,10,0,0x21))
 cap_guard(0x2c,'generic_store')
 emit(i(0xf,0,9,0x40e0),mtc(9,0),cop(2,0,0,22),cop(0x0d,0,0),(0x11<<26)|(8<<16),mtc(8,0),cop(0x20,0,0,fmt=20))
 # 0.125 * integer glyph height + 0.5, truncated.
 emit(i(0xf,0,9,0x3e00),mtc(9,1),cop(2,0,0,1),i(0xf,0,9,0x3f00),mtc(9,1),cop(0,0,0,1),cop(0x0d,0,0),(0x11<<26)|(8<<16),r(19,8,10,0,0x23))
 label('generic_store');emit(i(0x2b,4,10,0xc),j(0x0890e020),0);resolve()
 # Proportional glyph vertex Y, full 16-row texture scaled to object height.
 y_prop=hook+len(code)*4;labels={};fix=[]
 emit(i(0x39,6,12,0x54));cap_guard(0x10,'prop_store')
 emit(i(0x31,16,0,0x20),i(0xf,0,9,0x3e00),mtc(9,1),cop(2,0,0,1),cop(1,14,14,0))
 label('prop_store');emit(i(0x39,6,14,0x5c),j(0x088285f8),0);resolve()
 # Fixed-cell renderer: adjust Y only, preserve original fixed horizontal advance.
 y_fixed=hook+len(code)*4;labels={};fix=[]
 emit(i(0x39,6,14,0x68),i(0x39,6,12,0x54));cap_guard(0x10,'fixed_store')
 emit(i(0x31,17,0,0x20),i(0xf,0,9,0x3e00),mtc(9,1),cop(2,0,0,1),cop(1,15,15,0))
 label('fixed_store');emit(j(0x088289bc),0);resolve()
 da=hook+len(code)*4
 widths=bytearray(160)
 pm=json.loads((B/'PAIR_METRICS.json').read_text())
 for ch,k in pm['index'].items():widths[k]=pm['widths'][ch]
 widths[65]=pm['widths']['A'];widths[64]=pm['widths']['@']
 for pos,kind,reg in refs:
  addr=da+(len(tab) if kind=='widths' else 0)
  code[pos]=i(0xf,0,reg,addr>>16);code[pos+1]=i(0xd,reg,reg,addr&65535)
 code[data_address_pos]=i(0xf,0,13,da>>16);code[data_address_pos+1]=i(0xd,13,13,da&65535)
 payload=pack(code)+tab+widths
 b.extend(bytes(off-len(b)));b.extend(payload)
 struct.pack_into('<H',b,44,4);assert not any(b[phoff+pes*num:phoff+pes*(num+1)])
 struct.pack_into('<8I',b,phoff+pes*num,1,off,va,va,len(payload),len(payload),5,4)
 def patch(addr,old,new):
  pos=addr-BASE+0xc0;assert b[pos:pos+len(old)]==old
  b[pos:pos+len(new)]=new
 patch(0x0890dfdc,bytes.fromhex('240005341a008500'),pack([j(hook),i(0x0d,0,5,36)]))
 # Writer branch, original newline offset, and dynamic substitution byte count.
 patch(0x0889a1f4,pack([i(0x23,16,4,0), i(9,4,5,1)]),pack([j(writer),0]))
 patch(0x0889a1b4,pack([r(5,5,5,0,0x21)]),pack([0]))
 patch(0x0889a21c,pack([r(16,16,7,0,0x21)]),pack([r(16,0,7,0,0x21)]))
 patch(0x0889a258,pack([r(0,2,4,1,2)]),pack([r(2,0,4,0,0x21)]))
 for va,dst,slot in ((0x0890dfa8,normalize_generic,0x2c),(0x088283d8,normalize_render,0x10),(0x08828fb0,normalize_measure,0x20)):
  patch(va,pack([i(0x29,29,4,slot),r(5,0,4,0,0x25)]),pack([j(dst),0]))
 # Proportional renderer AND its matching measuring routine.
 patch(0x08828608,pack([cop(0,12,13,12),i(0x39,16,12,8)]),pack([j(render_hook),0]))
 patch(0x0882901c,pack([cop(0,12,12,28),cop(0,24,12,24)]),pack([j(measure_hook),0]))
 patch(0x0890e018,pack([i(0x2b,4,17,4),i(0x2b,4,19,0xc)]),pack([j(y_generic),0]))
 patch(0x088285f0,pack([i(0x39,6,12,0x54),i(0x39,6,14,0x5c)]),pack([j(y_prop),0]))
 patch(0x088289b4,pack([i(0x39,6,14,0x68),i(0x39,6,12,0x54)]),pack([j(y_fixed),0]))
 # Menu text and optional frame rate modifications are applied after generating the ELF.
 patch(0x0890d590,bytes.fromhex('07003126'),pack([i(9,17,17,3)]))
 (B/'EBOOT_ES.elf').write_bytes(b);print('hook',hex(hook),'ELF',len(b),'extra',len(payload))
 return bytes(b)
if __name__=='__main__':make()
