import sys,glob,os
from PIL import Image
d,out=sys.argv[1],sys.argv[2]; W=int(sys.argv[3])
fs=[d+'/menu_gacha.png']+sorted(glob.glob(d+'/gacha_*.png'))
ims=[Image.open(f).convert('RGB') for f in fs]
ims=[im.resize((W,round(im.height*W/im.width)),Image.LANCZOS) for im in ims]
hold=[900,500,700,700,600,600,700,1200,1300,2200]
fr=[];du=[]
for i,im in enumerate(ims):
    fr.append(im);du.append(hold[i])
    if i+1<len(ims):
        for k in (1,2,3):
            fr.append(Image.blend(im,ims[i+1],k/4));du.append(60)
samp=Image.new('RGB',(W,ims[0].height*len(ims)))
for k,im in enumerate(ims): samp.paste(im,(0,k*im.height))
pal=samp.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
q=[f.quantize(colors=255,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.FLOYDSTEINBERG) for f in fr]
q[0].save(out,save_all=True,append_images=q[1:],duration=du,loop=0,optimize=True,disposal=1)
print(out,len(q),q[0].size,round(os.path.getsize(out)/1e6,2),'MB')
