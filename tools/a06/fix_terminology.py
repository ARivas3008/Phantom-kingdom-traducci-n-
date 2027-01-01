from pathlib import Path
import sys,json
import numpy as np
B=Path(__file__).resolve().parent;W=B.parent
sys.path.insert(0,str(W/'v8'));from graphic_labels import render,unpack,compress,image
orig=(W/'v8/original/NUMBER_2.IMY').read_bytes();old=(W/'v8/native/NUMBER_2.IMY').read_bytes()
a,p=unpack(orig);b,q=unpack(old);assert (p==q).all()
rect=(112,80,164,89);x,y,z,t=rect
hi,bb=render('NUMBER_2','CONFINE','CONFINAR','thin',a[y:t,x:z],p,8)
b[y:t,x:z]=a[y:t,x:z];out=compress(old,b)
(B/'native/NUMBER_2.IMY').write_bytes(out);image(b,p).save(B/'preview/NUMBER_2.png')
hi.save(B/'hq/NUMBER_2_CONFINAR.png')
m=B/'GRAPHICS_MASTER_A06.json';r=json.loads(m.read_text());r=[i for i in r if i['asset']!='NUMBER_2'];r.append({'asset':'NUMBER_2','source':'CONFINE','es':'CONFINAR','rect':list(rect),'master':'hq/NUMBER_2_CONFINAR.png'});m.write_text(json.dumps(r,indent=2,ensure_ascii=False))
print(len(old),len(out))
