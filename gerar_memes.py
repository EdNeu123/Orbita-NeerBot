from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
from random import Random
from pathlib import Path
out=Path('memes')
out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',34)
rng=Random(87)
stars=[(rng.randrange(480),rng.randrange(240),rng.choice([1,1,2])) for _ in range(85)]
for leaving in [False,True]:
 frames=[]
 for i in range(48):
  t=i/48
  img=Image.new('RGB',(480,240),'#100f32')
  d=ImageDraw.Draw(img)
  for y in range(240):
   d.line((0,y,480,y),fill=(15+y//6,13+y//14,47+y//4))
  for x,y,r in stars:
   x=(x-int(t*480))%480
   d.ellipse((x,y,x+r,y+r),fill='#babff9')
  d.ellipse((332,39,448,155),'#6850b2')
  d.ellipse((352,41,445,131),'#ad73dd')
  d.arc((293,76,479,124),-12,191,'#f0aeed',5)
  d.polygon([(0,210),(64,148),(107,178),(151,161),(267,207),(311,173),(370,192),(431,163),(480,209),(480,240),(0,240)],fill='#6252a0')
  d.polygon([(0,186),(135,205),(300,194),(480,182),(480,240),(0,240)],fill='#32336b')
  x=round(237+5*sin(4*pi*t))
  y=round(122+4*sin(4*pi*t)+(-230*max(0,(t-.48)/.50)**2 if leaving else -200*max(0,1-t/.36)**2))
  if not leaving and .34<t<.55:y+=int(9*sin((t-.34)*30))
  def oval(a,b,c,e,f,stroke=None,w=1):d.ellipse((x+a,y+b,x+c,y+e),f,stroke,w)
  def line(points,color,w=3):d.line([(x+a,y+b) for a,b in points],color,w)
  ink='#17172e';orange='#ffab49';white='#fff2dc'
  if leaving:
   for k in [-35,35]:
    d.polygon([(x+k-13,y+55),(x+k,y+96+int(9*sin(i*2))),(x+k+13,y+55)],fill='#ff6f46')
    d.polygon([(x+k-7,y+55),(x+k,y+80),(x+k+7,y+55)],fill='#ffea67')
  oval(-51,12,51,76,'#e6efff',ink,5)
  oval(-23,31,23,61,'#304765',ink,3)
  oval(-14,40,-4,50,'#49ffd1')
  oval(3,40,13,50,'#ff857a')
  oval(-64,-67,64,47,'#5784b3','#edfaff',6)
  oval(-58,-60,58,41,'#142840')
  for a in [-1,1]:
   d.polygon([(x+a*47,y-5),(x+a*39,y-45),(x+a*12,y-27)],fill=orange)
   d.polygon([(x+a*39,y-15),(x+a*36,y-35),(x+a*22,y-23)],fill='#ff7873')
  oval(-47,-30,47,34,orange)
  oval(-29,4,29,34,white)
  for a in [-1,1]:
   if leaving:
    line([(a*10,-5),(a*25,-10)],ink,4)
    line([(a*20,-5),(a*21,15)],'#75dbff',6)
   else:
    oval(a*19-12,-22,a*19+12,5,white)
    oval(a*19-9,-19,a*19+9,4,ink)
    oval(a*19-6,-16,a*19-1,-11,'white')
   for h in [6,13]:line([(a*27,h),(a*51,h-5)],ink,2)
   hand=round(18+11*sin(i*.85+a))
   line([(a*39,46),(a*69,hand)],ink,22)
   line([(a*39,46),(a*69,hand)],'#e3f2fd',14)
   oval(a*70-13,hand-16,a*70+13,hand+9,orange,ink,3)
  oval(-5,1,5,7,ink)
  if leaving:oval(-9,10,9,25,ink)
  else:line([(-12,11),(-6,15),(0,9),(6,15),(12,11)],ink,3)
  line([(-44,-34),(-35,-43),(-23,-49)],'white',5)
  for y0,txt in [(2,'FUI DE BASE' if leaving else 'CHEGUEI, TROPA'),(195,'ERA SÓ MAIS 5 MIN' if leaving else 'CADÊ O OXIGÊNIO?')]:
   d.text((240,y0),txt,font=font,fill='white' if y0==2 else '#ffe670',anchor='ma',stroke_width=3,stroke_fill='#0b0b16')
  frames.append(img)
 frames[0].save(out/('saida.gif' if leaving else 'entrada.gif'),save_all=True,append_images=frames[1:],duration=60,loop=0,optimize=True)
