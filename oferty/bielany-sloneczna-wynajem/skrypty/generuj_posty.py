# Dwa posty 4:5 (1080x1350) – dom na wynajem, Bielany Wrocławskie, ul. Słoneczna (oferta Metrohouse WDFEJY463).
# Post 1: hero z ceną; post 2: „Co oferuje ten dom?” – kolaż, atuty, warunki, kod QR do WhatsApp.
# Użycie: python3 -I generuj_posty.py FOTO_DIR OUT_DIR   (FOTO_DIR: zdjęcia z ogłoszenia NN.jpg – poza repo)
# Oprawa wg assets/wzory/post-wzor-styl-1.jpg; elementy marki i helpery z generuj_rolke.py (ten sam górny pasek co w rolce).
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generuj_rolke as r
from PIL import Image, ImageDraw
g = r.g
W, H, PG, PD = 1080, 1350, 190, 1240   # górny pasek 0..189 (elementy 20 px wyżej niż w rolce), dolny od 1240
ADRES, TEL = r.ADRES, r.TEL

def oprawa(img):
    """Górny pasek (ikona, komplet flag, plakietka Metrohouse z gwiazdkami), pigułka „WYNAJEM”, dolny pasek bez logo + portret."""
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, PG - 1), fill=r.TLO); img.paste(r.IKONA, (42, 25)); img.paste(r.PLAK, (732, 18))
    for fl, x in zip(r.FLAGI, r.FLAGI_X): img.paste(fl, (x, 44))
    f = r.CIEZKI(30); pw = round(d.textlength(r.ETYKIETA, font=f)) + 60
    d.rounded_rectangle((40, PG + 20, 40 + pw, PG + 78), 29, fill=g.GOLD)
    g.text(img, (40 + pw / 2, PG + 49), r.ETYKIETA, f, g.BLACK, 'mm')
    d.rectangle((0, PD, W, H), fill=r.TLO); d.rectangle((0, PD, W, PD + 4), fill=g.GOLD)
    d.text((50, PD + 52), 'MACIEJ STYCZEK · METROHOUSE WROCŁAW', font=r.WASKI(40), fill=g.WHITE, anchor='ls')
    d.text((50, PD + 100), TEL, font=r.WASKI(48), fill=g.GOLD, anchor='ls')
    img.paste(r._wez('portret/maciej-styczek.jpg', 100), (W - 40 - 100, PD + 8))
    return img

def foto(n, w, h, fx=0.5, fy=0.5): return g.warm(g.cover(g.src(n), w, h, fx, fy), True)

P1 = dict(tytul='DOM DO WYNAJĘCIA', cena='7 000 zł miesięcznie', media='+ opłaty i media 1 200 zł miesięcznie',
          kafle=['201 m²', '4 pokoje', 'działka 455 m²', 'garaż'], dost='Dostępny od 15.12.2026 r.', cta='Zapraszam na prezentację – ' + TEL)
def post1():
    img = Image.new('RGB', (W, H), r.TLO); d = ImageDraw.Draw(img)
    img.paste(foto('01', W, 510, 0.5, 0.45), (0, PG)); d.rectangle((0, PG + 508, W, PG + 511), fill=g.GOLD)
    g.text(img, (W / 2, 696), P1['tytul'], g.fit(P1['tytul'], r.WASKI, 112, 960), g.GOLD, 'ma')
    g.text(img, (W / 2, 838), ADRES, r.CIEZKI(36), g.WHITE, 'ma')
    d.rounded_rectangle((60, 892, 1020, 1032), 28, fill=g.GOLD)   # blok cenowy
    g.text(img, (W / 2, 902), P1['cena'], r.CIEZKI(66), g.BLACK, 'ma')
    g.text(img, (W / 2, 984), P1['media'], g.SANSB(28), g.BLACK, 'ma')
    kw = (960 - 3 * 16) / 4
    for i, s in enumerate(P1['kafle']):
        x = 60 + i * (kw + 16); d.rounded_rectangle((x, 1050, x + kw, 1120), 16, outline=g.GOLD, width=3)
        g.text(img, (x + kw / 2, 1085), s, g.fit(s, g.SANSB, 30, kw - 20), g.WHITE, 'mm')
    g.text(img, (W / 2, 1140), P1['dost'], g.SANSB(34), g.WHITE, 'ma')
    g.text(img, (W / 2, 1186), P1['cta'], g.SANSB(34), g.GOLD, 'ma')
    return oprawa(img)

P2 = dict(tytul='CO OFERUJE TEN DOM?', kolaz=[('03', 'SALON Z JADALNIĄ', 0.5), ('04', 'KUCHNIA', 0.6), ('09', 'KOMINEK', 0.75), ('17', 'OGRÓD', 0.5)],
          atuty=['Pełne umeblowanie i sprzęt AGD', 'Klimatyzacja i kominek', 'Ogrzewanie gazowe', 'Ogród z altaną, taras, garaż', 'Zamknięte osiedle'],
          warunki=['Kaucja 12 000 zł · najem okazjonalny', 'minimum 12 miesięcy · od 15.12.2026 r.'])
def post2():
    img = Image.new('RGB', (W, H), r.TLO); d = ImageDraw.Draw(img)
    g.text(img, (W / 2, 268), P2['tytul'], g.fit(P2['tytul'], r.WASKI, 100, 960), g.GOLD, 'ma')
    for i, (n, lab, fx) in enumerate(P2['kolaz']):   # kolaż 2x2 w żółtych ramkach
        x, y = 60 + (i % 2) * 490, 380 + (i // 2) * 245
        img.paste(foto(n, 470, 230, fx), (x, y)); g.gold_frame(img, (x, y, x + 469, y + 229), 4)
        ov = img.convert('RGBA'); g.pill(ov, x + 12, y + 12, lab, g.SANSB(22), 'ai'); img.paste(ov.convert('RGB'))
    d = ImageDraw.Draw(img)
    for i, s in enumerate(P2['atuty']):
        y = 900 + 44 * i; d.ellipse((60, y - 7, 74, y + 7), fill=g.GOLD); g.text(img, (92, y), s, g.SANS(30), g.WHITE, 'lm')
    for i, s in enumerate(P2['warunki']): g.text(img, (60, 1118 + 42 * i), s, g.fit(s, g.SANSB, 28, 620), g.GOLD, 'la')
    qr = r._wez('qr/whatsapp-572518617.png'); n = qr.width // 10; qr = qr.resize((n * 8, n * 8), Image.NEAREST)   # 8 px na moduł, ostre krawędzie
    k = qr.width + 20; x, y = 1020 - k, 874
    d.rounded_rectangle((x, y, x + k, y + k), 20, fill=g.WHITE, outline=g.GOLD, width=4); img.paste(qr, (x + 10, y + 10))
    g.text(img, (x + k / 2, y + k + 8), 'Napisz na WhatsApp', g.SANSB(28), g.GOLD, 'ma')
    return oprawa(img)

# Kontrola: tylko liczby z ogłoszenia, bez numeru domu
TXT = ' | '.join([str(v) for v in P1.values()] + P2['atuty'] + P2['warunki'])
assert set(re.findall(r'\d+', TXT)) <= {'7', '000', '1', '200', '201', '4', '455', '15', '12', '2026', '572', '518', '617'}, TXT
assert not re.search(r'Słoneczna \d', TXT + ADRES)

if __name__ == '__main__':
    os.makedirs(g.OUT, exist_ok=True)
    for i, p in enumerate((post1(), post2()), 1):
        assert p.size == (W, H); p.save(f'{g.OUT}/post-{i}-wynajem.jpg', quality=93)
    print(f'posty: 2; najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})')
