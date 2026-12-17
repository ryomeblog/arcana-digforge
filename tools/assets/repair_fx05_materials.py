"""DF-FX-05 material-level FX repairs: replace weak sticks/clouds with readable ultimate materials."""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT=Path(__file__).resolve().parents[2]; FX=ROOT/'assets/images/fx'; C=256

def blank(): return Image.new('RGBA',(C,C),(0,0,0,0))
def save(path,frames):
 out=Image.new('RGBA',(C*len(frames),C),(0,0,0,0))
 for i,f in enumerate(frames): out.alpha_composite(f,(i*C,0))
 out.save(path)

def glow_layer(im, radius):
 return im.filter(ImageFilter.GaussianBlur(radius))

def line_glow(draw,pts,fill,w): draw.line(pts,fill=fill,width=w,joint='curve')

def prism():
 frames=[]
 for i,(ln,amp,fade) in enumerate([(95,.65,1),(170,.9,1),(225,1,1),(180,.55,.62)]):
  layer=blank(); d=ImageDraw.Draw(layer); x0=20; x1=x0+ln; cy=128
  taper=1.0 if i else .72
  for width,alpha in [(34,24),(24,52),(15,150),(8,225)]:
   top=[];bot=[]
   for x in range(x0,x1+1,7):
    t=(x-x0)/max(1,x1-x0); half=(3+width*(.28+.72*t))*taper
    if t>.82: half*=max(0.0,(1.0-t)/.18)
    wave=math.sin(x*.045+i)*2
    top.append((x,cy+wave-half));bot.append((x,cy+wave+half))
   d.polygon(top+list(reversed(bot)),fill=(255,255,246,alpha))
  colors=[(255,55,110,105),(255,190,45,95),(90,230,255,110),(145,105,255,95)]
  for side in (-1,1):
   for n,x in enumerate(range(x0+8,x1-8,17)):
    t=(x-x0)/max(1,x1-x0); half=(3+28*(.28+.72*t))*taper
    if t>.82: half*=max(0.0,(1.0-t)/.18)
    y=cy+math.sin(x*.045+i)*2+side*(half+1+(n%2))
    col=colors[(n+(0 if side<0 else 2))%len(colors)]
    d.line((x,y,x+10,y+side*math.sin(x*.08)*1.5),fill=col,width=2)
  soft=glow_layer(layer,4); soft.alpha_composite(layer)
  arr=np.array(soft)
  xx=np.arange(C,dtype=np.float32)
  ramp=np.clip((float(x1)-xx)/max(1.0,float(ln)*.18),0.0,1.0)
  arr[:,:,3]=(arr[:,:,3]*ramp[None,:]).astype(np.uint8)
  soft=Image.fromarray(arr,"RGBA")
  if fade<1:
   a=np.array(soft);a[:,:,3]=(a[:,:,3]*fade).astype(np.uint8);soft=Image.fromarray(a,'RGBA')
  frames.append(soft)
 save(FX/'golems/G35_prism_beam_sheet.png',frames)

def void_breath():
 frames=[]
 specs=[(65,.45),(140,.8),(215,1),(190,.75),(90,.35)]
 for i,(ln,amp) in enumerate(specs):
  layer=blank(); d=ImageDraw.Draw(layer); x0=18;x1=x0+ln;cy=132
  for widen,col in [(48,(55,0,145,70)),(34,(120,20,235,105)),(18,(30,180,255,72))]:
   top=[];bot=[]
   for x in range(x0,x1+1,7):
    t=(x-x0)/max(1,x1-x0); half=(4+widen*(t**.72))*amp
    if t>.82: half*=max(0.0,(1.0-t)/.18)
    wave=math.sin(x*.075+i*1.4)*4+math.sin(x*.19+i)*2
    top.append((x,cy+wave-half));bot.append((x,cy+wave+half))
   d.polygon(top+list(reversed(bot)),fill=col)
  pts=[]
  for x in range(x0,x1+1,5):
   t=(x-x0)/max(1,x1-x0);pts.append((x,cy+math.sin(x*.08+i)*5*(1-t*.25)))
  line_glow(d,pts,(255,105,255,int(170*amp)),5);line_glow(d,pts,(160,240,255,int(190*amp)),2)
  soft=glow_layer(layer,6);soft.alpha_composite(layer)
  arr=np.array(soft)
  xx=np.arange(C,dtype=np.float32)
  ramp=np.clip((float(x1)-xx)/max(1.0,float(ln)*.18),0.0,1.0)
  arr[:,:,3]=(arr[:,:,3]*ramp[None,:]).astype(np.uint8)
  soft=Image.fromarray(arr,"RGBA")
  frames.append(soft)
 save(FX/'enemies/E27_void_breath_sheet.png',frames)

def rock_poly(d, x, y, r, seed, alpha=235):
 rnd = random.Random(seed)
 pts = []
 for k in range(9):
  a = math.tau * k / 9
  rr = r * rnd.uniform(0.72, 1.18)
  pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
 d.polygon(pts, fill=(48, 78, 48, alpha), outline=(170, 255, 160, min(255, alpha + 10)))
 d.polygon([(x - r * .35, y - r * .3), (x + r * .25, y - r * .2), (x + r * .05, y + r * .25)], fill=(105, 155, 92, alpha))


def meteor():
 p = FX / "enemies/E09_soul_meteor_sheet.png"
 base_path = ROOT / "tools/assets/references/E09_soul_meteor_base_sheet.png"
 im = Image.open(base_path).convert("RGBA")
 frames = []
 falling = [[(122, 106, 13)], [(118, 160, 12), (145, 135, 10), (139, 200, 11)]]
 for i in range(im.width // C):
  f = im.crop((i * C, 0, (i + 1) * C, C)).copy()
  overlay = blank()
  d = ImageDraw.Draw(overlay)
  if i < 2:
   for n, (x, y, r) in enumerate(falling[i]):
    rock_poly(d, x, y, r, 900 + i * 20 + n)
    d.ellipse((x - r * .38, y - r * .38, x + r * .38, y + r * .38), fill=(230, 255, 190, 150))
  elif i < 4:
   pgr = (i - 1) / 2.0
   cx, cy = 128, 190
   rock_poly(d, cx - 8, cy - 12, 19, 940 + i, 225)
   for n in range(12):
    rnd = random.Random(970 + i * 31 + n)
    ang = math.pi + math.pi * n / 11.0
    dist = 32 + 54 * pgr + rnd.uniform(-8, 12)
    x = cx + math.cos(ang) * dist
    y = cy + math.sin(ang) * dist * .48 - rnd.uniform(0, 12)
    rock_poly(d, x, y, rnd.uniform(3.5, 7.0), 990 + i * 31 + n, 210)
   d.ellipse((cx - 55 - 35 * pgr, cy - 14 - 7 * pgr, cx + 55 + 35 * pgr, cy + 14 + 7 * pgr), outline=(170, 255, 180, int(145 * (1.4 - pgr))), width=3)
  soft = overlay.filter(ImageFilter.GaussianBlur(0.7))
  f.alpha_composite(soft)
  f.alpha_composite(overlay)
  frames.append(f)
 save(p, frames)

def clock():
 p=FX/'golems/G44_giant_clock_face_sheet.png'; im=Image.open(ROOT/"tools/assets/references/G44_giant_clock_face_base_sheet.png").convert('RGBA'); frames=[]
 for i in range(im.width//C):
  f=im.crop((i*C,0,(i+1)*C,C)).copy();arr=np.array(f).astype(np.float32)
  visible=arr[:,:,3]>0; arr[:,:,3][visible]*=.88
  arr[:,:,0][visible]=np.clip(arr[:,:,0][visible]*.92,0,255)
  arr[:,:,1][visible]=np.clip(arr[:,:,1][visible]*.82,0,255)
  f=Image.fromarray(arr.astype(np.uint8),'RGBA'); d=ImageDraw.Draw(f)
  cx=128;cy=128
  d.ellipse((28,28,228,228),outline=(115,65,10,190),width=5)
  ang=-math.pi/2+i*.72
  d.line((cx,cy,cx+math.cos(ang)*65,cy+math.sin(ang)*65),fill=(105,48,0,230),width=7)
  d.line((cx,cy,cx+math.cos(ang*2.4)*45,cy+math.sin(ang*2.4)*45),fill=(80,35,0,230),width=4)
  d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=(110,55,0,235))
  frames.append(f)
 save(p,frames)

def siege():
 p=FX/'golems/G47_siege_impact_explosion_sheet.png'; im=Image.open(ROOT/"tools/assets/references/G47_siege_impact_explosion_base_sheet.png").convert('RGBA'); frames=[]
 for i in range(im.width//C):
  f=im.crop((i*C,0,(i+1)*C,C)).copy();ov=blank();d=ImageDraw.Draw(ov);cx=128;cy=165
  if i>=2:
   prog=min(1,(i-1)/3)
   d.ellipse((cx-35-65*prog,cy-13-18*prog,cx+35+65*prog,cy+13+18*prog),outline=(255,210,110,int(180*(1-prog*.35))),width=4)
   rnd=random.Random(470+i)
   for k in range(13):
    x=cx+rnd.randint(-78,78);y=cy-rnd.randint(0,70);r=rnd.randint(3,7)
    col=(105+rnd.randint(0,70),55+rnd.randint(0,35),25,int(210-prog*70))
    d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=col)
   d.ellipse((cx-82,cy+18,cx+82,cy+48),fill=(95,55,30,70))
  soft=ov.filter(ImageFilter.GaussianBlur(1));f.alpha_composite(soft);f.alpha_composite(ov);frames.append(f)
 save(p,frames)

if __name__=='__main__':
 prism();void_breath();meteor();clock();siege();print('DF-FX-05 material repairs complete')
