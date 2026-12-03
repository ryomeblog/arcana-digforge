import sys,glob,re,os
from PIL import Image
# mkgif.py out.gif pattern start end step crop(x0,y0,x1,y1|none) width dur_ms [colors]
out,pat,s,e,st,crop,width,dur=sys.argv[1:9]
colors=int(sys.argv[9]) if len(sys.argv)>9 else 128
fs=sorted(glob.glob(pat),key=lambda f:int(re.findall('([0-9]+)',os.path.basename(f))[-1]))
fs=fs[int(s):int(e):int(st)]
fr=[]
for f in fs:
    im=Image.open(f).convert('RGB')
    if crop!='none': im=im.crop(tuple(int(v) for v in crop.split(',')))
    w=int(width)
    if w and w!=im.width: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    fr.append(im)
# shared palette from a sample montage for stability
samp=Image.new('RGB',(fr[0].width,fr[0].height*min(10,len(fr))))
for k in range(min(10,len(fr))): samp.paste(fr[k*len(fr)//min(10,len(fr))],(0,k*fr[0].height))
pal=samp.quantize(colors=colors,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in fr] if colors<=256 else [f.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE) for f in fr]
q[0].save(out,save_all=True,append_images=q[1:],duration=int(dur),loop=0,optimize=True,disposal=1)
import os;print(out,len(q),q[0].size,round(os.path.getsize(out)/1e6,2),'MB')
