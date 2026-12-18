import sys
OUT=sys.argv[1]
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import os
# Zdjęcia oferty: katalog podany w zmiennej ZDJECIA (domyślnie ./zdjecia/)
IMG=os.environ.get('ZDJECIA','zdjecia').rstrip('/')+'/'
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')+'/'
W,H=1080,1920
BLACK=(20,12,12); GOLD=(206,168,82); LGOLD=(246,219,141); WHITE=(245,240,232)
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SANS='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANSB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F=lambda p,s: ImageFont.truetype(p,s)
def load(n,crop=None):
    im=Image.open(IMG+n).convert('RGB')
    return im.crop(crop) if crop else im
banner=Image.open(A+'baner/baner-kontakt.webp').convert('RGB')
HOUSE=Image.open(A+'logo/logo-maciej-styczek.png').convert('RGB').resize((130,130))
mh=banner.crop((1158,0,2000,366))  # Metrohouse block, unchanged
def base(bg=None):
    if bg is None: return Image.new('RGB',(W,H),BLACK)
    b=bg.copy(); r=max(W/b.width,H/b.height); b=b.resize((int(b.width*r)+1,int(b.height*r)+1))
    b=b.crop(((b.width-W)//2,(b.height-H)//2,(b.width-W)//2+W,(b.height-H)//2+H)).filter(ImageFilter.GaussianBlur(30))
    return Image.blend(b,Image.new('RGB',(W,H),BLACK),0.72)
def chrome(c):
    hs=HOUSE.resize((150,150)); c.paste(hs,(40,40))
    d=ImageDraw.Draw(c)
    d.text((210,78),'NIERUCHOMOŚCI',font=F(SERIF,30),fill=GOLD); d.text((210,118),'BEZ STRESU',font=F(SERIF,30),fill=GOLD)
    m=mh.resize((300,130)); c.paste(m,(W-340,50))
    d.line((60,H-150,W-60,H-150),fill=GOLD,width=2)
    t='Maciej Styczek  |  METROHOUSE Wrocław  |  572 518 617'
    f=F(SANS,30); d.text(((W-d.textlength(t,font=f))/2,H-115),t,font=f,fill=WHITE)
def ctext(d,y,t,f,fill):
    d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill)
def badge(c,x,y,t,gold=True):
    d=ImageDraw.Draw(c); f=F(SANSB,30); w=d.textlength(t,font=f)
    d.rectangle((x,y,x+w+44,y+56),fill=GOLD if gold else (60,52,52)); d.text((x+22,y+10),t,font=f,fill=BLACK if gold else WHITE)
def photo(c,im,y,w=1000,maxh=1000):
    r=min(w/im.width,maxh/im.height); p=im.resize((int(im.width*r),int(im.height*r)))
    x=(W-p.width)//2; c.paste(p,(x,y)); ImageDraw.Draw(c).rectangle((x-3,y-3,x+p.width+2,y+p.height+2),outline=GOLD,width=3)
    return x,y,p.width,p.height
def photo_slide(n,im,title,sub,flag,gold):
    c=base(im); chrome(c); d=ImageDraw.Draw(c)
    r=min(1000/im.width,1000/im.height); ph=int(im.height*r)
    top=260+(H-170-260-(110+ph+60+70*len(sub)))//2
    ctext(d,top,title,F(SERIF,64),LGOLD)
    x,y,w,h=photo(c,im,top+120)
    badge(c,x+20,y+20,flag,gold)
    yy=y+h+60
    for line in sub: ctext(d,yy,line,F(SANS,42),WHITE); yy+=62
    c.save(f'{OUT}/{n:02d}.png')
def list_slide(n,title,items,bg):
    c=base(bg); chrome(c); d=ImageDraw.Draw(c)
    ctext(d,330,title,F(SERIF,72),LGOLD); y=500
    for head,txt in items:
        d.ellipse((70,y+18,98,y+46),fill=GOLD)
        d.text((125,y),head,font=F(SANSB,52),fill=LGOLD); y+=72
        for line in txt: d.text((125,y),line,font=F(SANS,42),fill=WHITE); y+=58
        y+=30
    c.save(f'{OUT}/{n:02d}.png')


def end_card(path, photo_path):
    c=base(); d=ImageDraw.Draw(c)
    hs=HOUSE.resize((240,240)); c.paste(hs,((W-240)//2,110))
    ctext(d,420,'Zapraszam na prezentację',F(SERIF,60),LGOLD)
    ctext(d,510,'Umówią się Państwo na oglądanie?',F(SANS,40),WHITE)
    d.ellipse((310,600,770,1060),outline=GOLD,width=6)
    ph=Image.open(photo_path).convert('RGB'); s=min(ph.size); ph=ph.crop(((ph.width-s)//2,0,(ph.width-s)//2+s,s)).resize((448,448))
    mk=Image.new('L',(448,448),0); ImageDraw.Draw(mk).ellipse((0,0,447,447),fill=255); c.paste(ph,(316,606),mk)
    fl=Image.open(A+'maciej/flagi-jezyki.png'); fl=fl.resize((760,int(fl.height*760/fl.width))); c.paste(fl,((W-760)//2,1110))
    b=banner.resize((1040,int(366*1040/2000))); c.paste(b,(20,1240))
    ctext(d,1480,'nieruchomoscibezstresu.netlify.app',F(SANS,40),LGOLD)
    c.save(path)
