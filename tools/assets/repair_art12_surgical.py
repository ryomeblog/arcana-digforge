from pathlib import Path
import random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT=Path(__file__).resolve().parents[2]
CELL=256

def load(u):
 p=ROOT/'assets/images/golems'/f'{u}_sheet.png'
 return p,Image.open(p).convert('RGBA')

def cell(im,row,col):
 return im.crop((col*CELL,row*CELL,(col+1)*CELL,(row+1)*CELL))

def put(im,row,col,c):
 im.paste(c,(col*CELL,row*CELL))

def content(c):
 return c.crop(c.getchannel('A').getbbox() or (0,0,CELL,CELL))

def collapsed(src,scale_y=0.58,alpha=165):
 box=src.getchannel('A').getbbox(); out=Image.new('RGBA',(CELL,CELL),(0,0,0,0))
 if not box:return out
 x0,y0,x1,y1=box; cr=src.crop(box)
 nh=max(12,int((y1-y0)*scale_y)); nw=max(12,int((x1-x0)*1.04))
 cr=cr.resize((nw,nh),Image.Resampling.LANCZOS)
 a=cr.getchannel('A').point(lambda v:v*alpha//255); cr.putalpha(a)
 out.alpha_composite(cr,((CELL-nw)//2,228-nh))
 return out

def sparkles(out,colors,count=80,seed=1,yr=(35,220)):
 r=random.Random(seed); d=ImageDraw.Draw(out)
 for _ in range(count):
  x=r.randint(45,210); y=r.randint(*yr); s=r.choice((1,1,2,2,3)); c=r.choice(colors); a=r.randint(90,220)
  d.ellipse((x-s,y-s,x+s,y+s),fill=(*c,a))
  if s>=2:d.line((x-s*2,y,x+s*2,y),fill=(*c,a//2))
 return out

def fix_g34():
 p,im=load('G34')
 src=cell(im,4,2); out=collapsed(src,0.55,175)
 sparkles(out,[(190,20,45),(255,120,150),(255,230,230),(40,0,10)],95,34,(45,215))
 put(im,4,3,out); im.save(p)

def soften_light(c):
 a=np.array(c); white=((a[:,:,0]>215)&(a[:,:,1]>215)&(a[:,:,2]>205)&(a[:,:,3]>0)).astype(np.uint8)*255
 m=Image.fromarray(white).filter(ImageFilter.GaussianBlur(7))
 blur=np.array(m).astype(np.float32)/255.0
 sel=white>0
 a[:,:,3][sel]=(a[:,:,3][sel].astype(np.float32)*(0.35+0.65*blur[sel])).astype(np.uint8)
 return Image.fromarray(a,'RGBA')

def fix_g35():
 p,im=load('G35')
 # death final: keep only a low collapsed residue and pastel particles
 src=cell(im,5,2); out=collapsed(src,0.48,120)
 sparkles(out,[(255,180,230),(160,240,255),(255,255,255),(255,230,130)],115,35,(25,215))
 put(im,5,3,out)
 # spawn f2: translucent near-complete apparition instead of small crouched figure
 src=cell(im,6,2); box=src.getchannel('A').getbbox(); out=Image.new('RGBA',(CELL,CELL),(0,0,0,0))
 if box:
  cr=src.crop(box); nw=int(cr.width*.94); nh=int(cr.height*.94); cr=cr.resize((nw,nh),Image.Resampling.LANCZOS)
  cr.putalpha(cr.getchannel('A').point(lambda v:v*135//255)); out.alpha_composite(cr,((CELL-nw)//2,225-nh))
 sparkles(out,[(255,180,230),(160,240,255),(255,255,255)],70,135,(35,220))
 put(im,6,1,out)
 # soften hard spotlight edges in f2/f3
 for col in (1,2): put(im,3,col,soften_light(cell(im,3,col)))
 im.save(p)

if __name__=='__main__':
 fix_g34(); fix_g35(); print('repaired G34/G35')
