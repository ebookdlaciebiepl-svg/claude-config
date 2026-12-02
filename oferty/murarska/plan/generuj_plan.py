# Szkic rzutu mieszkania – ul. Murarska (wersja robocza do weryfikacji przez właściciela).
# Użycie: python3 -I generuj_plan.py   -> plan-mieszkania-szkic.jpg + .pdf w katalogu skryptu.
# Układ współrzędnych w metrach (wymiary wnętrz), x w prawo, y w górę; wejście na dole (y=0).
# Po odpowiedziach właściciela poprawiaj tylko sekcję PARAMETRY.
import math
import os
from PIL import Image, ImageDraw, ImageFont

# ======================= PARAMETRY =======================
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', '..', 'assets', 'fonty')
OUT = os.path.join(HERE, 'plan-mieszkania-szkic')
WYSOKOSC = 2.42
SCIANA = 0.12            # grubość ściany rysowanej NA ZEWNĄTRZ obrysu
DZIALOWA = 0.08          # grubość linii ścian działowych (uproszczenie szkicu)

KORYTARZ = (0.0, 0.0, 1.32, 4.25)                          # x0, y0, x1, y1
SALON = (-3.80, -3.51, 0.0, 0.73)
WNEKA = (-0.71, -3.51, 0.0, -0.61)                         # ZAŁOŻENIE: wnęka z szafą 2,90 × 0,71
POKOJ1 = (-3.60, 0.73, 0.0, 4.25)
LAZ_WASKA = (1.32, 0.43, 2.43, 1.47)                       # 1,11 × 1,04
LAZ_SZEROKA = (2.43, 0.0, 3.63, 1.47)                      # 1,20 × 1,47; ZAŁOŻENIE: rozszerzenie w stronę wejścia
KUCHNIA = (1.32, 1.47, 3.62, 4.41)

# drzwi: (ściana 'x'|'y', współrzędna ściany, początek, koniec, kierunek otwierania +1/-1, zawias 'a'|'b')
DRZWI = {
    'wejście': ('y', 0.0, 0.26, 1.06, +1, 'a'),
    'salon':   ('x', 0.0, 0.02, 0.72, -1, 'a'),
    'pokój 1': ('x', 0.0, 3.30, 4.10, -1, 'b'),            # położenie orientacyjne
    'łazienka': ('x', 1.32, 0.45, 1.05, +1, 'a'),
    'kuchnia': ('x', 1.32, 1.70, 2.50, +1, 'a'),           # położenie orientacyjne
}
# okna: (x ściany, y0, y1, zewnątrz +1/-1, czy założenie)
OKNA = [
    (-3.80, -3.51, 0.73, -1, False),                       # salon 4,24, parapet 0,91
    (-3.60, 0.73, 4.25, -1, False),                        # pokój 1 3,52, parapet 0,91
    (3.63, 1.47 - 0.10 - 0.80, 1.47 - 0.10, +1, True),     # łazienka 0,80 (podano 1,90) – do potwierdzenia
    (3.62, 2.94 - 1.00, 2.94 + 1.00, +1, False),           # kuchnia 2,00 wyśrodkowane, parapet 0,93
]
WANNA = (2.90, 0.05, 3.58, 1.42)

W = H = 2400
S = 172                  # px na metr
X0, Y0 = 1215, 1138      # położenie punktu (0,0) na obrazie
TLO, CZERN, ZLOTO = (251, 248, 241), (20, 12, 12), (206, 168, 82)
SZARY, ZALOZ = (140, 132, 124), (176, 74, 46)              # ZALOZ = kolor założeń do potwierdzenia
# =========================================================

F = lambda n, s: ImageFont.truetype(os.path.join(FONTS, n + '.ttf'), s)
SERIF, SANS, SANSB = (lambda s: F('cormorant-garamond-700', s)), (lambda s: F('montserrat-500', s)), (lambda s: F('montserrat-700', s))
P = lambda x, y: (round(X0 + x * S), round(Y0 - y * S))
num = lambda v: f'{v:.2f}'.replace('.', ',')
pole = lambda r: (r[2] - r[0]) * (r[3] - r[1])

img = Image.new('RGB', (W, H), TLO)
d = ImageDraw.Draw(img)

def rect(r, fill=None, outline=None, width=1, grow=0.0):
    a, b = P(r[0] - grow, r[3] + grow), P(r[2] + grow, r[1] - grow)
    d.rectangle([a, b], fill=fill, outline=outline, width=width)

def dashed(p, q, color, width=4, dash=18, gap=12):
    (x1, y1), (x2, y2) = p, q
    L = max(abs(x2 - x1), abs(y2 - y1))
    t = 0
    while t < L:
        e = min(t + dash, L)
        d.line([(x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L), (x1 + (x2 - x1) * e / L, y1 + (y2 - y1) * e / L)], fill=color, width=width)
        t += dash + gap

def dashed_rect(r, color, width=4):
    a, b, c, e = P(r[0], r[3]), P(r[2], r[3]), P(r[2], r[1]), P(r[0], r[1])
    for p, q in ((a, b), (b, c), (c, e), (e, a)):
        dashed(p, q, color, width)

def text(xy, s, font, fill=CZERN, anchor='mm'):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

def znacznik(xy, n, r=20):
    # numerowany znacznik założenia (kółko) – opis w legendzie
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=ZALOZ)
    text((x, y + 1), str(n), SANSB(24), fill=TLO)

POMIESZCZENIA = [KORYTARZ, SALON, POKOJ1, LAZ_WASKA, LAZ_SZEROKA, KUCHNIA]
# 1) ściany zewnętrzne: ciemne prostokąty powiększone o SCIANA, potem wnętrza
for r in POMIESZCZENIA:
    rect(r, fill=CZERN, grow=SCIANA)
for r in POMIESZCZENIA:
    rect(r, fill=TLO)
# obszar nieokreślony między korytarzem a łazienką
NIEZNANY = (1.32, 0.0, 2.43, 0.43)
rect(NIEZNANY, fill=(228, 223, 214))
# 2) ściany działowe (linie na granicach pomieszczeń); łazienka jako jeden wielobok L
dz = round(DZIALOWA * S)
for r in [KORYTARZ, SALON, POKOJ1, KUCHNIA]:
    rect(r, outline=CZERN, width=dz)
laz = [(1.32, 0.43), (2.43, 0.43), (2.43, 0.0), (3.63, 0.0), (3.63, 1.47), (1.32, 1.47)]
d.line([P(*p) for p in laz + laz[:2]], fill=CZERN, width=dz, joint='curve')
rect(NIEZNANY, outline=CZERN, width=dz)

# 3) wnęka z szafą (założenie): szafa + przerywany obrys
rect(WNEKA, fill=TLO)
s0 = (WNEKA[0] + 0.06, WNEKA[1] + 0.06, WNEKA[2] - 0.06, WNEKA[3] - 0.06)
rect(s0, fill=(236, 228, 210), outline=SZARY, width=3)
d.line([P(s0[0], s0[1]), P(s0[2], s0[3])], fill=SZARY, width=2)
d.line([P(s0[0], s0[3]), P(s0[2], s0[1])], fill=SZARY, width=2)
dashed_rect(WNEKA, ZALOZ)

# 4) okna: przerwa w ścianie + podwójna złota linia
for x, y0, y1, out, zal in OKNA:
    xa, xb = (x, x + out * SCIANA)
    r = (min(xa, xb), y0, max(xa, xb), y1)
    rect(r, fill=TLO)
    for f in (0.2, 0.8):
        xx = min(xa, xb) + f * SCIANA
        d.line([P(xx, y0), P(xx, y1)], fill=ZALOZ if zal else ZLOTO, width=5)
    for yy in (y0, y1):
        d.line([P(min(xa, xb), yy), P(max(xa, xb), yy)], fill=CZERN, width=4)

# 5) drzwi: przerwa w ścianie, skrzydło (otwarte pod 90°) i łuk do pozycji zamkniętej
def kat(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360

for nazwa, (os_, c, a, b, kier, zaw) in DRZWI.items():
    w = b - a
    h, o = (a, b) if zaw == 'a' else (b, a)              # zawias, wolny koniec
    if os_ == 'y':
        rect((a, c - SCIANA - 0.01, b, c + DZIALOWA / 2 + 0.01), fill=TLO)
        hinge, leaf, free = P(h, c), P(h, c + kier * w), P(o, c)
    else:
        rect((c - DZIALOWA / 2 - 0.01, a, c + DZIALOWA / 2 + 0.01, b), fill=TLO)
        hinge, leaf, free = P(c, h), P(c + kier * w, h), P(c, o)
    a1, a2 = kat(hinge, leaf), kat(hinge, free)
    st = a1 if (a2 - a1) % 360 == 90 else a2
    r = round(w * S)
    d.arc([hinge[0] - r, hinge[1] - r, hinge[0] + r, hinge[1] + r], st, st + 90, fill=SZARY, width=3)
    d.line([hinge, leaf], fill=CZERN, width=6)

# 6) wanna
rect(WANNA, fill=(240, 236, 228), outline=CZERN, width=3)
rect((WANNA[0] + 0.07, WANNA[1] + 0.07, WANNA[2] - 0.07, WANNA[3] - 0.07), outline=SZARY, width=2)
cx, cy = P((WANNA[0] + WANNA[2]) / 2, WANNA[1] + 0.22)
d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=SZARY, width=2)

# 7) założenie: rozszerzenie łazienki w stronę wejścia (przerywana)
dashed_rect((2.43, 0.0, 3.63, 0.43), ZALOZ)

# 8) opisy pomieszczeń
def opis(cx, cy, nazwa, r_pole, wym, fs=38):
    x, y = P(cx, cy)
    text((x, y - 52), nazwa, SANSB(fs))
    text((x, y + 2), f'{num(r_pole)} m²', SANSB(fs - 4), fill=(150, 116, 40))
    text((x, y + 48), wym, SANS(26), fill=SZARY)

A = {
    'korytarz': pole(KORYTARZ),
    'salon': pole(SALON) - pole(WNEKA),
    'pokój 1': pole(POKOJ1),
    'łazienka': pole(LAZ_WASKA) + pole(LAZ_SZEROKA),
    'kuchnia': pole(KUCHNIA),
}
SUMA = sum(A.values())
assert abs(SUMA - 42.0) < 0.1, SUMA              # zgodność z 42 m² z ogłoszenia
assert abs(A['salon'] - 14.05) < 0.01 and abs(A['łazienka'] - 2.92) < 0.01

opis(-1.95, -1.6, 'POKÓJ 2 · SALON', A['salon'], '3,80 × 4,24 − wnęka 2,90 × 0,71')
opis(-1.8, 2.55, 'POKÓJ 1', A['pokój 1'], '3,60 × 3,52')
opis(2.47, 3.25, 'KUCHNIA', A['kuchnia'], '2,30 × 2,94')
x, y = P(0.66, 2.55)
for i, (s, f, c) in enumerate([('KORY-', SANSB(32), CZERN), ('TARZ', SANSB(32), CZERN), (f'{num(A["korytarz"])} m²', SANSB(30), (150, 116, 40)), ('1,32 × 4,25', SANS(24), SZARY)]):
    text((x, y - 60 + i * 42), s, f, fill=c)
x, y = P(2.42, 1.10)
text((x, y - 16), 'ŁAZIENKA', SANSB(26))
text((x, y + 18), f'{num(A["łazienka"])} m²', SANSB(26), fill=(150, 116, 40))
# wymiary łazienki (L) – dopiski
text(P(1.875, 0.26), '?', SANSB(30), fill=SZARY)
text(P(2.50, -0.40), 'łazienka (L): 1,11 × 1,04 + 1,20 × 1,47', SANS(22), fill=SZARY)
text(P(-0.355, -2.06), 'SZAFA', SANSB(20), fill=SZARY)

# 9) linie wymiarowe zewnętrzne
def wymiar(p, q, label, off, vertical):
    a, b = P(*p), P(*q)
    if vertical:
        xx = a[0] + off
        d.line([(a[0] + (8 if off > 0 else -8), a[1]), (xx + (10 if off > 0 else -10), a[1])], fill=SZARY, width=2)
        d.line([(b[0] + (8 if off > 0 else -8), b[1]), (xx + (10 if off > 0 else -10), b[1])], fill=SZARY, width=2)
        d.line([(xx, a[1]), (xx, b[1])], fill=CZERN, width=3)
        for yy in (a[1], b[1]):
            d.line([(xx - 9, yy + 9), (xx + 9, yy - 9)], fill=CZERN, width=4)
        lbl = Image.new('RGBA', (200, 46), (0, 0, 0, 0))
        ImageDraw.Draw(lbl).text((100, 23), label, font=SANSB(30), fill=CZERN, anchor='mm')
        lbl = lbl.rotate(90, expand=True)
        img.paste(lbl, (xx - 23 + (-24 if off < 0 else 24), (a[1] + b[1]) // 2 - 100), lbl)
    else:
        yy = a[1] + off
        for pt in (a, b):
            d.line([(pt[0], pt[1] + (8 if off > 0 else -8)), (pt[0], yy + (10 if off > 0 else -10))], fill=SZARY, width=2)
        d.line([(a[0], yy), (b[0], yy)], fill=CZERN, width=3)
        for xx in (a[0], b[0]):
            d.line([(xx - 9, yy + 9), (xx + 9, yy - 9)], fill=CZERN, width=4)
        text(((a[0] + b[0]) // 2, yy + (-24 if off < 0 else 26)), label, SANSB(30))

# góra
wymiar((-3.60, 4.41), (0.0, 4.41), '3,60', -70, False)
wymiar((0.0, 4.41), (1.32, 4.41), '1,32', -70, False)
wymiar((1.32, 4.41), (3.62, 4.41), '2,30', -70, False)
# lewo
wymiar((-3.80, 0.73), (-3.80, 4.25), '3,52', -110, True)
wymiar((-3.80, -3.51), (-3.80, 0.73), '4,24', -110, True)
# prawo
wymiar((3.63, 0.0), (3.63, 1.47), '1,47', 110, True)
wymiar((3.63, 1.47), (3.63, 4.41), '2,94', 110, True)
# dół
wymiar((-3.80, -3.51), (0.0, -3.51), '3,80', 70, False)

# 10) wejście i klatka schodowa
x, y = P(0.66, 0.0)
d.polygon([(x, y + 22), (x - 22, y + 62), (x + 22, y + 62)], fill=ZLOTO)
d.line([(x, y + 62), (x, y + 120)], fill=ZLOTO, width=8)
text((x, y + 150), 'WEJŚCIE', SANSB(30))
text((x, y + 200), 'klatka', SANS(28), fill=SZARY)
text((x, y + 236), 'schodowa', SANS(28), fill=SZARY)

# 11) znaczniki założeń (numery jak w legendzie)
znacznik(P(-0.355, -0.85), 1)
znacznik(P(2.66, 0.22), 2)
znacznik((P(3.63, 0.97)[0] + 62, P(3.63, 0.97)[1]), 3)
znacznik(P(1.62, 0.21), 4)
znacznik(P(-0.30, 3.70), 5)
znacznik(P(1.62, 2.10), 5)

# 12) tytuł
text((W // 2, 92), 'Mieszkanie – ul. Murarska, Wrocław · SZKIC do weryfikacji', SERIF(64))
text((W // 2, 160), f'Powierzchnia łącznie ok. 42,0 m² (z wymiarów: {num(SUMA)} m²)  ·  wysokość {num(WYSOKOSC)} m  ·  wymiary wnętrz w metrach',
     SANS(30), fill=SZARY)
d.line([(W // 2 - 160, 196), (W // 2 + 160, 196)], fill=ZLOTO, width=3)

# 13) legenda
LX, LY = 140, 1950
d.line([(LX - 20, LY - 40), (W - 120, LY - 40)], fill=(220, 212, 198), width=2)
text((LX, LY), 'LEGENDA', SANSB(28), anchor='lm')
# okno
yy = LY + 52
d.line([(LX, yy - 7), (LX + 70, yy - 7)], fill=ZLOTO, width=5)
d.line([(LX, yy + 7), (LX + 70, yy + 7)], fill=ZLOTO, width=5)
text((LX + 90, yy), 'okno (parapety: pokoje 0,91, kuchnia 0,93, łazienka ok. 0,90)', SANS(24), anchor='lm')
# drzwi
yy = LY + 104
d.line([(LX + 8, yy + 18), (LX + 8, yy - 26)], fill=CZERN, width=5)
d.arc([LX + 8 - 44, yy + 18 - 44, LX + 8 + 44, yy + 18 + 44], 270, 360, fill=SZARY, width=3)
text((LX + 90, yy), 'drzwi z kierunkiem otwierania (wejście 0,80 · pokoje 0,80 i 0,70 · kuchnia 0,80 · łazienka 0,60)', SANS(24), anchor='lm')
# założenia
yy = LY + 156
dashed((LX, yy), (LX + 70, yy), ZALOZ, 5, 14, 8)
text((LX + 90, yy), 'założenie do potwierdzenia:', SANSB(24), fill=ZALOZ, anchor='lm')
zal = [
    '1  wnęka z szafą 2,90 × 0,71 – przy klatce schodowej, obok wejścia',
    '2  łazienka: rozszerzenie przy wannie w stronę wejścia',
    '3  okno w łazience 0,80 (podano 1,90)',
    '4  przestrzeń między korytarzem a łazienką (?)',
    '5  położenie drzwi do pokoju 1 i kuchni – orientacyjne',
]
for i, s in enumerate(zal):
    cx_, cy_ = LX + 20 + (i // 3) * 1080, LY + 206 + (i % 3) * 44
    znacznik((cx_, cy_), s[0], r=16)
    text((cx_ + 30, cy_), s[3:], SANS(24), anchor='lm')
# skala 1 m
sx, sy = W - 140 - S, LY + 2
d.rectangle([sx, sy - 8, sx + S // 2, sy + 8], fill=CZERN)
d.rectangle([sx + S // 2, sy - 8, sx + S, sy + 8], outline=CZERN, width=3)
text((sx, sy + 30), '0', SANS(22))
text((sx + S, sy + 30), '1 m', SANS(22))
text((W // 2, H - 40), 'Szkic poglądowy na podstawie pomiarów – nie jest dokumentacją techniczną.', SANS(22), fill=SZARY)

img.save(OUT + '.jpg', quality=92)
img.save(OUT + '.pdf', resolution=200)
print({k: num(v) for k, v in A.items()}, 'suma', num(SUMA))
