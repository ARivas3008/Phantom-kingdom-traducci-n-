"""Fixed cap height, common horizontal scale and baseline per typographic family.
No glyph-dependent bounding-box resize, no per-line stretching."""
from PIL import Image,ImageFont,ImageDraw
import math
from functools import lru_cache
S=10
FONT='/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf'
SERIF='/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf'
REG='/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf'
@lru_cache(None)
def font_cap(path,cap):
    goal=cap*S
    estimate=round(goal/.70)
    f=ImageFont.truetype(path,estimate)
    for _ in range(4):
        b=f.getbbox('H',anchor='ls')
        if b[3]-b[1]==goal: break
        n=round(f.size*goal/(b[3]-b[1]))
        if n==f.size:break
        f=ImageFont.truetype(path,n)
    return f
def fixed(s,w,h,cap,font=FONT,stretch=1.,align='center',baseline=None,pad=1):
    im=Image.new('L',(w*S,h*S))
    if not s:return im
    f=font_cap(font,cap)
    if baseline is None:baseline=round(h/2+cap/2-1,1)
    advance=f.getlength(s)*stretch
    x={'center':(w*S-advance)/2,'left':pad*S,'right':w*S-pad*S-advance}[align]
    if advance>w*S-2*pad*S:raise ValueError(('overflow',s,w,round(advance/S,2),cap,stretch))
    # Position individual letters using native font kerning, then apply one family transform.
    wide=Image.new('L',(math.ceil(w*S/stretch),h*S))
    ImageDraw.Draw(wide).text((x/stretch,baseline*S),s,font=f,fill=255,anchor='ls')
    return wide.resize((w*S,h*S),Image.Resampling.LANCZOS) if stretch!=1 else wide.crop((0,0,w*S,h*S))
def family_textmask(s,w,h,ink,stretch=1.7,font=FONT,align='center'):
    # Narrative sprites use the original 50% horizontal UV transform.
    # All copies and lines in each row height share the same cap and scale.
    if stretch==1.0 and font==SERIF:cap=9;factor=1.0
    elif w<180:cap=9;factor=1.30
    elif w in (366,440,448):cap=11;factor=1.30
    elif h==16:cap=8;factor=1.30
    elif h==32:cap=12;factor=1.25
    else:cap=9;factor=1.38
    return fixed(s,w,h,cap,font,factor,align,pad=3)
