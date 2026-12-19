import sys
from common import *
OUT=sys.argv[1]
liv0=load('16.webp'); liv1=load('15.webp'); bed0=load('9.webp',(75,5,905,485)); bed1=load('17.webp')
kit0=load('10.webp'); kit1=load('11.webp'); bat0=load('13.webp'); bat1=load('12.webp')
p2=load('14.webp'); p3=load('8.webp')

# 1 hook
c=base(liv1); chrome(c); d=ImageDraw.Draw(c)
x,y,w,h=photo(c,liv1,620)
badge(c,x+20,y+20,'RYNEK WTÓRNY')
ctext(d,300,'Mieszkanie z potencjałem',F(SERIF,62),LGOLD)
ctext(d,400,'2 pokoje · 53 m²',F(SERIF,84),WHITE)
ctext(d,y+h+60,'ul. Kościuszki, Wrocław',F(SANSB,50),LGOLD)
ctext(d,y+h+140,'Zobaczą Państwo, jak może wyglądać',F(SANS,40),WHITE)
ctext(d,y+h+195,'po odświeżeniu',F(SANS,40),WHITE)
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
c=base(p3); chrome(c); d=ImageDraw.Draw(c); ctext(d,300,'Układ mieszkania',F(SERIF,64),LGOLD)
_,_,_,h1=photo(c,p2,420,1000,580); _,y2,_,h2=photo(c,p3,420+h1+40,1000,580)
ctext(d,y2+h2+40,'Dwa oddzielne pokoje · rzut poglądowy',F(SANS,36),WHITE)
c.save(f'{OUT}/10.png')
list_slide(11,'Najważniejsze dane',[
 ('Powierzchnia: 53 m²',[]),('2 oddzielne pokoje',[]),('Oddzielna kuchnia z oknem',[]),
 ('Piętro: 2 z 3',[]),('Czynsz: 600 zł',['z funduszem remontowym']),
 ('Rynek wtórny',['do odświeżenia']),('ul. Kościuszki, Wrocław',[])],liv0)
list_slide(12,'Co zyskują Państwo',[
 ('Lokalizacja blisko centrum',['ul. Kościuszki we Wrocławiu']),
 ('Niskie opłaty',['600 zł czynszu z funduszem remontowym']),
 ('Oddzielna kuchnia',['osobne pomieszczenie z oknem,','4,50 × 2,20 m']),
 ('Funkcjonalny układ',['2 oddzielne pokoje, łazienka z oknem']),
 ('Kameralny budynek',['2. piętro z 3']),
 ('Wnętrze po Państwa myśli',['odświeżenie i meble','według własnego gustu']),
 ('Od ręki',['rynek wtórny – bez czekania na budowę'])],kit1)
end_card(f'{OUT}/13.png', sys.argv[2])
