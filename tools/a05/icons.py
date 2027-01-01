from graphic_labels import *
from collections import Counter
def main():
 n='ICON';b=(B/'original'/f'{n}.IMY').read_bytes();a,p=unpack(b);old=a.copy();allowed=np.zeros(a.shape,bool);audit=[]
 # Original 32x12 upper badge outlines and 16x14 lower badge outlines remain intact.
 large=[(0,104,'HP','PV'),(34,104,'SP','PE'),(68,104,'ATK','ATQ'),(34,116,'SPD','VEL')]
 small=[(144,193,'HP','PV'),(160,193,'SP','PE'),(176,193,'ATK','ATQ'),(240,193,'TEC','TÉC')]
 for k,(x,y,src,es) in enumerate(large+small):
  wide=k<len(large)
  if wide:
   # Interior: replace lettering only, not bevel or underline. Preserve surrounding texture.
   bb=(x+4,y+2,x+28,y+9)
  else:
   bb=(x+1,y+3,x+15,y+11)
  l,t,r,z=bb;rg=a[t:z,l:r];w,h=r-l,z-t;allowed[t:z,l:r]=True
  if wide:
   # Retouch text pixels using the original dominant interior shade for their row.
   for ri in range(h):
    row=rg[ri];clean=[v for v in row if v in (3,4,7,8)]
    base=Counter(clean).most_common(1)[0][0] if clean else 3
    row[(row==15)|(row==2)|(row==5)|(row==6)]=base
  else:rg[:]=1
  # Stronger white type and one-pixel index shadow; high-res text source saved.
  m=mask(es,w-2,h-2,'block')
  full=Image.new('L',(w*S,h*S));full.paste(m,(S,S))
  high=Image.new('RGBA',full.size)
  if wide:
   thick=Image.fromarray(maximum_filter(np.asarray(full),size=2*S+1))
   alpha_layer(high,thick,p[2])
  alpha_layer(high,full,p[15]);high.save(B/'hq'/f'ICON_{k:02d}.png')
  lo=high.resize((w,h),Image.Resampling.LANCZOS);larr=np.array(lo)
  if wide:rg[(larr[:,:,3]>=90)&(larr[:,:,0]<225)]=2
  rg[(larr[:,:,3]>=105)&(larr[:,:,0]>=225)]=15
  audit.append(dict(atlas=n,source=src,es=es,span=list(bb),master=f'hq/ICON_{k:02d}.png'))
 assert np.array_equal(a[~allowed],old[~allowed])
 out=compress(b,a);(B/'native'/'ICON.IMY').write_bytes(out);image(a,p).save(B/'preview'/'ICON.png')
 print(n,len(audit),len(b),len(out))
 olda=json.loads((B/'GRAPHICS_MASTER_A05.json').read_text());(B/'GRAPHICS_MASTER_A05.json').write_text(json.dumps(olda+audit,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
