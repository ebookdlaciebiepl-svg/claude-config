import sys
from common import *
OUT=sys.argv[1]
import common; common.OUT=OUT
sal=load('27.webp'); kit=load('24.webp'); roomA=load('28.webp'); roomB=load('29.webp',(4,4,1652,948))
bath=load('26.webp'); area=load('25.webp')
# 1 hook
c=base(sal); chrome(c); d=ImageDraw.Draw(c)
ctext(d,290,'Gotowe do zamieszkania i pod wynajem',F(SERIF,46),LGOLD)
ctext(d,380,'2 pokoje · 42 m²',F(SERIF,84),WHITE)
x,y,w,h=photo(c,sal,540)
badge(c,x+20,y+20,'RYNEK WTÓRNY')
ctext(d,y+h+50,'470 000 zł',F(SERIF,90),LGOLD)
ctext(d,y+h+175,'ul. Andrzeja Struga',F(SANSB,46),WHITE)
ctext(d,y+h+240,'Wrocław – Kleczków',F(SANS,42),WHITE)
c.save(f'{OUT}/01.png')
def ps(n,im,t,sub):
    c=base(im); chrome(c); d=ImageDraw.Draw(c)
    r=min(1000/im.width,1000/im.height); ph=int(im.height*r)
    top=260+(H-170-260-(110+ph+60+62*len(sub)))//2
    ctext(d,top,t,F(SERIF,62),LGOLD); x,y,w,h=photo(c,im,top+120)
    yy=y+h+50
    for line in sub: ctext(d,yy,line,F(SANS,40),WHITE); yy+=62
    c.save(f'{OUT}/{n:02d}.png')
ps(2,sal,'Salon z aneksem kuchennym',['Miejsce na część wypoczynkową','i jadalnianą'])
ps(3,kit,'Kuchnia w zabudowie',['Płyta gazowa, piekarnik, lodówka'])
ps(4,roomA,'Funkcjonalny układ',['Jasne, ustawne wnętrze'])
ps(5,roomB,'Oddzielny drugi pokój',['Sypialnia lub gabinet do pracy zdalnej','Pojemna szafa w zabudowie'])
ps(6,bath,'Gotowa łazienka',['Kabina prysznicowa, umywalka z szafką','Miejsce na pralkę'])
ps(7,area,'Kleczków – blisko centrum',['Tramwaje, autobusy i kolej','w pobliżu'])
list_slide(8,'Najważniejsze dane',[
 ('Cena: 470 000 zł',['11 190 zł/m²']),('Powierzchnia: 42 m²',[]),('2 pokoje',['salon z aneksem kuchennym']),
 ('Piętro: 2 z 4',['kamienica']),('Gotowa łazienka',[]),('Kuchnia w zabudowie',[]),
 ('Ogrzewanie elektryczne',['z możliwością przerobienia na gazowe'])],sal)
list_slide(9,'Co zyskują Państwo',[
 ('Gotowa łazienka',['bez najdroższych prac remontowych']),
 ('Oddzielny drugi pokój',['sypialnia lub gabinet']),
 ('Pojemna szafa w zabudowie',['więcej miejsca bez dodatkowych mebli']),
 ('Świetna komunikacja',['tramwaj Kleczkowska, Dworzec Nadodrze']),
 ('Zrewitalizowane podwórze',['boisko i plac zabaw']),
 ('Potencjał pod wynajem',['dla singla lub pary']),
 ('Niewielki zakres prac',['głównie odświeżenie i doposażenie'])],kit)
end_card(f'{OUT}/10.png', sys.argv[2])
