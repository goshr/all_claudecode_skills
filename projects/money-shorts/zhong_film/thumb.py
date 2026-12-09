import sys; sys.path.insert(0,'.')
from shots import *
from PIL import ImageFont, ImageFilter
import kit
FP=kit.FONTS+'ArchivoBlack.ttf'
def scene(world,cam):
    f=Image.new('RGBA',(W,H),(0,0,0,255)); img,res=WORLD(world); blit_world(f,img,res,clamp_cam(cam,world)); return f, clamp_cam(cam,world)
def jimmy_tin(expr, cam, world='living', x=560, fy=1900, unit=1.25):
    f,cam=scene(world,cam)
    jp=P(0.5,0,expr,look=(-0.3,0.1),arms={'r':(105,95),'l':(-30,140)})
    jh=put_actor(f,A('jimmy'),jp,x,fy,cam,unit)
    hx,hy=hand(jh,'r'); wx,wy=s2w(cam,hx,hy)
    pass
    put_sprite(f,'tin_o_t',s_tin(True),wx+40,wy+90,cam,0.6,(0.5,1.0))
    for i,(dx,dy) in enumerate(((-20,-150),(80,-210),(170,-140),(40,-290),(150,-320))):
        put_sprite(f,'btc64',s_btc(64),wx+40+dx,wy+dy,cam,1.1)
    return f
def text(c,t,cx,cy,size,col):
    f=ImageFont.truetype(FP,size); w=int(f.getlength(t))+size; h=int(size*1.6)
    sh=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(sh).text((w/2+size*.05,h/2+size*.08),t,font=f,fill=(0,0,0,200),anchor='mm',stroke_width=int(size*.09),stroke_fill=(0,0,0,200))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size*.06)),(int(cx-w/2),int(cy-h/2)))
    l=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(l).text((w/2,h/2),t,font=f,fill=col,anchor='mm',stroke_width=int(size*.085),stroke_fill=(24,18,22))
    c.alpha_composite(l,(int(cx-w/2),int(cy-h/2)))
CREAM=(250,244,230); YEL=(255,204,40); GRN=(110,230,110)
# 9:16
v=jimmy_tin('sly',(575,1370,1.72),x=520)
text(v,'POPCORN',540,230,170,CREAM); text(v,'TIN?!',540,420,230,YEL)
text(v,'→ $3,360,000,000',540,1700,100,GRN)
v.convert('RGB').save('out/thumb_9x16.jpg',quality=94)
# 16:9 : left = closet with glowing tin, right = Jimmy close-up
T=Image.new('RGBA',(1280,720),(0,0,0,255))
l,cam=scene('closet_night',(1150,1300,1.0))
put_sprite(l,'tin_o',s_tin(True),1200,1615,cam,TIN,(0.5,1.0))
put_sprite(l,'glow',s_glow,1200,TIN_TOP,cam,2.2,alpha=0.85)
for i in range(7): put_sprite(l,'btc64',s_btc(64),1200+(i-3)*55,TIN_TOP-60-((i*37)%5)*45,cam,1.0)
l=l.convert('RGB').crop((0,560,1080,1960-0)).resize((720*1080//1400,720)) if False else l
L=l.crop((210,760,210+760,760+855)).resize((640,720))
T.paste(L,(0,0))
r=jimmy_tin('shock',(640,1250,1.4),x=520)
R=r.crop((40,560,40+1000,560+1125)).resize((640,720))
T.paste(R,(640,0))
d=ImageDraw.Draw(T); d.rectangle((636,0,644,720),fill=(24,18,22))
text(T,'POPCORN',330,130,118,CREAM); text(T,'TIN?!',330,290,170,YEL)
text(T,'→ $3,360,000,000',330,470,64,GRN)
T.convert('RGB').save('out/thumb_16x9.jpg',quality=94)
