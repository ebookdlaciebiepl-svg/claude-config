# Szkic rzutu mieszkania – ul. Murarska (wersja robocza do weryfikacji przez właściciela).
# Użycie: python3 -I generuj_plan.py [szkic|koncowy|bez_mebli]
#   szkic     -> plan-mieszkania-szkic.jpg/.pdf (z oznaczeniami do weryfikacji)
#   koncowy   -> plan-mieszkania.jpg/.pdf (wersja do ogłoszenia)
#   bez_mebli -> plan-mieszkania-bez-mebli.jpg/.pdf (wersja do ogłoszenia, bez mebli i wyposażenia)
# Układ współrzędnych w metrach (wymiary wnętrz), x w prawo, y w górę; linia drzwi wejściowych y=0.
# Pomieszczenia rozsunięte o grubość ścian działowych. Po odpowiedziach właściciela poprawiaj sekcję PARAMETRY.
import math
import os
import sys
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

# ======================= PARAMETRY =======================
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', '..', '..', 'assets', 'fonty')
TRYB = sys.argv[1] if len(sys.argv) > 1 else 'szkic'
assert TRYB in ('szkic', 'koncowy', 'bez_mebli'), TRYB
KONC = TRYB != 'szkic'
MEBLE = TRYB != 'bez_mebli'
OUT = os.path.join(HERE, {'szkic': 'plan-mieszkania-szkic', 'koncowy': 'plan-mieszkania', 'bez_mebli': 'plan-mieszkania-bez-mebli'}[TRYB])
WYSOKOSC = 2.42
WYS_OKNO = 2.16          # wysokość mieszkania przy samym oknie (pomiar właściciela)
ZEWN = 0.28              # ściany zewnętrzne – grubość poglądowa
DZ = 0.10                # ściany działowe (od właściciela)
# Wymiary wnętrz: pomiary właściciela (ORYG) i wartości uzgodnione z powierzchnią 42,00 m² (WYM).
# Korekta: k = sqrt(42,00 / suma z pomiarów) dla wszystkich wymiarów, zaokrąglenie do 0,01,
# potem cofnięcie salonu +0,01 (sal_d 4,21 -> 4,22) i szacht w salonie -0,01 (sz_d 1,32 -> 1,31).
# Drzwi, okna, parapety i odcinek ściany z drzwiami salonu (1,13) bez zmian.
ORYG = dict(kor_s=1.32, kor_d=4.25, sal_g=3.70, sal_d=4.23, sz_d=1.33, sz_g=0.67, p1_g=3.52, p1_d=3.51,
            lw_a=1.11, lw_b=1.04, ls_a=1.20, ls_b=1.47, ku_a=2.30, ku_b=2.94, szafa=1.79)
WYM = dict(kor_s=1.31, kor_d=4.23, sal_g=3.68, sal_d=4.22, sz_d=1.31, sz_g=0.67, p1_g=3.50, p1_d=3.49,
           lw_a=1.10, lw_b=1.04, ls_a=1.19, ls_b=1.46, ku_a=2.29, ku_b=2.93, szafa=1.78)
KOREKTA_RECZNA = {'sal_d': +0.01, 'sz_d': -0.01}
POW_CEL = 42.00
globals().update(WYM)

PDZ = 0.81               # lico ścianki salon/pokój 1 (salon): drzwi salonu 0,01–0,71 od ścianki = 0,10–0,80 od wejścia
TW = 1.13 - PDZ          # ściana z drzwiami kończy się 1,13 od ścianki → lico ściany wejściowej od klatki (0,32)

KORYTARZ = (0.0, 0.0, kor_s, kor_d)                             # x0, y0, x1, y1
XL = -DZ - p1_g                                                 # wspólne lico ściany okiennej lewej elewacji
XU = XL + sal_g                                                 # lico salonu od strony klatki
SALON = (XL, PDZ - sal_d, -DZ, PDZ)                             # część przy korytarzu: p1_g od okna
SALON_USKOK = (-DZ, SALON[1], XU, -TW)                          # ORIENTACYJNIE: salon głębszy przy klatce
COFNIECIE = -SALON[1]                                           # od lica drzwi wejściowych do ściany salonu od klatki
POKOJ1 = (XL, PDZ + DZ, -DZ, PDZ + DZ + p1_d)
SZAFA_SALON = (XU - sz_g, PDZ - 1.13 - szafa, XU, PDZ - 1.13)   # wcięcie na szafę za ścianą z drzwiami, szafa plecami do klatki
SZACHT_SALON = (XU - sz_g, SALON[1], XU, SZAFA_SALON[1])        # szacht wystający w pokój; ściana od klatki = sal_g − sz_g
XP = kor_s + DZ                                                 # lico prawych pomieszczeń
LAZ_WASKA = (XP, 0.0, XP + lw_a, lw_b)                          # od wejścia; ściana od klatki prosta
SZACHT = (XP, lw_b, XP + lw_a, ls_b)                            # szacht (rury gazowe) między łazienką a kuchnią
XR = XP + lw_a + ls_a                                           # wspólne lico ściany okiennej prawej elewacji
LAZ_SZEROKA = (XP + lw_a, 0.0, XR, ls_b)                        # rozszerzenie w stronę kuchni
KUCHNIA = (XP, ls_b + DZ, XP + ku_a, ls_b + DZ + ku_b)
SZAFA_KOR = ((kor_s - 0.80) / 2, kor_d, (kor_s + 0.80) / 2, kor_d + 0.30)  # wnęka z szafą 0,80 × 0,30, wyśrodkowana

# drzwi: (oś ściany 'x'|'y', lico ściany od strony korytarza, grubość ze znakiem (w stronę pomieszczenia),
#         od, do, zawias 'a'|'b' (mniejsza/większa współrzędna), czy położenie pewne)
DRZWI = [
    ('y', 0.0, -TW, 0.26, 1.06, 'a', True),                     # wejście 0,80 – otwierane do korytarza
    ('x', 0.0, -DZ, PDZ - 0.71, PDZ - 0.01, 'b', True),         # salon 0,70 – 0,10 od wejścia, skrzydło na ściankę działową
    ('x', 0.0, -DZ, 1.00, 1.80, 'a', True),                     # pokój 1 0,80 – za ścianką 0,20, skrzydło na ściankę działową
    ('x', kor_s, DZ, 0.10, 0.70, 'a', True),                    # łazienka 0,60 – do środka, na ścianę od klatki
    ('x', XP, -DZ, kor_d - 0.85, kor_d - 0.05, 'b', True),      # kuchnia 0,80 – otwierana NA korytarz, przy końcu korytarza
]
OSCIEZE = (ku_b - 0.36 - 2.00 - 0.50) / 2                       # różnica szerokości kuchni rozłożona na ościeża
# okna: (x lica wewn., y0, y1, zewnątrz +1/-1, czy założenie)
OKNA = [
    (SALON[0], SALON[1], SALON[3], -1, False),                  # salon – cała ściana, parapet 0,91
    (POKOJ1[0], POKOJ1[1], POKOJ1[3], -1, False),               # pokój 1 – cała ściana, parapet 0,91
    (LAZ_SZEROKA[2], ls_b - 0.10 - 0.80, ls_b - 0.10, +1, False),  # łazienka ok. 0,80, 0,10 od lewej ściany
    (KUCHNIA[2], KUCHNIA[1] + 0.36 + OSCIEZE, KUCHNIA[1] + 0.36 + OSCIEZE + 2.00, +1, False),  # kuchnia 2,00: 0,36 od łazienki, 0,50 od lewej
]
# łazienka (zdjęcie od drzwi): wanna wzdłuż ściany z oknem, WC i umywalka przy lewej ścianie, grzejnik po prawej
WANNA = (LAZ_SZEROKA[2] - 0.70, 0.0, LAZ_SZEROKA[2], ls_b)
WC = (LAZ_WASKA[0] + 0.55, lw_b - 0.62, LAZ_WASKA[0] + 0.93, lw_b)
UMYWALKA = (WANNA[0] - 0.50, ls_b - 0.32, WANNA[0] - 0.08, ls_b)
GRZEJNIK = (WANNA[0] - 0.55, 0.0, WANNA[0] - 0.05, 0.07)
# kuchnia (zdjęcia): po prawej od drzwi zlew, kuchenka, kocioł; po lewej szafki + lodówka; stolik pod oknem
KX1, KY0, KY1 = KUCHNIA[2], KUCHNIA[1], KUCHNIA[3]
# ciąg wzdłuż ściany od łazienki, od ściany okiennej: 0,20 (parapet) · zlew 0,80 · 0,10 · kuchenka 0,60 · 0,10 · pralka 0,45 · reszta wolna
ZLEW = (KX1 - 0.20 - 0.80, KY0, KX1 - 0.20, KY0 + 0.60)
KUCHENKA = (ZLEW[0] - 0.10 - 0.60, KY0, ZLEW[0] - 0.10, KY0 + 0.60)  # kuchenka gazowa 0,60 × 0,60
PRALKA = (KUCHENKA[0] - 0.10 - 0.45, KY0, KUCHENKA[0] - 0.10, KY0 + 0.60)  # pralka 0,45 × 0,60, 0,10 od kuchenki
KOCIOL = (XP + 0.05, KY0, XP + 0.45, KY0 + 0.28)                 # kocioł gazowy 0,40 na ścianie, 0,05 od ściany korytarza (nad pralką)
WOLNE_KUCHNIA = PRALKA[0] - XP                                   # wolna ściana między pralką a ścianą korytarza
assert WOLNE_KUCHNIA >= 0, WOLNE_KUCHNIA                         # ciąg mieści się w kuchni
SZAFKI = (XP + 0.10, KY1 - 0.60, KX1 - 0.95, KY1)
LODOWKA = (KX1 - 0.95, KY1 - 0.65, KX1 - 0.35, KY1)
STOLIK = (KX1 - 0.55, 2.72, KX1, 3.32)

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
r2 = lambda v: float(Decimal(repr(v)).quantize(Decimal('0.01'), ROUND_HALF_UP))
xx_ = lambda a, b: f'{num(a)} × {num(b)}'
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

def etykieta_szachtu(r, wym):
    # napis wewnątrz pola szachtu, na jasnym podkładzie
    x, y = srodek(r)
    d.rectangle([x - 50, y - 24, x + 50, y + 22], fill=TLO, outline=SZARY, width=1)
    text((x, y - 10), 'szacht', SANSB(17))
    text((x, y + 10), wym, SANS(15), fill=SZARY)

def mebel(r, label=None, fs=18, krzyz=False):
    rect(r, fill=MEBEL, outline=SZARY, width=3)
    if krzyz:
        d.line([P(r[0], r[1]), P(r[2], r[3])], fill=SZARY, width=2)
        d.line([P(r[0], r[3]), P(r[2], r[1])], fill=SZARY, width=2)
    if label:
        text(srodek(r), label, SANSB(fs), fill=SZARY)

POMIESZCZENIA = [KORYTARZ, SZAFA_KOR, SALON, SALON_USKOK, POKOJ1, LAZ_WASKA, LAZ_SZEROKA, KUCHNIA]
# 1) ściany: obrysy powiększone o ZEWN na ciemno, potem wnętrza; szczeliny DZ zostają ciemne = ściany działowe
for r in POMIESZCZENIA:
    rect(r, fill=CZERN, grow=ZEWN)
for r in POMIESZCZENIA:
    rect(r, fill=TLO)
rect((-DZ, -TW, KORYTARZ[2] + ZEWN, 0.0), fill=CZERN)            # ściana wejściowa (grubsza)
rect((XU + 0.20, -3.0, kor_s, -TW), fill=TLO)                    # klatka schodowa (poza mieszkaniem)
rect(SZACHT, fill=(214, 207, 196))
for i in range(-4, 10):                                         # kreskowanie szachtu (45°)
    x0 = SZACHT[0] + i * 0.12
    xa, xb = max(x0, SZACHT[0]), min(x0 + (SZACHT[3] - SZACHT[1]), SZACHT[2])
    if xa < xb:
        d.line([P(xa, SZACHT[1] + xa - x0), P(xb, SZACHT[1] + xb - x0)], fill=SZARY, width=2)
rect(SZACHT, outline=CZERN, width=3)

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
if not KONC:
    dashed_rect(SALON_USKOK)
rect(SZACHT_SALON, fill=(214, 207, 196))
for i in range(-14, 8):                                         # kreskowanie (45°)
    x0 = SZACHT_SALON[0] + i * 0.12
    h = SZACHT_SALON[3] - SZACHT_SALON[1]
    xa, xb = max(x0, SZACHT_SALON[0]), min(x0 + h, SZACHT_SALON[2])
    if xa < xb:
        d.line([P(xa, SZACHT_SALON[1] + xa - x0), P(xb, SZACHT_SALON[1] + xb - x0)], fill=SZARY, width=2)
rect(SZACHT_SALON, outline=CZERN, width=3)
etykieta_szachtu(SZACHT_SALON, xx_(sz_d, sz_g))
if MEBLE:                                                       # meble i wyposażenie (bez nich w wariancie bez_mebli)
    mebel(SZAFA_SALON, krzyz=True)
    x, y = srodek(SZAFA_SALON)
    d.rectangle([x - 34, y - 26, x + 34, y + 24], fill=MEBEL)
    text((x, y - 12), 'szafa', SANSB(18), fill=SZARY)
    text((x, y + 12), num(szafa), SANS(16), fill=SZARY)
    mebel(SZAFA_KOR)
    d.line([P(SZAFA_KOR[0], kor_d), P(SZAFA_KOR[2], kor_d)], fill=CZERN, width=5)   # front zabudowy (drzwiczki)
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
    text((srodek(UMYWALKA)[0] + 10, P(0, UMYWALKA[1])[1] + 14), 'umywalka', SANS(15), fill=SZARY)
    rect(GRZEJNIK, fill=SZARY)
    text((srodek(GRZEJNIK)[0], P(0, GRZEJNIK[3])[1] - 13), 'grzejnik', SANS(15), fill=SZARY)
    # kuchnia
    mebel(ZLEW)
    for k in (0, 1):                                                # zlewozmywak dwukomorowy
        zx = ZLEW[0] + 0.06 + k * 0.36
        rect((zx, ZLEW[1] + 0.12, zx + 0.30, ZLEW[3] - 0.08), outline=SZARY, width=2)
    mebel(KUCHENKA)
    for dx, dy in ((0.16, 0.17), (0.44, 0.17), (0.16, 0.43), (0.44, 0.43)):
        x, y = P(KUCHENKA[0] + dx, KUCHENKA[1] + dy)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=SZARY, width=2)
    mebel(PRALKA)
    text(P((PRALKA[0] + PRALKA[2]) / 2, PRALKA[1] + 0.44), 'pralka', SANSB(15), fill=SZARY)
    rect(KOCIOL, fill=(228, 222, 210))
    dashed_rect(KOCIOL, CZERN, 3)
    mebel(SZAFKI, 'szafki', fs=18)
    mebel(LODOWKA, 'lodówka', fs=17)
    mebel(STOLIK)
    text(srodek(STOLIK), 'stolik', SANS(15), fill=SZARY)
    text(P((ZLEW[0] + ZLEW[2]) / 2, ZLEW[3] + 0.12), 'zlew', SANS(17), fill=SZARY)
    text(P((KUCHENKA[0] + KUCHENKA[2]) / 2, KUCHENKA[3] + 0.12), 'kuchenka', SANS(17), fill=SZARY)
    x, y = srodek(KOCIOL)                                           # podpis wewnątrz symbolu kotła
    text((x, y - 8), 'kocioł', SANSB(12))
    text((x, y + 8), 'gazowy', SANSB(12))
rect(SZACHT_SALON, outline=CZERN, width=3)                      # krawędź szachtu nad obrysem szafy
x, y = srodek(SZAFA_KOR)                                        # wnęka w korytarzu – podpis w obu wariantach
text((x, y - 9), 'wnęka/szafa' if MEBLE else 'wnęka', SANSB(14), fill=SZARY)
text((x, y + 9), '0,80 × 0,30', SANS(14), fill=SZARY)

# 5) powierzchnie i opisy
def powierzchnie(w):
    return {
        'korytarz': w['kor_s'] * w['kor_d'],
        'salon': w['sal_g'] * w['sal_d'] - w['sz_d'] * w['sz_g'],
        'pokój 1': w['p1_g'] * w['p1_d'],
        'łazienka': w['lw_a'] * w['lw_b'] + w['ls_a'] * w['ls_b'],
        'kuchnia': w['ku_a'] * w['ku_b'],
    }
# samosprawdzenie korekty: WYM = round(ORYG · k) poza świadomymi poprawkami, suma pomieszczeń = 42,00
K_LIN = math.sqrt(POW_CEL / sum(powierzchnie(ORYG).values()))
for n, v in ORYG.items():
    assert abs(WYM[n] - (r2(v * K_LIN) + KOREKTA_RECZNA.get(n, 0))) < 1e-9, n
A = {n: r2(v) for n, v in powierzchnie(WYM).items()}
SUMA = r2(sum(A.values()))
assert SUMA == POW_CEL and abs(sum(powierzchnie(WYM).values()) - POW_CEL) < 0.005, SUMA
assert abs(SZACHT_SALON[3] - SZACHT_SALON[1] - sz_d) < 1e-9     # odcinki ściany salonu: 1,13 + szafa + szacht = długość
assert abs(XR - KUCHNIA[2]) < 1e-9                              # łazienka i kuchnia – wspólna ściana okienna
WYSTAJE = POKOJ1[3] - KORYTARZ[3]                # o ile pokój 1 wychodzi poza koniec korytarza

def opis(cx, cy, nazwa, r_pole, wym, fs=38):
    x, y = P(cx, cy)
    text((x, y - 52), nazwa, SANSB(fs))
    text((x, y + 2), f'{num(r_pole)} m²', SANSB(fs - 4), fill=ZLOTO_T)
    text((x, y + 48), wym, SANS(26), fill=SZARY)

opis(-1.95, -1.35, 'POKÓJ 2 · SALON', A['salon'], f'{xx_(sal_g, sal_d)} − szacht {xx_(sz_d, sz_g)}')
opis(-1.85, 2.85, 'POKÓJ 1', A['pokój 1'], xx_(p1_g, p1_d))
opis(2.45, 3.22, 'KUCHNIA', A['kuchnia'], xx_(ku_a, ku_b), fs=30)
x, y = P(0.66, 2.35)
for i, (s, f, c) in enumerate([('KORY-', SANSB(30), CZERN), ('TARZ', SANSB(30), CZERN), (f'{num(A["korytarz"])} m²', SANSB(28), ZLOTO_T), (xx_(kor_s, kor_d), SANS(22), SZARY)]):
    text((x, y - 60 + i * 40), s, f, fill=c)
x, y = P(1.85, -0.62)
text((x, y), 'ŁAZIENKA', SANSB(26), anchor='lm')
text((x + 150, y), f'{num(A["łazienka"])} m²', SANSB(26), fill=ZLOTO_T, anchor='lm')
etykieta_szachtu(SZACHT, xx_(lw_a, ls_b - lw_b))
text(P(1.85, -0.85), f'kształt L: {xx_(lw_a, lw_b)} + {xx_(ls_a, ls_b)}', SANS(22), fill=SZARY, anchor='lm')
text(P(1.85, -1.05), 'szer. okna w łazience ' + ('' if KONC else 'ok. ') + '0,80', SANS(22), fill=SZARY, anchor='lm')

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
wymiar((POKOJ1[0], YT), (POKOJ1[2], YT), num(p1_g), -100, False)
wymiar((KORYTARZ[0], YT), (KORYTARZ[2], YT), num(kor_s), -100, False)
wymiar((KUCHNIA[0], YT), (KUCHNIA[2], YT), num(ku_a), -100, False)
wymiar((SALON[0], POKOJ1[1]), (SALON[0], POKOJ1[3]), num(p1_d), -110, True)
wymiar((SALON[0], SALON[1]), (SALON[0], SALON[3]), num(sal_d), -110, True)
wymiar((LAZ_SZEROKA[2], 0.0), (LAZ_SZEROKA[2], ls_b), num(ls_b), 115, True)
wymiar((LAZ_SZEROKA[2], KUCHNIA[1]), (LAZ_SZEROKA[2], KUCHNIA[3]), num(ku_b), 115, True)
wymiar((SALON[0], SALON[1]), (SZACHT_SALON[0], SALON[1]), num(sal_g - sz_g), 70, False)
wymiar((SALON[0], SALON[1]), (SALON_USKOK[2], SALON[1]), f'{num(sal_g)} (salon do okna)', 140, False, fs=26)
wymiar((kor_s, -COFNIECIE), (kor_s, 0.0), num(COFNIECIE), 40, True, fs=26)

# 7) wejście, klatka schodowa
x, y = P(0.66, -TW)
d.polygon([(x, y + 14), (x - 22, y + 54), (x + 22, y + 54)], fill=ZLOTO)
d.line([(x, y + 54), (x, y + 110)], fill=ZLOTO, width=8)
text((x + 22, y + 140), 'WEJŚCIE', SANSB(30))
text((x + 22, y + 190), 'klatka', SANS(28), fill=SZARY)
text((x + 22, y + 226), 'schodowa', SANS(28), fill=SZARY)

# 8) znaczniki założeń (numery jak w legendzie)
if not KONC:
    znacznik(P(SZACHT_SALON[0] - 0.30, -3.10), 1)

# 9) tytuł
if KONC:
    TYTUL = 'Plan mieszkania – ul. Murarska, Wrocław'
    PODTYTUL = f'Powierzchnia {num(SUMA)} m² (wg księgi wieczystej)  ·  2 pokoje  ·  wysokość {num(WYSOKOSC)} m (przy oknie {num(WYS_OKNO)} m)'
else:
    TYTUL = 'Mieszkanie – ul. Murarska, Wrocław · SZKIC do weryfikacji'
    PODTYTUL = f'Powierzchnia łącznie {num(SUMA)} m²  ·  wysokość {num(WYSOKOSC)} m (przy oknie {num(WYS_OKNO)} m)  ·  wymiary wnętrz w metrach'
text((W // 2, 92), TYTUL, SERIF(64))
text((W // 2, 160), PODTYTUL,
     SANS(30), fill=SZARY)
d.line([(W // 2 - 160, 196), (W // 2 + 160, 196)], fill=ZLOTO, width=3)

# 10) legenda
LX, LY = 140, 1960
d.line([(LX - 20, LY - 40), (W - 120, LY - 40)], fill=(220, 212, 198), width=2)
text((LX, LY), 'LEGENDA', SANSB(28), anchor='lm')
yy = LY + 48
d.line([(LX, yy - 7), (LX + 70, yy - 7)], fill=ZLOTO, width=5)
d.line([(LX, yy + 7), (LX + 70, yy + 7)], fill=ZLOTO, width=5)
text((LX + 90, yy), 'okno (wysokość parapetów ok. 0,9 m)', SANS(23), anchor='lm')
yy = LY + 92
d.line([(LX + 8, yy + 18), (LX + 8, yy - 26)], fill=CZERN, width=5)
d.arc([LX + 8 - 44, yy + 18 - 44, LX + 8 + 44, yy + 18 + 44], 270, 360, fill=SZARY, width=3)
text((LX + 90, yy), 'drzwi z kierunkiem otwierania (wejście, pokój 1, kuchnia 0,80 · salon 0,70 · łazienka 0,60)', SANS(23), anchor='lm')
yy = LY + 136
d.rectangle([LX, yy - 9, LX + 70, yy + 9], fill=CZERN)
text((LX + 90, yy), f'ściany: działowe {num(DZ)} m; zewnętrzne – grubość poglądowa', SANS(23), anchor='lm')
yy = LY + 180
d.rectangle([LX, yy - 14, LX + 70, yy + 14], fill=(214, 207, 196), outline=CZERN, width=2)
for k in range(0, 70, 12):
    d.line([(LX + k, yy + 13), (LX + min(k + 27, 70), yy + 13 - (min(k + 27, 70) - k))], fill=SZARY, width=2)
text((LX + 90, yy), 'szacht (pion instalacyjny)', SANS(23), anchor='lm')
yy = LY + 224
if not KONC:
    dashed((LX, yy), (LX + 70, yy), ZALOZ, 5, 14, 8)
    text((LX + 90, yy), 'orientacyjne (do sprawdzenia na miejscu):', SANSB(23), fill=ZALOZ, anchor='lm')
zal = [] if KONC else [
    f'1  uskok salonu {num(sal_g - p1_g)} przy klatce (salon {num(sal_g)}, pokój 1 {num(p1_g)}, okna w jednej linii)',
]
for i, s in enumerate(zal):
    cx_, cy_ = LX + 18, LY + 268 + i * 38
    znacznik((cx_, cy_), s[0], r=15)
    text((cx_ + 28, cy_), s[3:], SANS(22), anchor='lm')
sx, sy = W - 140 - S, LY + 2
d.rectangle([sx, sy - 8, sx + S // 2, sy + 8], fill=CZERN)
d.rectangle([sx + S // 2, sy - 8, sx + S, sy + 8], outline=CZERN, width=3)
text((sx, sy + 30), '0', SANS(22))
text((sx + S, sy + 30), '1 m', SANS(22))
if KONC:
    text((W // 2, H - 40), f'Plan poglądowy. Wymiary wnętrz orientacyjne (pomiar taśmą), uzgodnione z powierzchnią {num(POW_CEL)} m² wg księgi wieczystej.', SANS(22), fill=SZARY)
else:
    text((W // 2, H - 64), f'Wymiary orientacyjne, uzgodnione z powierzchnią {num(POW_CEL)} m²; pomiary taśmą z dokładnością ok. ±1–2 cm.', SANS(20), fill=SZARY)
    text((W // 2, H - 30), 'Szkic poglądowy na podstawie pomiarów i zdjęć – nie jest dokumentacją techniczną.', SANS(22), fill=SZARY)

img.save(OUT + '.jpg', quality=92)
img.save(OUT + '.pdf', resolution=200)
print('wolne w kuchni', num(WOLNE_KUCHNIA), '| k =', round(K_LIN, 5), {k: num(v) for k, v in A.items()}, 'suma', num(SUMA), '| cofnięcie', num(COFNIECIE), '| pokój 1 poza korytarzem o', num(WYSTAJE))
