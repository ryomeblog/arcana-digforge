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
 # A coherent directional beam: narrow rounded ignition at the left, broad white core, and saturated
 # broken chromatic fringes at the edges. The old wide low-alpha mist is deliberately small so it does
 # not collapse into a rectangular fog bank at battle scale.
 for i,(ln,power,fade) in enumerate([(105,.72,1),(185,.92,1),(232,1,1),(196,.68,.58)]):
  layer=blank(); d=ImageDraw.Draw(layer); x0=22; x1=x0+ln; cy=128
  for width,col in [(22,(175,220,255,34)),(15,(255,255,255,70)),(9,(255,255,250,170)),(5,(255,255,255,245))]:
   top=[];bot=[]
   for x in range(x0,x1+1,5):
    t=(x-x0)/max(1,x1-x0)
    half=(1.5+width*(.35+.65*t))*power
    if t>.90: half*=max(0.0,(1.0-t)/.10)
    wave=math.sin(x*.045+i)*1.4
    top.append((x,cy+wave-half));bot.append((x,cy+wave+half))
   d.polygon(top+list(reversed(bot)),fill=col)
  colors=[(255,45,125,215),(255,190,25,205),(70,235,255,215),(155,85,255,210)]
  for side in (-1,1):
   for n,x in enumerate(range(x0+11,x1-12,15)):
    t=(x-x0)/max(1,x1-x0)
    half=(1.5+16*(.35+.65*t))*power
    if t>.90: half*=max(0.0,(1.0-t)/.10)
    y=cy+math.sin(x*.045+i)*1.4+side*(half+2)
    col=colors[(n+(0 if side<0 else 2))%len(colors)]
    seg=10+(n%2)*5
    d.line((x,y,x+seg,y+side*math.sin(x*.08)*1.2),fill=col,width=3)
  # Thin directional chromatic striations inside the white core keep the beam prismatic
  # after battle-scale alpha blending, without turning the body into solid rainbow paint.
  streak_cols=[(255,70,150,72),(255,205,45,68),(70,235,255,82),(165,95,255,72)]
  for band,yoff in enumerate((-5.5,-2.0,2.0,5.5)):
   col=streak_cols[band]
   for x in range(x0+16,x1-16,24):
    if ((x-x0)//24+band+i)%2==0:
     y=cy+yoff+math.sin(x*.06+i)*1.1
     d.line((x,y,x+13,y+math.sin(x*.11)*0.8),fill=col,width=1)
  src_r=int((8+5*power)*fade)
  d.ellipse((x0-src_r,cy-src_r,x0+src_r*1.6,cy+src_r),fill=(255,255,255,int(185*power*fade)))
  d.ellipse((x0-src_r//2,cy-src_r//2,x0+src_r,cy+src_r//2),fill=(160,235,255,int(150*power*fade)))
  rnd=random.Random(310+i)
  for k in range(12):
   x=rnd.randint(x0+15,min(C-8,x1-4)); y=cy+rnd.randint(-25,25)
   col=colors[k%len(colors)]; a=int((55+rnd.randint(0,55))*power*fade)
   d.line((x-3,y,x+3,y),fill=(*col[:3],a),width=1)
   d.line((x,y-3,x,y+3),fill=(*col[:3],a),width=1)
  soft=glow_layer(layer,3); soft.alpha_composite(layer)
  arr=np.array(soft)
  xx=np.arange(C,dtype=np.float32)
  ramp=np.clip((float(x1)-xx)/max(1.0,float(ln)*.12),0.25,1.0)
  arr[:,:,3]=(arr[:,:,3]*ramp[None,:]).astype(np.uint8)
  soft=Image.fromarray(arr,"RGBA")
  if fade<1:
   a=np.array(soft);a[:,:,3]=(a[:,:,3]*fade).astype(np.uint8);soft=Image.fromarray(a,'RGBA')
  frames.append(soft)
 save(FX/'golems/G35_prism_beam_sheet.png',frames)

def void_breath():
 frames=[]
 specs=[(70,.48),(145,.78),(220,1),(190,.78),(100,.38)]
 for i,(ln,power) in enumerate(specs):
  layer=blank(); d=ImageDraw.Draw(layer); x0=18;x1=x0+ln;cy=132
  top=[];bot=[]
  for x in range(x0,x1+1,7):
   t=(x-x0)/max(1,x1-x0); half=(3+34*(t**.8))*power
   if t>.86: half*=max(0.0,(1.0-t)/.14)
   wave=math.sin(x*.065+i)*4
   top.append((x,cy+wave-half));bot.append((x,cy+wave+half))
  d.polygon(top+list(reversed(bot)),fill=(35,0,105,int(56*power)))
  filament_cols=[(118,28,235),(68,160,255),(178,65,255),(42,225,255),(92,20,190),(210,90,255)]
  for fi in range(5):
   pts=[]
   phase=i*.9+fi*1.37
   for x in range(x0,x1+1,5):
    t=(x-x0)/max(1,x1-x0)
    spread=(fi-2)*12.5*(t**.85)*power
    wav=(math.sin(x*.085+phase)*4.2+math.sin(x*.19+phase*.7)*1.8)*min(1,t*1.7+.15)
    taper=1.0 if t<.86 else max(0.0,(1.0-t)/.14)
    pts.append((x,cy+spread+wav*taper))
   col=filament_cols[(fi+i)%len(filament_cols)]
   wid=max(2,int((6+(fi%2)*3)*power))
   line_glow(d,pts,(*col,int((160+fi%2*35)*power)),wid+3)
   line_glow(d,pts,(*col,int((225-fi%2*20)*power)),wid)
  core=[]
  for x in range(x0,x1+1,4):
   t=(x-x0)/max(1,x1-x0)
   core.append((x,cy+math.sin(x*.075+i)*3.0*(1-t*.18)))
  line_glow(d,core,(255,105,255,int(215*power)),7)
  line_glow(d,core,(175,245,255,int(235*power)),3)
  rnd=random.Random(510+i)
  for k in range(11):
   x=rnd.randint(x0+18,max(x0+19,x1-5)); t=(x-x0)/max(1,x1-x0)
   y=cy+rnd.uniform(-30,30)*(t**.7)*power+math.sin(x*.1+i)*3
   a=int((105+rnd.randint(0,100))*power)
   if k%3==0:
    d.line((x-3,y,x+3,y),fill=(160,245,255,a),width=1)
    d.line((x,y-3,x,y+3),fill=(160,245,255,a),width=1)
   else:
    d.ellipse((x-2,y-2,x+2,y+2),fill=(130,60,235,a))
  if i>=3:
   for k in range(5):
    x=x1-8-k*13; y=cy+(k-2)*10+math.sin(i+k)*5
    r=6+2*(k%2)
    d.arc((x-r,y-r,x+r,y+r),start=20+k*28,end=230+k*20,fill=(115,35,225,int(115*power)),width=3)
  soft=glow_layer(layer,4);soft.alpha_composite(layer)
  arr=np.array(soft)
  xx=np.arange(C,dtype=np.float32)
  ramp=np.clip((float(x1)-xx)/max(1.0,float(ln)*.14),0.22,1.0)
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
  f=Image.fromarray(arr.astype(np.uint8),'RGBA')
  src=np.array(f)
  rgb=src[:,:,:3]; alpha=src[:,:,3]
  mask=(alpha>40)&(rgb[:,:,0]>145)&(rgb[:,:,1]>65)&(rgb[:,:,0]>rgb[:,:,2]*1.25)
  ys,xs=np.where(mask)
  cx=float(xs.mean()) if len(xs) else 128.0
  cy=float(ys.mean()) if len(ys) else 128.0
  ov=blank(); od=ImageDraw.Draw(ov); rot=i*24
  od.pieslice((cx-91,cy-91,cx+91,cy+91),start=rot,end=rot+58,fill=(255,248,170,72))
  od.pieslice((cx-91,cy-91,cx+91,cy+91),start=rot+178,end=rot+238,fill=(104,42,0,76))
  od.arc((cx-72,cy-72,cx+72,cy+72),start=rot+15,end=rot+112,fill=(255,246,170,105),width=8)
  od.arc((cx-82,cy-82,cx+82,cy+82),start=28,end=112,fill=(115,48,0,86),width=11)
  ov=ov.filter(ImageFilter.GaussianBlur(2.0))
  cmask=Image.new('L',(C,C),0); md=ImageDraw.Draw(cmask); md.ellipse((cx-92,cy-92,cx+92,cy+92),fill=235); cmask=cmask.filter(ImageFilter.GaussianBlur(1.5))
  f.alpha_composite(Image.composite(ov,blank(),cmask))
  d=ImageDraw.Draw(f)
  # Bold tick marks and a stepped rim remain readable after the clock is reduced for the battle lane.
  for n in range(12):
   ang=-math.pi/2+math.tau*n/12.0
   r0=74 if n%3 else 69
   r1=86
   x0t=cx+math.cos(ang)*r0; y0t=cy+math.sin(ang)*r0
   x1t=cx+math.cos(ang)*r1; y1t=cy+math.sin(ang)*r1
   d.line((x0t,y0t,x1t,y1t),fill=(92,42,0,225),width=5 if n%3==0 else 3)
   d.line((x0t,y0t,x1t,y1t),fill=(255,232,120,165),width=2 if n%3==0 else 1)
  d.ellipse((cx-92,cy-92,cx+92,cy+92),outline=(115,65,10,205),width=5)
  d.ellipse((cx-82,cy-82,cx+82,cy+82),outline=(255,226,105,115),width=2)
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
