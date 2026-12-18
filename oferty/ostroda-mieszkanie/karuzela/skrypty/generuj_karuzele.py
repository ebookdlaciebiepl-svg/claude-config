# Karuzela IG/FB „hook + korzyści” – mieszkanie na sprzedaż 70,2 m², 3 pokoje + kuchnia, Ostróda, ul. 11 Listopada 13A/1.
# 8 slajdów 1080x1350 (4:5). Oprawa jak w rolce tej oferty: wyłącznie METROHOUSE (plakietka + flagi), bez spadających punktów,
# dolny pasek z portretem agenta METROHOUSE Olsztyn. Flagi: na każdym kolejnym slajdzie dochodzi jedna, od 6. slajdu komplet.
# Użycie: python3 -I generuj_karuzele.py FOTO_DIR OUT_DIR PORTRET.jpg
#   FOTO_DIR: zdjęcia od zleceniodawcy NN.jpg, PORTRET: kwadratowy portret agenta – oba poza repo.
# Silnik (tekst z asercją kontrastu >= 4,5:1, panele, kadrowanie): oferty/murarska/kampania/skrypty/generuj_kampanie.py.
# Odległości: OpenStreetMap (Nominatim), linia prosta od budynku 11 Listopada 13A (53.69975, 19.95588) – źródła w ../opis.md.
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../murarska/kampania/skrypty'))
import generuj_kampanie as g
import qrcode
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ZOLTY = (255, 205, 0)
g.GOLD = g.GOLD_L = g.GOLD_D = ZOLTY                                                  # żółty #FFCD00 zamiast dawnego złota
WASKI = lambda s: ImageFont.truetype(f'{g.FD}/barlow-condensed-900-italic.ttf', s)    # hook, tytuły, dolny pasek
CIEZKI = lambda s: ImageFont.truetype(f'{g.FD}/montserrat-900.ttf', s)                # liczby, telefon, pigułka
W, H, PG, PD = 1080, 1350, 190, 1240   # górny pasek 0..189, dolny od 1240 (jak posty 4:5 Bielan)
X0, X1 = 60, 1020                      # bezpieczny margines treści

# ---------- dane oferty 1:1 (../dane-oferty.md); ceny, piętra, roku budowy i ogrzewania nie podano – nie ma ich tutaj ----------
ADRES, M2P = 'Ostróda, ul. 11 Listopada 13A/1', '70,2 m² · 3 pokoje + kuchnia'
OSOBA, ROLA, TEL, TEL_URI, EMAIL = 'Dariusz Jastrzębowski', 'Agent · METROHOUSE Olsztyn', '781 768 036', 'tel:+48781768036', 'djastrzebowski@metrohouse.pl'
BIURO = ('Biuro METROHOUSE Olsztyn: ul. 11 Listopada 13, Olsztyn', 'BIURO OLSZTYN: UL. 11 LISTOPADA 13')   # zawsze podpisane jako biuro
ETYKIETA = 'NA SPRZEDAŻ'
STOPKA_OSM = 'Odległości w linii prostej, w przybliżeniu – wg OpenStreetMap'

# slajdy ze zdjęciem: (nr zdjęcia, kadr fx, fy, nadtytuł, tytuł, linie) – podpis w dolnej części kadru
FOTO = [
    ('16', 0.5, 1.0, 'MIESZKANIE DO WPROWADZENIA', 'WYSTARCZY WSTAWIĆ MEBLE', [(M2P, CIEZKI, 46, g.WHITE), (ADRES, g.SANSB, 38, g.LIGHT)]),
    ('15', 0.5, 0.5, None, 'MIEJSCE DLA RODZINY', [(M2P, CIEZKI, 46, g.WHITE), ('Jasne pokoje, salon z kominkiem', g.SANS, 38, g.LIGHT)]),
    ('11', 0.5, 0.5, None, 'ODNOWIONE I ODŚWIEŻONE', [('Praktycznie do wprowadzenia', g.SANSB, 42, g.WHITE)]),
    ('09', 0.5, 0.5, None, 'BEZ REMONTU NA START', [('Wystarczy wstawić meble', g.SANSB, 42, g.WHITE)]),
]
# slajdy z listą: (zdjęcie tła, tytuł, podtytuł, wiersze (opis, wartość), stopka)
LISTY = [
    ('13', 'JEZIORO I CENTRUM OBOK', ADRES,
     [('Jezioro Drwęckie – brzeg', 'ok. 200 m'), ('Molo nad jeziorem', 'ok. 400 m'), ('Dworzec kolejowy Ostróda', 'ok. 400 m'), ('Zamek krzyżacki', 'ok. 500 m')], STOPKA_OSM),
    ('15', 'SZKOŁA, SKLEPY I APTEKA BLISKO', 'W okolicy mieszkania',
     [('Galeria Mazurska', 'ok. 100 m'), ('Apteka', 'ok. 200 m'), ('Plac zabaw', 'ok. 300 m'), ('Szkoła Podstawowa nr 4', 'ok. 450 m'),
      ('Supermarket', 'ok. 500 m'), ('Przychodnia', 'ok. 600 m'), ('Przedszkole', 'ok. 700 m')], STOPKA_OSM),
    ('14', 'OSTRÓDA – MIASTO NAD JEZIOREM', 'Województwo warmińsko-mazurskie',
     [('Jezioro Drwęckie', 'w mieście'), ('Kanał Elbląski', 'Ostróda–Elbląg'), ('Węzeł S7 „Ostróda Południe”', 'ok. 3,3 km'), ('Olsztyn', 'ok. 35 km')], STOPKA_OSM),
]
CTA = ('ZAPRASZAMY NA OGLĄDANIE', 'Prosimy o kontakt · o cenę prosimy pytać agenta')
N = len(FOTO) + len(LISTY) + 1

# Kontrola treści: tylko liczby z danych oferty, telefonu i policzonych odległości; pełny adres mieszkania; biuro podpisane; bez dawnej marki i obcego numeru
TXT = ' | '.join([' | '.join([f[3] or '', f[4]] + [l[0] for l in f[5]]) for f in FOTO] + [' | '.join([l[1], l[2], l[4]] + [' '.join(r) for r in l[3]]) for l in LISTY]
                 + list(CTA) + [ADRES, M2P, OSOBA, ROLA, TEL, EMAIL])
assert set(re.findall(r'\d+', TXT)) == {'70', '2', '3', '11', '13', '1', '781', '768', '036', '200', '400', '500', '100', '300', '450', '600', '700', '4', '7', '35'}, TXT
assert set(re.findall(r'Listopada \S+', TXT)) == {'Listopada 13A/1'} and all(b.startswith(('Biuro', 'BIURO')) for b in BIURO)
assert 'bez stresu' not in (TXT + ''.join(BIURO)).lower() and '570' not in TXT and 'zł' not in TXT and TEL_URI == 'tel:+48' + TEL.replace(' ', '')

# ---------- oprawa: tylko METROHOUSE (pliki bez zmiany kolorów i proporcji) + portret agenta ----------
def _wez(p): return Image.open(f'{g.REPO}/assets/{p}').convert('RGB')
PLAK = _wez('baner/metrohouse-gwiazdki.png')
FLAGI = [_wez(f'flagi/{n}.png') for n in ('pl', 'uk', 'ua', 'kr', 'it', 'cn')]
TLO = PLAK.getpixel((0, 0))   # czerń plików Metrohouse (#0A0A0C) – paski bez szwów

def portret(d, ramka):
    im = Image.open(sys.argv[3]).convert('RGB'); assert im.width == im.height, 'portret musi być kwadratem'
    k = d + 2 * ramka; out = Image.new('RGBA', (k, k), (0, 0, 0, 0))
    out.paste(Image.new('RGB', (k, k), ZOLTY), (0, 0), g.rmask(k, k, k / 2))
    out.paste(im.resize((d, d), Image.LANCZOS), (ramka, ramka), g.rmask(d, d, d / 2))
    return out

def qr_tel():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2); q.add_data(TEL_URI); q.make()
    return q.make_image().convert('RGB')

def foto(n, w, h, fx=0.5, fy=0.5):
    return ImageEnhance.Brightness(g.warm(g.cover(g.src(n), w, h, fx, fy), True)).enhance(1.05)   # ten sam preset co w rolce

def oprawa(img, nr):
    """Górny pasek (flagi 1..6 + plakietka), pigułka kategorii, licznik slajdów, dolny pasek z portretem i kontaktem agenta."""
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, PG - 1), fill=TLO); img.paste(PLAK, (732, 18))
    for i, fl in enumerate(FLAGI[:min(nr, 6)]): img.paste(fl, (42 + 91 * i, 44))
    f = CIEZKI(30); pw = round(d.textlength(ETYKIETA, font=f)) + 60
    d.rounded_rectangle((40, PG + 20, 40 + pw, PG + 78), 29, fill=ZOLTY)
    g.text(img, (40 + pw / 2, PG + 49), ETYKIETA, f, g.BLACK, 'mm')
    g.panel(img, (940, PG + 20, 1040, PG + 78), 0.86, 29)
    g.text(img, (990, PG + 49), f'{nr}/{N}', g.SANSB(28), g.WHITE, 'mm')
    d = ImageDraw.Draw(img)
    d.rectangle((0, PD, W, H), fill=TLO); d.rectangle((0, PD, W, PD + 4), fill=ZOLTY)
    p = portret(84, 4); img.alpha_composite(p, (40, PD + 12))
    s = f'{OSOBA} · METROHOUSE Olsztyn'.upper()
    g.text(img, (150, PD + 50), s, g.fit(s, WASKI, 40, 880), g.WHITE, 'ls')
    g.text(img, (150, PD + 98), TEL, WASKI(48), ZOLTY, 'ls')
    g.text(img, (1034, PD + 98), BIURO[1], g.fit(BIURO[1], WASKI, 34, 560), g.LIGHT, 'rs')
    assert all(b[0] >= 40 and b[2] <= 1040 and b[3] <= H - 8 for b in g.BOXES), [b for b in g.BOXES if b[0] < 40 or b[2] > 1040]
    return img.convert('RGB')

def nowy(): g.BOXES.clear(); return Image.new('RGBA', (W, H), TLO + (255,))

def slajd_foto(nr, n, fx, fy, nad, tytul, linie):
    img = nowy(); img.paste(foto(n, W, PD - PG, fx, fy), (0, PG))
    h = 190 + 62 * len(linie) + (48 if nad else 0)
    top = PD - 40 - h
    g.panel(img, (X0, top, X1, top + h), 0.86, 24, ZOLTY + (255,))
    y = top + 22
    if nad: g.text(img, (W / 2, y), nad, CIEZKI(30), g.WHITE, 'ma'); y += 48
    g.text(img, (W / 2, y), tytul, g.fit(tytul, WASKI, 104, 880), ZOLTY, 'ma')
    g.gold_rule(img, W // 2, y + 124, 160)
    for i, (s, mk, sz, c) in enumerate(linie): g.text(img, (W / 2, y + 144 + 62 * i), s, g.fit(s, mk, sz, 880), c, 'ma')
    return oprawa(img, nr)

def slajd_lista(nr, n, tytul, pod, wiersze, stopka):
    img = nowy(); img.paste(g.dark_bg(W, PD - PG, n), (0, PG))
    g.text(img, (W / 2, 300), tytul, g.fit(tytul, WASKI, 100, 960), ZOLTY, 'ma')
    g.text(img, (W / 2, 418), pod, g.SANSB(36), g.WHITE, 'ma')
    krok = min(110, 620 // len(wiersze)); y0 = 500; y1 = y0 + krok * len(wiersze)
    g.panel(img, (X0, y0, X1, y1), 0.8, 24, ZOLTY + (255,))
    for i, (k, v) in enumerate(wiersze):
        y = y0 + krok * i + krok / 2
        if i: ImageDraw.Draw(img).line((X0 + 40, y - krok / 2, X1 - 40, y - krok / 2), fill=(90, 80, 60), width=2)
        fv = CIEZKI(38); vw = ImageDraw.Draw(img).textlength(v, font=fv)
        g.text(img, (X0 + 40, y), k, g.fit(k, g.SANSB, 36, X1 - X0 - 110 - vw), g.WHITE, 'lm')
        g.text(img, (X1 - 40, y), v, fv, ZOLTY, 'rm')
    g.text(img, (W / 2, y1 + 26), stopka, g.fit(stopka, g.SANS, 28, 960), g.LIGHT, 'ma')
    return oprawa(img, nr)

def slajd_cta(nr):
    img = nowy()
    g.text(img, (W / 2, 290), CTA[0], g.fit(CTA[0], WASKI, 100, 960), ZOLTY, 'ma')
    g.text(img, (W / 2, 408), ADRES, CIEZKI(38), g.WHITE, 'ma')
    g.text(img, (W / 2, 462), M2P, g.SANSB(34), g.LIGHT, 'ma')
    p = portret(240, 8); img.alpha_composite(p, (300 - p.width // 2, 530))
    qr = qr_tel(); k = qr.width + 20; x, y = 780 - k // 2, 530 + (p.height - k) // 2
    ImageDraw.Draw(img).rounded_rectangle((x, y, x + k, y + k), 20, fill=g.WHITE, outline=ZOLTY, width=4)
    img.paste(qr, (x + 10, y + 10))
    g.text(img, (780, y + k + 10), 'Zadzwoń', g.SANSB(32), ZOLTY, 'ma')
    g.text(img, (W / 2, 836), OSOBA, g.SANSB(54), g.WHITE, 'ma')
    g.text(img, (W / 2, 906), ROLA, g.SANS(32), g.LIGHT, 'ma')
    f = CIEZKI(62); s = 'tel. ' + TEL; bw = ImageDraw.Draw(img).textlength(s, font=f) + 100
    ImageDraw.Draw(img).rounded_rectangle((W / 2 - bw / 2, 960, W / 2 + bw / 2, 1062), 51, fill=ZOLTY)
    g.text(img, (W / 2, 1011), s, f, g.BLACK, 'mm')
    g.text(img, (W / 2, 1078), EMAIL, g.SANSB(34), g.WHITE, 'ma')
    g.text(img, (W / 2, 1128), BIURO[0], g.fit(BIURO[0], g.SANS, 30, 960), g.LIGHT, 'ma')
    g.text(img, (W / 2, 1178), CTA[1], g.fit(CTA[1], g.SANSB, 30, 960), ZOLTY, 'ma')
    return oprawa(img, nr)

if __name__ == '__main__':
    import cv2
    os.makedirs(g.OUT, exist_ok=True)
    slajdy = [slajd_foto(i + 1, *f) for i, f in enumerate(FOTO)] + [slajd_lista(len(FOTO) + i + 1, *l) for i, l in enumerate(LISTY)] + [slajd_cta(N)]
    for i, s in enumerate(slajdy, 1):
        assert s.size == (W, H); s.save(f'{g.OUT}/slajd-{i:02d}.jpg', quality=93, subsampling=0)
    assert cv2.QRCodeDetector().detectAndDecode(cv2.imread(f'{g.OUT}/slajd-{N:02d}.jpg'))[0] == TEL_URI, 'kod QR nie dekoduje się do numeru agenta'
    print(f'karuzela: {N} slajdów; najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})')
