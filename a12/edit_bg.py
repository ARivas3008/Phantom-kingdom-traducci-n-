from pathlib import Path
import sys, numpy as np, json
from scipy.ndimage import binary_dilation,distance_transform_edt,convolve,gaussian_filter
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
sys.path[:0]=['work/game_script_v2/tools','work/v12']
from extract_game_script import iso_files,pspfs
from bg_mpb import decode_mpb,encode_mpb
B=Path('work/v12');S=8;F=Path('/usr/share/fonts/opentype/urw-base35')
texts={
20:['Próximo episodio'],
30:['No has cambiado nada.','Sigues siendo el mismo de aquellos tiempos...'],
31:['...Zetta.','¿No me amas?'],
32:['Entonces, a cambio...','¿Me concederías una cosa...?'],
33:['Oye, mi querido Zetta...','¿Morirías conmigo?'],
34:['A ti tampoco te queda mucho tiempo, por la maldición del Mediador.','Muramos juntos y permanezcamos unidos para siempre...'],
35:['Je, je...','Hasta el final te niegas a contestarme...'],
172:['«Papá, rey supremo» está pensado','para quienes ya han superado','la historia principal.','No incluye tutorial y la trama da por hecho','que ya la has completado.','Si aún no la has jugado, te recomendamos','terminarla antes de empezar este episodio.'],
173:['Capítulo 1','El Rey Demonio del Libro','y el Gran Rey Demonio'],
174:['Capítulo 2','El Rey Demonio receloso','y la hija sospechosa'],
175:['Capítulo 3','El Rey Demonio que se acerca','y las intrigas de la hija'],
176:['Capítulo final','El Rey Demonio en combate','y el desenlace de todo']}
def textlayer(lines,wh,cx,cy,width,cap,step,font,colors,stroke=0,shadow=0,align='center'):
 w,h=wh
 fsize=round(cap*S/.70);f=ImageFont.truetype(str(F/font),fsize)
 # one common cap height, and one shared horizontal scaling factor per group
 boxes=[f.getbbox(x) for x in lines];ww=max(f.getlength(x) for x in lines);sx=min(1,width*S/ww)
 layer=Image.new('RGBA',(w*S,h*S));d=ImageDraw.Draw(layer)
 # fixed baseline; preserve ascenders/descenders instead of scaling individual words
 baseline0=round((cy-(len(lines)-1)*step/2+cap*.35)*S)
 for i,(line,bb) in enumerate(zip(lines,boxes)):
  pad=round((stroke+shadow+3)*S);mw=round(f.getlength(line))+2*pad;mh=round(cap*2.4*S)+2*pad
  l=Image.new('RGBA',(mw,mh));ld=ImageDraw.Draw(l);bl=pad+round(cap*1.25*S)
  if shadow:ld.text((pad+round(shadow*S),bl+round(shadow*S)),line,font=f,anchor='ls',fill=colors[2],stroke_width=round(stroke*S),stroke_fill=colors[2])
  ld.text((pad,bl),line,font=f,anchor='ls',fill=colors[0],stroke_width=round(stroke*S),stroke_fill=colors[1])
  if sx<1:l=l.resize((round(mw*sx),mh),Image.Resampling.LANCZOS)
  x=round(cx*S-l.width/2) if align=='center' else round(cx*S-pad*sx)
  layer.alpha_composite(l,(x,baseline0+round(i*step*S)-bl))
 return layer
def erase(rgb,roi,mask_select,dil):
 x,y,z,t=roi;crop=rgb[y:t,x:z];mask=mask_select(crop).astype(np.uint8)*255
 Y,X=np.ogrid[-dil:dil+1,-dil:dil+1]
 mask=binary_dilation(mask>0,structure=(X*X+Y*Y<=dil*dil))
 nearest=distance_transform_edt(mask,return_distances=False,return_indices=True)
 fixed=crop[tuple(nearest)].astype(float)
 kernel=np.array([[0,1,0],[1,0,1],[0,1,0]],float)/4
 for _ in range(100):
  for k in range(3):
   v=convolve(fixed[:,:,k],kernel,mode='nearest');fixed[:,:,k][mask]=v[mask]
 fixed=np.rint(fixed).clip(0,255).astype(np.uint8)
 out=rgb.copy();out[y:t,x:z]=fixed
 whole=np.zeros(rgb.shape[:2],bool);whole[y:t,x:z]=mask>0
 return out,whole
def erase_rows(rgb,roi,spans,source_mask=None):
 # Rebuild underlying gradients using clean rows above/below, feather around
 # actual letter/shadow support. No flat-colored rectangular fills.
 x,y,z,t=roi;out=rgb.copy().astype(float);changed=np.zeros(rgb.shape[:2],bool)
 for a,b in spans:
  upper=np.median(rgb[a-4:a,x:z].astype(float),axis=0)
  lower=np.median(rgb[b:b+4,x:z].astype(float),axis=0)
  weight=np.linspace(0,1,b-a)[:,None,None]
  bg=upper[None]*(1-weight)+lower[None]*weight
  if source_mask is None:
   alpha=np.ones((b-a,z-x),float)
   edge=6
   alpha[:edge]*=np.linspace(0,1,edge)[:,None];alpha[-edge:]*=np.linspace(1,0,edge)[:,None]
   alpha[:,:edge]*=np.linspace(0,1,edge)[None,:];alpha[:,-edge:]*=np.linspace(1,0,edge)[None,:]
  else:
   m=source_mask[a:b,x:z]
   # shadow extends beyond the blue letter; generous support, feathered edges
   alpha=gaussian_filter(binary_dilation(m,iterations=10).astype(float),1.4);alpha=np.clip(alpha*1.5,0,1)
  out[a:b,x:z]=rgb[a:b,x:z]*(1-alpha[:,:,None])+bg*alpha[:,:,None]
  changed[a:b,x:z]|=alpha>.015
 return np.rint(out).clip(0,255).astype(np.uint8),changed
def qrgb(out,pal,indices):
 # nearest native palette color, only changed pixels; retain rest byte-for-byte
 return cKDTree(pal[:,:3].astype(float)).query(out[indices].astype(float))[1].astype(np.uint8)
def main():
 with open('work/v11/Phantom_Kingdom_A11_JP_ES_Experimental.iso','rb') as f:
  _,off,size=next(v for v in iso_files(f) if v[0].endswith('/DATA.DAT'));f.seek(off);data=f.read(size);entries=pspfs(data)
  report=[]
  for n,lines in texts.items():
   name=f'BG{n:03}.MPB';o,z=entries[name];b=data[o:o+z]
   a,pal,m=decode_mpb(b);w,h=m[-2:];rgb=pal[a[:h,:w],:3].copy()
   if n==20:
    roi=(4,142,635,240)
    # Original white and muted red letters on dark backdrop.
    fixed,mask=erase(rgb,roi,lambda q:(q.max(2)>100),3)
    hi=textlayer(lines,(w,h),w/2,191,608,55,65,'NimbusSans-Bold.otf',((255,255,255,255),(255,255,255,255),(0,0,0,0)))
   elif 30<=n<=35:
    roi=(140,327,610,402)
    fixed,mask=erase_rows(rgb,roi,[(327,399)])
    # same font size and same Y-centered line spacing for all six flashbacks
    if n==34:lines=['A ti tampoco te queda mucho tiempo,','por la maldición del Mediador.','Muramos juntos y permanezcamos unidos para siempre...']
    hi=textlayer(lines,(w,h),148,365,442,18,24,'NimbusSans-Regular.otf',((243,239,233,255),(240,236,230,255),(52,29,19,255)),.16,.75,'left')
   elif n==172:
    roi=(28,31,467,267)
    # Clean horizontal samples of the actual photographed book; interpolate
    # the lighting and spine continuously rather than leave six retouched strips.
    anchors=[26,34,76,112,148,184,220,254,264]
    samples=np.stack([np.median(rgb[i-1:i+2].astype(float),axis=0) for i in anchors])
    smooth=gaussian_filter1d(samples,1.35,axis=1)
    light=PchipInterpolator(anchors,smooth,axis=0)(np.arange(26,265))
    # Transfer only fine-grained residual of the original clean page samples.
    noise=np.stack([rgb[i].astype(float)-gaussian_filter1d(rgb[i].astype(float),1.35,axis=0) for i in anchors])
    for j in range(len(light)):
     light[j]+=np.roll(noise[(j*7+3)%len(noise)],(j*11)%17-8,axis=0)*.55
    alpha=np.zeros((h,w),float);alpha[26:265,42:454]=1
    alpha=gaussian_filter(alpha,3.6);alpha=np.clip(alpha*1.3,0,1)
    recon=rgb.copy().astype(float);recon[26:265]=light
    fixed=np.rint(rgb*(1-alpha[:,:,None])+recon*alpha[:,:,None]).clip(0,255).astype(np.uint8)
    mask=alpha>.008
    hi=textlayer(lines,(w,h),w/2,h/2,404,18,30.5,'NimbusSans-Bold.otf',((17,44,151,255),(240,243,250,255),(65,64,62,210)),.75,1.3)
   else:
    roi=(48,104,448,179)
    # title dark/colored outline shows up against pale fog. use original common backdrop
    fixed,mask=erase(rgb,roi,lambda q:(q.max(2)<164)|(q.max(2).astype(int)-q.min(2).astype(int)>38),4)
    col={173:(71,59,21,255),174:(40,65,18,255),175:(17,66,70,255),176:(70,30,87,255)}[n]
    hi=textlayer(lines,(w,h),w/2,h/2,420,19,25,'NimbusRoman-Bold.otf',((255,249,220,255),col,(27,24,26,220)),1.7,1)
   low=hi.resize((w,h),Image.Resampling.LANCZOS)
   canvas=Image.fromarray(fixed).convert('RGBA');canvas.alpha_composite(low);out=np.array(canvas)[:,:,:3];changed=mask|(np.asarray(low)[:,:,3]>0)
   result=a.copy();sub=result[:h,:w];sub[changed]=qrgb(out,pal,changed)
   blob=encode_mpb(b,result,m);(B/'native'/name).write_bytes(blob)
   hi.save(B/'hq'/f'{name}.png');Image.fromarray(pal[sub,:3]).save(B/'preview'/f'{name}.png')
   report.append({'resource':name,'lines':lines,'original_bytes':len(b),'new_bytes':len(blob),'modified_pixels':int(np.sum(result!=a))})
   print(name,len(b),len(blob),flush=True)
  (B/'BG_MASTER_A12.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
