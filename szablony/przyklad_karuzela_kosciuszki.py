import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import os
# Zdjęcia oferty: katalog podany w zmiennej ZDJECIA (domyślnie ./zdjecia/)
IMG=os.environ.get('ZDJECIA','zdjecia').rstrip('/')+'/'
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')+'/'
OUT=sys.argv[1]
W,H=1080,1350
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
    mx=H-170-250-110-50-60*len(sub)
    r=min(1000/im.width,mx/im.height); ph=int(im.height*r)
    top=230+(H-170-230-(110+ph+50+60*len(sub)))//2
    ctext(d,top,title,F(SERIF,60),LGOLD)
    x,y,w,h=photo(c,im,top+110,1000,mx)
    badge(c,x+20,y+20,flag,gold)
    yy=y+h+40
    for line in sub: ctext(d,yy,line,F(SANS,40),WHITE); yy+=60
    c.save(f'{OUT}/{n:02d}.png')
def list_slide(n,title,items,bg):
    c=base(bg); chrome(c); d=ImageDraw.Draw(c)
    ctext(d,220,title,F(SERIF,62),LGOLD); y=315
    for head,txt in items:
        d.ellipse((72,y+14,96,y+38),fill=GOLD)
        d.text((125,y),head,font=F(SANSB,42),fill=LGOLD); y+=56
        for line in txt: d.text((125,y),line,font=F(SANS,34),fill=WHITE); y+=46
        y+=18
    c.save(f'{OUT}/{n:02d}.png')

liv0=load('16.webp'); liv1=load('15.webp'); bed0=load('9.webp',(75,5,905,485)); bed1=load('17.webp')
kit0=load('10.webp'); kit1=load('11.webp'); bat0=load('13.webp'); bat1=load('12.webp')
p2=load('14.webp'); p3=load('8.webp')

# 1 hook
c=base(liv1); chrome(c); d=ImageDraw.Draw(c)
x,y,w,h=photo(c,liv1,430,1000,520)
badge(c,x+20,y+20,'RYNEK WTÓRNY')
ctext(d,225,'Mieszkanie z potencjałem',F(SERIF,56),LGOLD)
ctext(d,305,'2 pokoje · 53 m²',F(SERIF,76),WHITE)
ctext(d,y+h+35,'ul. Kościuszki, Wrocław',F(SANSB,50),LGOLD)
ctext(d,y+h+105,'Zobaczą Państwo, jak może wyglądać',F(SANS,40),WHITE)
ctext(d,y+h+155,'po odświeżeniu',F(SANS,40),WHITE)
c.save(f'{OUT}/01.png')
V='WIZUALIZACJA'; S='ZDJĘCIE OBECNE'
photo_slide(2,liv0,'Salon',['Jasny pokój z dwoma oknami'],S,False)
photo_slide(3,liv1,'Salon po odświeżeniu',['Propozycja aranżacji · wizualizacja'],V,True)
photo_slide(4,bed0,'Sypialnia',['Wymiary 3,40 × 2,40 m'],S,False)
photo_slide(5,bed1,'Sypialnia po odświeżeniu',['Propozycja aranżacji · wizualizacja'],V,True)
photo_slide(6,kit0,'Kuchnia z oknem',['Osobne pomieszczenie, 4,50 × 2,20 m'],S,False)
photo_slide(7,kit1,'Kuchnia po odświeżeniu',['Propozycja aranżacji · wizualizacja'],V,True)
photo_slide(8,bat0,'Łazienka z oknem',['Prysznic, WC, umywalka'],S,False)
photo_slide(9,bat1,'Łazienka po odświeżeniu',['Propozycja aranżacji · wizualizacja'],V,True)
# 10 plans
c=base(p3); chrome(c); d=ImageDraw.Draw(c); ctext(d,225,'Układ mieszkania',F(SERIF,60),LGOLD)
_,_,_,h1=photo(c,p2,320,860,365); _,y2,_,h2=photo(c,p3,320+h1+25,860,365)
ctext(d,y2+h2+25,'Dwa oddzielne pokoje · rzut poglądowy',F(SANS,36),WHITE)
c.save(f'{OUT}/10.png')
list_slide(11,'Najważniejsze dane',[
 ('Powierzchnia: 53 m²',[]),('2 oddzielne pokoje',[]),('Oddzielna kuchnia z oknem',[]),
 ('Piętro: 2 z 3',[]),('Czynsz: 600 zł',['z funduszem remontowym']),
 ('Rynek wtórny',['do odświeżenia']),('ul. Kościuszki, Wrocław',[])],liv0)
list_slide(12,'Co zyskują Państwo',[
 ('Lokalizacja blisko centrum',['ul. Kościuszki we Wrocławiu']),
 ('Niskie opłaty',['600 zł czynszu z funduszem remontowym']),
 ('Oddzielna kuchnia',['osobne pomieszczenie z oknem, 4,50 × 2,20 m']),
 ('Funkcjonalny układ',['2 oddzielne pokoje, łazienka z oknem']),
 ('Kameralny budynek',['2. piętro z 3']),
 ('Wnętrze po Państwa myśli',['odświeżenie i meble według własnego gustu']),
 ('Od ręki',['rynek wtórny – bez czekania na budowę'])],kit1)
# 13 end card
c=base(); d=ImageDraw.Draw(c)
ctext(d,70,'Zapraszam na prezentację',F(SERIF,58),LGOLD)
ctext(d,150,'Umówią się Państwo na oglądanie?',F(SANS,40),WHITE)
# slot for agent photo (filled later when provided)
d.ellipse((380,220,700,540),outline=GOLD,width=6)
if len(sys.argv)>2:
    ph=Image.open(sys.argv[2]).convert('RGB'); s=min(ph.size); ph=ph.crop(((ph.width-s)//2,0,(ph.width-s)//2+s,s)).resize((308,308))
    mk=Image.new('L',(308,308),0); ImageDraw.Draw(mk).ellipse((0,0,307,307),fill=255); c.paste(ph,(386,226),mk)
else:
    ctext(d,560,'[ Pana zdjęcie ]',F(SANS,36),GOLD)
fl=Image.open(A+'maciej/flagi-jezyki.png'); fl=fl.resize((760,int(fl.height*760/fl.width))); c.paste(fl,((W-760)//2,565))
hs=Image.open(A+'logo/logo-maciej-styczek.png').convert('RGB').resize((200,200)); c.paste(hs,((W-200)//2,650))
b=banner.resize((1040,int(366*1040/2000))); c.paste(b,(20,880))
ctext(d,1095,'nieruchomoscibezstresu.netlify.app',F(SANS,40),LGOLD)
c.save(f'{OUT}/13.png')
