"""Prefer patched UMD entries while preserving original installation data and all other cache entries."""
from pathlib import Path
import struct
B=Path(__file__).resolve().parent;W=B.parent
BASE=0x08804000
def change_elf(b):
 b=bytearray(b);phoff=struct.unpack_from('<I',b,28)[0];ph=struct.unpack_from('<8I',b,phoff+3*32);assert ph[0]==1
 off,relative,sz=ph[1],ph[2],ph[4];assert off+sz==len(b)
 va=BASE+relative+sz
 w=[];labels={};fix=[]
 def emit(*x):w.extend(x)
 def I(op,rs,rt,n):return (op<<26)|(rs<<21)|(rt<<16)|(n&65535)
 def R(rs,rt,rd,sa,fn):return (rs<<21)|(rt<<16)|(rd<<11)|(sa<<6)|fn
 def li(rt,n):emit(I(15,0,rt,n>>16),I(13,rt,rt,n))
 def lab(name):labels[name]=len(w)
 def br(op,rs,rt,name):fix.append((len(w),op,rs,rt,name));emit(0,0)
 # s4 points to allocated DATA2 TOC (32 bytes/entry); s3 is exact read size.
 # Filter by full names, avoiding modifications if shorter/longer records differ.
 # Never change the encrypted file, the cache offsets, or the remaining names.
 emit(I(35,20,8,0),R(0,19,9,5,2))
 lab('loop');br(4,9,0,'done');emit(I(35,8,10,0))
 li(11,int.from_bytes(b'STAR','little'));br(5,10,11,'cg')
 emit(I(35,8,10,4));li(11,int.from_bytes(b'T.KS','little'));br(5,10,11,'next')
 emit(I(35,8,10,8));li(11,int.from_bytes(b'4\0\0\0','little'));br(4,10,11,'mark');br(4,0,0,'next')
 lab('cg');li(11,int.from_bytes(b'CGMO','little'));br(5,10,11,'next')
 emit(I(35,8,10,4));li(11,int.from_bytes(b'DE1_','little'));br(4,10,11,'cg_suffix');li(11,int.from_bytes(b'DE2_','little'));br(5,10,11,'next')
 lab('cg_suffix');emit(I(35,8,10,8));li(11,int.from_bytes(b'01.I','little'));br(5,10,11,'next')
 emit(I(35,8,10,12));li(11,int.from_bytes(b'MY\0\0','little'));br(5,10,11,'next')
 lab('mark');emit(I(9,0,10,0x7e),I(40,8,10,0))
 lab('next');emit(I(9,8,8,32),I(9,9,9,-1));br(4,0,0,'loop')
 lab('done')
 # Restore both overwritten instructions without changing a0.
 emit(I(15,0,5,1),I(43,21,4,0xEE4),0x08000000|((0x08813ba4>>2)&0x3ffffff),0)
 for i,op,rs,rt,t in fix:w[i]=I(op,rs,rt,labels[t]-i-1)
 code=struct.pack('<'+'I'*len(w),*w)
 p=0x08813b9c-BASE+0xc0
 assert b[p:p+8]==struct.pack('<II',I(15,0,5,1),I(43,21,4,0xEE4))
 struct.pack_into('<II',b,p,0x08000000|((va>>2)&0x3ffffff),0)
 b.extend(code);struct.pack_into('<II',b,phoff+3*32+16,sz+len(code),sz+len(code))
 # Correct messages handled by the PSP system renderer, which cannot display custom F6 glyphs.
 for p,n,t in [(1577360,32,'Copia de datos cancelada.'),(1609256,76,'No se pudieron cargar los datos.\nSe usara el disco.'),(1609332,64,'Datos de juego detectados.\nDatos instalados en uso.')]:
  s=t.encode('ascii')+b'\0';assert len(s)<=n;b[p:p+n]=s.ljust(n,b'\0')
 # The skill menu builds the weapon prefix with immediate MIPS instructions.
 for addr,old,new in [(0x0883d50c,0x3c04ed8b,0x3c04616d),(0x0883d514,0x24849095,0x24847241),(0x0883d518,0x34054681,0x3405203a)]:
  p=addr-BASE+0xc0;assert struct.unpack_from('<I',b,p)[0]==old
  struct.pack_into('<I',b,p,new)
 return b
if __name__=='__main__':
 b=(W/'v7/EBOOT_A04.elf').read_bytes();out=change_elf(b);print('hook bytes',len(out)-len(b));(B/'EBOOT_A06.elf').write_bytes(out)
