# Szkic rzutu mieszkania – ul. Murarska (wersja robocza do weryfikacji przez właściciela).
# Użycie: python3 -I generuj_plan.py   -> plan-mieszkania-szkic.jpg + .pdf w katalogu skryptu.
# Układ współrzędnych w metrach (wymiary wnętrz), x w prawo, y w górę; linia drzwi wejściowych y=0.
# Pomieszczenia rozsunięte o grubość ścian działowych. Po odpowiedziach właściciela poprawiaj sekcję PARAMETRY.
import math
import os
from PIL import Image, ImageDraw, ImageFont

# ======================= PARAMETRY =======================
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', '..', 'assets', 'fonty')
OUT = os.path.join(HERE, 'plan-mieszkania-szkic')
WYSOKOSC = 2.42
ZEWN = 0.28              # ściany zewnętrzne – grubość poglądowa
DZ = 0.10                # ściany działowe (od właściciela)
COFNIECIE = 3.30         # o ile salon zaczyna się przed linią wejścia (ok.)

KORYTARZ = (0.0, 0.0, 1.32, 4.25)                               # x0, y0, x1, y1
XL = -DZ - 3.52                                                 # wspólne lico ściany okiennej lewej elewacji
SALON = (XL, -COFNIECIE, -DZ, -COFNIECIE + 4.24)                # część przy korytarzu (wnętrze 3,52 od okna)
SALON_USKOK = (-DZ, -COFNIECIE, XL + 3.70, -DZ)                 # ZAŁOŻENIE: salon 3,70 – o 0,18 głębszy przy klatce
POKOJ1 = (XL, SALON[3] + DZ, -DZ, SALON[3] + DZ + 3.60)         # 3,52 do okna × 3,60 wzdłuż korytarza (do potw.)
WNEKA = (SALON_USKOK[2] - 0.71, SALON[1], SALON_USKOK[2], SALON[1] + 2.90)  # ZAŁOŻENIE: wnęka z szafą 2,90 × 0,71
XP = 1.32 + DZ                                                  # lico prawych pomieszczeń
LAZ_WASKA = (XP, 0.43, XP + 1.11, 1.47)                         # 1,11 × 1,04
XR = XP + 2.31                                                  # wspólne lico ściany okiennej prawej elewacji (kuchnia 2,30 – różnicę 0,01 pomijamy)
LAZ_SZEROKA = (XP + 1.11, 0.0, XR, 1.47)                        # 1,20 × 1,47; ZAŁOŻENIE: rozszerzenie w stronę wejścia
KUCHNIA = (XP, 1.47 + DZ, XR, 1.47 + DZ + 2.94)
SZAFA_KOR = (0.0, 3.65, 1.32, 4.25)                             # ZAŁOŻENIE: zabudowa na końcu korytarza, gł. ok. 0,60

# drzwi: (oś ściany 'x'|'y', lico ściany od strony korytarza, grubość ze znakiem (w stronę pomieszczenia),
#         od, do, zawias 'a'|'b' (mniejsza/większa współrzędna), czy położenie pewne)
DRZWI = [
    ('y', 0.0, -ZEWN, 0.26, 1.06, 'a', True),                   # wejście 0,80 – otwierane do korytarza
    ('x', 0.0, -DZ, 0.14, 0.84, 'b', True),                     # salon 0,70 – tuż przy wejściu
    ('x', 0.0, -DZ, 1.10, 1.90, 'b', False),                    # pokój 1 0,80 – naprzeciw łazienki (zdjęcia)
    ('x', 1.32, DZ, 0.45, 1.05, 'a', True),                     # łazienka 0,60
    ('x', 1.32, DZ, 2.85, 3.65, 'b', False),                    # kuchnia 0,80 – drzwi z matową szybą przed szafą
]
# okna: (x lica wewn., y0, y1, zewnątrz +1/-1, czy założenie)
OKNA = [
    (SALON[0], SALON[1], SALON[3], -1, False),                  # salon 4,24, parapet 0,91
    (POKOJ1[0], POKOJ1[1], POKOJ1[3], -1, False),               # pokój 1 3,52, parapet 0,91
    (LAZ_SZEROKA[2], 1.47 - 0.10 - 0.80, 1.47 - 0.10, +1, False),  # łazienka ok. 0,80 (zdjęcie)
    (KUCHNIA[2], KUCHNIA[1] + 0.10, KUCHNIA[1] + 2.10, +1, True),  # kuchnia 2,00 – bliżej zlewu (zdjęcia)
]
# łazienka (zdjęcie od drzwi): wanna wzdłuż ściany z oknem, WC i umywalka przy lewej ścianie, grzejnik po prawej
WANNA = (LAZ_SZEROKA[2] - 0.70, 0.0, LAZ_SZEROKA[2], 1.47)
WC = (LAZ_WASKA[0] + 0.55, 1.47 - 0.62, LAZ_WASKA[0] + 0.93, 1.47)
UMYWALKA = (WANNA[0] - 0.50, 1.47 - 0.32, WANNA[0] - 0.08, 1.47)
GRZEJNIK = (WANNA[0] - 0.55, 0.0, WANNA[0] - 0.05, 0.07)
# kuchnia (zdjęcia): po prawej od drzwi zlew, kuchenka, kocioł; po lewej szafki + lodówka; stolik pod oknem
KX1, KY0, KY1 = KUCHNIA[2], KUCHNIA[1], KUCHNIA[3]
ZLEW = (KX1 - 0.80, KY0, KX1, KY0 + 0.60)
KUCHENKA = (KX1 - 1.35, KY0, KX1 - 0.80, KY0 + 0.60)
KOCIOL = (KX1 - 1.85, KY0, KX1 - 1.40, KY0 + 0.35)
SZAFKI = (XP + 0.10, KY1 - 0.60, KX1 - 0.95, KY1)
LODOWKA = (KX1 - 0.95, KY1 - 0.65, KX1 - 0.35, KY1)
STOLIK = (KX1 - 0.55, 2.55, KX1, 3.15)

W = H = 2400
S = 160                  # px na metr
X0, Y0 = 1235, 1177      # położenie punktu (0,0) na obrazie
TLO, CZERN, ZLOTO = (251, 248, 241), (20, 12, 12), (206, 168, 82)
SZARY, ZALOZ, ZLOTO_T = (140, 132, 124), (176, 74, 46), (150, 116, 40)
MEBEL = (238, 231, 216)
# =========================================================

F = lambda n, s: ImageFont.truetype(os.path.join(FONTS, n + '.ttf'), s)
SERIF, SANS, SANSB = (lambda s: F('cormorant-garamond-700', s)), (lambda s: F('montserrat-500', s)), (lambda s: F('montserrat-700', s))
P = lambda x, y: (round(X0 + x * S), round(Y0 - y * S))
num = lambda v: f'{v:.2f}'.replace('.', ',')
pole = lambda r: (r[2] - r[0]) * (r[3] - r[1])
srodek = lambda r: P((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)

img = Image.new('RGB', (W, H), TLO)
d = ImageDraw.Draw(img)

def rect(r, fill=None, outline=None, width=1, grow=0.0):
    d.rectangle([P(r[0] - grow, r[3] + grow), P(r[2] + grow, r[1] - grow)], fill=fill, outline=outline, width=width)

def dashed(p, q, color, width=4, dash=18, gap=12):
    (x1, y1), (x2, y2) = p, q
    L = max(abs(x2 - x1), abs(y2 - y1))
    t = 0
    while t < L:
        e = min(t + dash, L)
        d.line([(x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L), (x1 + (x2 - x1) * e / L, y1 + (y2 - y1) * e / L)], fill=color, width=width)
        t += dash + gap

def dashed_rect(r, color=ZALOZ, width=4):
    a, b, c, e = P(r[0], r[3]), P(r[2], r[3]), P(r[2], r[1]), P(r[0], r[1])
    for p, q in ((a, b), (b, c), (c, e), (e, a)):
        dashed(p, q, color, width)

def text(xy, s, font, fill=CZERN, anchor='mm'):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def znacznik(xy, n, r=20):
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=ZALOZ)
    text((x, y + 1), str(n), SANSB(24 if r >= 20 else 20), fill=TLO)

def mebel(r, label=None, fs=18, krzyz=False):
    rect(r, fill=MEBEL, outline=SZARY, width=3)
    if krzyz:
        d.line([P(r[0], r[1]), P(r[2], r[3])], fill=SZARY, width=2)
        d.line([P(r[0], r[3]), P(r[2], r[1])], fill=SZARY, width=2)
    if label:
        text(srodek(r), label, SANSB(fs), fill=SZARY)

POMIESZCZENIA = [KORYTARZ, SALON, SALON_USKOK, POKOJ1, LAZ_WASKA, LAZ_SZEROKA, KUCHNIA]
# 1) ściany: obrysy powiększone o ZEWN na ciemno, potem wnętrza; szczeliny DZ zostają ciemne = ściany działowe
for r in POMIESZCZENIA:
    rect(r, fill=CZERN, grow=ZEWN)
for r in POMIESZCZENIA:
    rect(r, fill=TLO)
NIEZNANY = (XP, 0.0, LAZ_SZEROKA[0], 0.43 - DZ)                 # nieokreślone miejsce przy łazience
rect(NIEZNANY, fill=(226, 220, 210))
rect((0.0, -3.0, 1.32, -ZEWN), fill=TLO)                        # klatka schodowa (poza mieszkaniem)

# 2) okna: przerwa w ścianie + podwójna linia (czerwona = położenie orientacyjne)
for x, y0, y1, out, zal in OKNA:
    xa, xb = sorted((x, x + out * ZEWN))
    rect((xa, y0, xb, y1), fill=TLO)
    for f in (0.3, 0.7):
        xx = xa + f * ZEWN
        d.line([P(xx, y0), P(xx, y1)], fill=ZALOZ if zal else ZLOTO, width=5)
    for yy in (y0, y1):
        d.line([P(xa, yy), P(xb, yy)], fill=CZERN, width=4)

# 3) drzwi: przerwa, skrzydło otwarte pod 90°, łuk do pozycji zamkniętej
def kat(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360

for os_, c, g, a, b, zaw, pewne in DRZWI:
    w = b - a
    h, o = (a, b) if zaw == 'a' else (b, a)
    lo, hi = sorted((c, c + g))
    if os_ == 'y':                                              # wejście: otwierane do korytarza (w górę)
        rect((a, lo - 0.01, b, hi + 0.01), fill=TLO)
        hinge, leaf, free = P(h, c), P(h, c + w), P(o, c)
    else:                                                       # do pomieszczenia, zawias przy licu od strony pokoju
        rect((lo - 0.01, a, hi + 0.01, b), fill=TLO)
        k, c2 = (1 if g > 0 else -1), c + g
        hinge, leaf, free = P(c2, h), P(c2 + k * w, h), P(c2, o)
    a1, a2 = kat(hinge, leaf), kat(hinge, free)
    st = a1 if (a2 - a1) % 360 == 90 else a2
    r = round(w * S)
    d.arc([hinge[0] - r, hinge[1] - r, hinge[0] + r, hinge[1] + r], st, st + 90, fill=SZARY if pewne else ZALOZ, width=3)
    d.line([hinge, leaf], fill=CZERN, width=6)

# 4) wyposażenie
rect(WNEKA, fill=TLO)
mebel((WNEKA[0] + 0.05, WNEKA[1] + 0.05, WNEKA[2] - 0.05, WNEKA[3] - 0.05), krzyz=True)
text(srodek(WNEKA), 'SZAFA', SANSB(18), fill=SZARY)
dashed_rect(WNEKA)
dashed_rect(SALON_USKOK)
mebel(SZAFA_KOR, 'szafa')
dashed_rect(SZAFA_KOR)
# łazienka
rect(WANNA, fill=MEBEL, outline=CZERN, width=3)
rect((WANNA[0] + 0.07, WANNA[1] + 0.08, WANNA[2] - 0.07, WANNA[3] - 0.08), outline=SZARY, width=2)
cx, cy = P((WANNA[0] + WANNA[2]) / 2, WANNA[3] - 0.25)
d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=SZARY, width=2)
text(srodek(WANNA), 'wanna', SANSB(17), fill=SZARY)
rect(WC, fill=MEBEL, outline=SZARY, width=3)                    # zbiornik + miska
x0, ytop = P(WC[0], WC[3])[0], P(0, WC[3])[1]
x1 = P(WC[2], 0)[0]
d.rectangle([x0, ytop, x1, ytop + round(0.17 * S)], fill=MEBEL, outline=SZARY, width=3)
d.ellipse([x0 + 5, ytop + round(0.17 * S), x1 - 5, P(0, WC[1])[1]], fill=MEBEL, outline=SZARY, width=3)
d.rectangle([x0 + 2, ytop + round(0.17 * S) + 2, x1 - 2, ytop + round(0.17 * S) + 4], fill=SZARY)
text((round((x0 + x1) / 2), P(0, WC[1])[1] + 16), 'WC', SANSB(16), fill=SZARY)
mebel(UMYWALKA)
d.ellipse([P(UMYWALKA[0] + 0.06, UMYWALKA[3] - 0.04), P(UMYWALKA[2] - 0.06, UMYWALKA[1] + 0.05)], outline=SZARY, width=2)
text((srodek(UMYWALKA)[0], P(0, UMYWALKA[1])[1] + 14), 'umywalka', SANS(15), fill=SZARY)
rect(GRZEJNIK, fill=SZARY)
text((srodek(GRZEJNIK)[0], P(0, GRZEJNIK[3])[1] - 13), 'grzejnik', SANS(15), fill=SZARY)
# kuchnia
mebel(ZLEW)
for k in (0, 1):                                                # zlewozmywak dwukomorowy
    zx = ZLEW[0] + 0.06 + k * 0.36
    rect((zx, ZLEW[1] + 0.12, zx + 0.30, ZLEW[3] - 0.08), outline=SZARY, width=2)
mebel(KUCHENKA)
for dx, dy in ((0.15, 0.17), (0.40, 0.17), (0.15, 0.42), (0.40, 0.42)):
    x, y = P(KUCHENKA[0] + dx, KUCHENKA[1] + dy)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=SZARY, width=2)
mebel(KOCIOL, 'kocioł', fs=15)
mebel(SZAFKI, 'szafki', fs=18)
mebel(LODOWKA, 'lodówka', fs=17)
mebel(STOLIK)
text(srodek(STOLIK), 'stolik', SANS(15), fill=SZARY)
text(P((ZLEW[0] + ZLEW[2]) / 2, ZLEW[3] + 0.12), 'zlew', SANS(17), fill=SZARY)
text(P((KUCHENKA[0] + KUCHENKA[2]) / 2, KUCHENKA[3] + 0.12), 'kuchenka', SANS(17), fill=SZARY)
text(P((KOCIOL[0] + KOCIOL[2]) / 2, KOCIOL[3] + 0.11), 'gazowy', SANS(15), fill=SZARY)

# 5) powierzchnie i opisy
# powierzchnie liczone z pomiarów właściciela (nie z geometrii szkicu)
A = {
    'korytarz': 1.32 * 4.25,
    'salon': 3.70 * 4.24 - 2.90 * 0.71,
    'pokój 1': 3.52 * 3.60,
    'łazienka': 1.11 * 1.04 + 1.20 * 1.47,
    'kuchnia': 2.30 * 2.94,
}
SUMA = sum(A.values())
assert abs(SUMA - 41.6) < 0.05, SUMA
assert abs(A['salon'] - 13.63) < 0.01 and abs(A['pokój 1'] - 12.67) < 0.01 and abs(A['łazienka'] - 2.92) < 0.01
WYSTAJE = POKOJ1[3] - KORYTARZ[3]                # o ile pokój 1 wychodzi poza koniec korytarza

def opis(cx, cy, nazwa, r_pole, wym, fs=38):
    x, y = P(cx, cy)
    text((x, y - 52), nazwa, SANSB(fs))
    text((x, y + 2), f'{num(r_pole)} m²', SANSB(fs - 4), fill=ZLOTO_T)
    text((x, y + 48), wym, SANS(26), fill=SZARY)

opis(-1.95, -1.35, 'POKÓJ 2 · SALON', A['salon'], '3,70 × 4,24 − wnęka 2,90 × 0,71')
opis(-1.85, 2.95, 'POKÓJ 1', A['pokój 1'], '3,52 × 3,60')
text(P(-1.85, 2.95 - 0.55), '(do potwierdzenia: 3,60 wzdłuż korytarza)', SANS(22), fill=ZALOZ)
opis(2.72, 2.92, 'KUCHNIA', A['kuchnia'], '2,30 × 2,94', fs=30)
x, y = P(0.66, 2.35)
for i, (s, f, c) in enumerate([('KORY-', SANSB(30), CZERN), ('TARZ', SANSB(30), CZERN), (f'{num(A["korytarz"])} m²', SANSB(28), ZLOTO_T), ('1,32 × 4,25', SANS(22), SZARY)]):
    text((x, y - 60 + i * 40), s, f, fill=c)
x, y = P(1.85, -0.62)
text((x, y), 'ŁAZIENKA', SANSB(26), anchor='lm')
text((x + 150, y), f'{num(A["łazienka"])} m²', SANSB(26), fill=ZLOTO_T, anchor='lm')
text(P((NIEZNANY[0] + NIEZNANY[2]) / 2 + 0.2, 0.17), '?', SANSB(28), fill=SZARY)
text(P(1.85, -0.85), 'kształt L: 1,11 × 1,04 + 1,20 × 1,47', SANS(22), fill=SZARY, anchor='lm')
text(P(1.85, -1.05), 'szer. okna w łazience ok. 0,80', SANS(22), fill=SZARY, anchor='lm')

# 6) linie wymiarowe
def wymiar(p, q, label, off, vertical, fs=30):
    a, b = P(*p), P(*q)
    sg = 1 if off > 0 else -1
    if vertical:
        xx = a[0] + off
        for pt in (a, b):
            d.line([(pt[0] + sg * 8, pt[1]), (xx + sg * 10, pt[1])], fill=SZARY, width=2)
            d.line([(xx - 9, pt[1] + 9), (xx + 9, pt[1] - 9)], fill=CZERN, width=4)
        d.line([(xx, a[1]), (xx, b[1])], fill=CZERN, width=3)
        lbl = Image.new('RGBA', (220, 46), (0, 0, 0, 0))
        ImageDraw.Draw(lbl).text((110, 23), label, font=SANSB(fs), fill=CZERN, anchor='mm')
        lbl = lbl.rotate(90, expand=True)
        img.paste(lbl, (xx - 23 + sg * 24, (a[1] + b[1]) // 2 - 110), lbl)
    else:
        yy = a[1] + off
        for pt in (a, b):
            d.line([(pt[0], pt[1] + sg * 8), (pt[0], yy + sg * 10)], fill=SZARY, width=2)
            d.line([(pt[0] - 9, yy + 9), (pt[0] + 9, yy - 9)], fill=CZERN, width=4)
        d.line([(a[0], yy), (b[0], yy)], fill=CZERN, width=3)
        text(((a[0] + b[0]) // 2, yy + (-24 if off < 0 else 26)), label, SANSB(fs))

YT = POKOJ1[3]
wymiar((POKOJ1[0], YT), (POKOJ1[2], YT), '3,52', -100, False)
wymiar((KORYTARZ[0], YT), (KORYTARZ[2], YT), '1,32', -100, False)
wymiar((KUCHNIA[0], YT), (KUCHNIA[2], YT), '2,30', -100, False)
wymiar((SALON[0], POKOJ1[1]), (SALON[0], POKOJ1[3]), '3,60', -110, True)
wymiar((SALON[0], SALON[1]), (SALON[0], SALON[3]), '4,24', -110, True)
wymiar((LAZ_SZEROKA[2], 0.0), (LAZ_SZEROKA[2], 1.47), '1,47', 115, True)
wymiar((LAZ_SZEROKA[2], KUCHNIA[1]), (LAZ_SZEROKA[2], KUCHNIA[3]), '2,94', 115, True)
wymiar((SALON[0], SALON[1]), (SALON_USKOK[2], SALON[1]), '3,70', 100, False)
wymiar((1.32, -COFNIECIE), (1.32, 0.0), f'ok. {num(COFNIECIE)}', 40, True, fs=26)

# 7) wejście, klatka schodowa
x, y = P(0.66, -ZEWN)
d.polygon([(x, y + 14), (x - 22, y + 54), (x + 22, y + 54)], fill=ZLOTO)
d.line([(x, y + 54), (x, y + 110)], fill=ZLOTO, width=8)
text((x, y + 140), 'WEJŚCIE', SANSB(30))
text((x, y + 190), 'klatka', SANS(28), fill=SZARY)
text((x, y + 226), 'schodowa', SANS(28), fill=SZARY)

# 8) znaczniki założeń (numery jak w legendzie)
znacznik(P((WNEKA[0] + WNEKA[2]) / 2, WNEKA[3] - 0.30), 1)
znacznik(P(LAZ_SZEROKA[0] + 0.25, -0.40), 2)
znacznik(P(NIEZNANY[0] + 0.25, 0.17), 3)
znacznik(P(-0.45, 2.15), 4)
znacznik(P(XP + 0.30, 2.62), 4)
znacznik((P(1.32, 0)[0] + 64, P(0, -COFNIECIE / 2)[1] + 150), 5)
znacznik(P((SALON_USKOK[0] + SALON_USKOK[2]) / 2 - 0.35, -0.25), 8)
znacznik(P(1.12, 3.95), 6)
znacznik((P(KUCHNIA[2], 0)[0] + 66, srodek((0, OKNA[3][1], 0, OKNA[3][2]))[1]), 7)

# 9) tytuł
text((W // 2, 92), 'Mieszkanie – ul. Murarska, Wrocław · SZKIC do weryfikacji', SERIF(64))
text((W // 2, 160), f'Powierzchnia łącznie ok. {SUMA:.1f}'.replace('.', ',').replace('ok,', 'ok.') + f' m² (wg pomiarów)  ·  wysokość {num(WYSOKOSC)} m  ·  wymiary wnętrz w metrach',
     SANS(30), fill=SZARY)
d.line([(W // 2 - 160, 196), (W // 2 + 160, 196)], fill=ZLOTO, width=3)

# 10) legenda
LX, LY = 140, 1960
d.line([(LX - 20, LY - 40), (W - 120, LY - 40)], fill=(220, 212, 198), width=2)
text((LX, LY), 'LEGENDA', SANSB(28), anchor='lm')
yy = LY + 48
d.line([(LX, yy - 7), (LX + 70, yy - 7)], fill=ZLOTO, width=5)
d.line([(LX, yy + 7), (LX + 70, yy + 7)], fill=ZLOTO, width=5)
text((LX + 90, yy), 'okno (parapety: pokoje 0,91 · kuchnia 0,93 · łazienka ok. 0,90)', SANS(23), anchor='lm')
yy = LY + 92
d.line([(LX + 8, yy + 18), (LX + 8, yy - 26)], fill=CZERN, width=5)
d.arc([LX + 8 - 44, yy + 18 - 44, LX + 8 + 44, yy + 18 + 44], 270, 360, fill=SZARY, width=3)
text((LX + 90, yy), 'drzwi z kierunkiem otwierania (wejście, pokój 1, kuchnia 0,80 · salon 0,70 · łazienka 0,60)', SANS(23), anchor='lm')
yy = LY + 136
d.rectangle([LX, yy - 9, LX + 70, yy + 9], fill=CZERN)
text((LX + 90, yy), f'ściany: działowe {num(DZ)} m; zewnętrzne – grubość poglądowa', SANS(23), anchor='lm')
yy = LY + 180
dashed((LX, yy), (LX + 70, yy), ZALOZ, 5, 14, 8)
text((LX + 90, yy), 'do potwierdzenia (czerwone: okno i łuki drzwi – położenie orientacyjne):', SANSB(23), fill=ZALOZ, anchor='lm')
zal = [
    '1  wnęka z szafą 2,90 × 0,71 – w salonie przy klatce',
    '2  łazienka: rozszerzenie przy wannie w stronę wejścia',
    '3  przestrzeń między korytarzem a łazienką (?)',
    '4  drzwi pokoju 1 (naprzeciw łazienki) i kuchni',
    f'5  cofnięcie salonu ok. {num(COFNIECIE)} (wymiar orientacyjny)',
    f'6  szafa na końcu korytarza; pokój 1 dłuższy o ok. {num(WYSTAJE)}',
    '7  okno w kuchni bliżej zlewu; sprzęty wg zdjęć',
    '8  uskok salonu 0,18 przy klatce (salon 3,70, pokój 1 3,52)',
]
for i, s in enumerate(zal):
    cx_, cy_ = LX + 18 + (i // 4) * 1080, LY + 224 + (i % 4) * 38
    znacznik((cx_, cy_), s[0], r=15)
    text((cx_ + 28, cy_), s[3:], SANS(22), anchor='lm')
sx, sy = W - 140 - S, LY + 2
d.rectangle([sx, sy - 8, sx + S // 2, sy + 8], fill=CZERN)
d.rectangle([sx + S // 2, sy - 8, sx + S, sy + 8], outline=CZERN, width=3)
text((sx, sy + 30), '0', SANS(22))
text((sx + S, sy + 30), '1 m', SANS(22))
text((W // 2, H - 30), 'Szkic poglądowy na podstawie pomiarów i zdjęć – nie jest dokumentacją techniczną.', SANS(22), fill=SZARY)

img.save(OUT + '.jpg', quality=92)
img.save(OUT + '.pdf', resolution=200)
print({k: num(v) for k, v in A.items()}, 'suma', num(SUMA), '| pokój 1 poza korytarzem o', num(WYSTAJE))
