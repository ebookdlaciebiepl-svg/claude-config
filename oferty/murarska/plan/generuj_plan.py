# Szkic rzutu mieszkania – ul. Murarska (wersja robocza do weryfikacji przez właściciela).
# Użycie: python3 -I generuj_plan.py [szkic|koncowy|bez_mebli]
#   szkic     -> plan-mieszkania-szkic.jpg/.pdf (z oznaczeniami do weryfikacji)
#   koncowy   -> plan-mieszkania.jpg/.pdf (wersja do ogłoszenia)
#   bez_mebli -> plan-mieszkania-bez-mebli.jpg/.pdf (wersja do ogłoszenia, bez mebli i wyposażenia)
#   propozycja -> plan-propozycja-aranzacji.jpg/.pdf (nowa propozycja aranżacji: otwarta kuchnia, ta sama geometria)
#   luksus    -> plan-luksusowa-aranzacja.jpg/.pdf (wersja premium: aneks z półwyspem, jadalnia w salonie, łóżko 180 × 200)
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
assert TRYB in ('szkic', 'koncowy', 'bez_mebli', 'propozycja', 'luksus'), TRYB
KONC = TRYB != 'szkic'
MEBLE = TRYB != 'bez_mebli'
PROP = TRYB == 'propozycja'
LUX = TRYB == 'luksus'
OTW = PROP or LUX                                               # kuchnia otwarta na przedpokój
OUT = os.path.join(HERE, {'szkic': 'plan-mieszkania-szkic', 'koncowy': 'plan-mieszkania', 'bez_mebli': 'plan-mieszkania-bez-mebli',
                          'propozycja': 'plan-propozycja-aranzacji', 'luksus': 'plan-luksusowa-aranzacja'}[TRYB])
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
if PROP:
    DRZWI = DRZWI[:4]                                           # propozycja: kuchnia otwarta, bez drzwi
if LUX:
    DRZWI = DRZWI[:3]                                           # luksus: kuchnia otwarta; łazienka – drzwi przesuwne (rysowane osobno)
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

# ---- tryb propozycja: nowy układ na tej samej geometrii (ściany zewn., szachty, okna, piony bez zmian) ----
SCIANA_USUN = (kor_s, KUCHNIA[1], XP, kor_d)                    # ścianka 0,10 korytarz/kuchnia – do usunięcia
BLAT = (XP, KY0, ZLEW[2], KY0 + 0.60)                           # ciągła zabudowa wzdłuż ściany z pionami (zlew, płyta, pralka, kocioł)
SLUPEK = (XP, KY1 - 0.60, XP + 1.00, KY1)                       # lodówka + słupek
STOL = (KX1 - 0.80, BLAT[3] + 0.70, KX1, BLAT[3] + 1.80)        # stół 0,80 × 1,10 przy oknie kuchni
KRZ = 0.42
KRZESLA = [(STOL[0] - 0.02 - KRZ, STOL[1] + 0.12), (STOL[0] - 0.02 - KRZ, STOL[3] - 0.12 - KRZ),
           (STOL[0] + 0.19, STOL[1] - 0.02 - KRZ), (STOL[0] + 0.19, STOL[3] + 0.02)]
ZABUDOWA_KOR = (0.0, 1.95, 0.50, 3.60)                          # szafa w przedpokoju gł. 0,50
PRYSZNIC = (LAZ_SZEROKA[2] - 0.80, 0.0, LAZ_SZEROKA[2], ls_b)  # prysznic walk-in w miejscu wanny
UMYW_P = (LAZ_SZEROKA[0], ls_b - 0.32, PRYSZNIC[0] - 0.02, ls_b)
GRZ_P = (PRYSZNIC[0] - 0.50, 0.0, PRYSZNIC[0] - 0.05, 0.07)
LOZKO = (XL + 0.45, POKOJ1[3] - 2.00, XL + 2.05, POKOJ1[3])    # łóżko 160 × 200, wezgłowie przy ścianie końcowej
NOCNE = [(LOZKO[0] - 0.40, LOZKO[3] - 0.40, LOZKO[0], LOZKO[3]), (LOZKO[2], LOZKO[3] - 0.40, LOZKO[2] + 0.40, LOZKO[3])]
SZAFA_P1 = (-DZ - 0.60, 1.95, -DZ, POKOJ1[3])                   # szafa 0,60 wzdłuż ściany od korytarza, za drzwiami
BIURKO = (XL, 1.05, XL + 0.60, 2.25)                            # biurko 1,20 × 0,60 przy oknie
KRZ_B = (BIURKO[2] + 0.02, 1.43, BIURKO[2] + 0.47, 1.88)
SOFA = (XL + 0.55, PDZ - 0.90, XL + 2.65, PDZ)                  # sofa 2,10 × 0,90 przy ściance od pokoju 1
STOLIK_K = (XL + 1.15, -1.05, XL + 2.05, -0.50)
RTV = (XL + 0.85, SALON[1], XL + 2.35, SALON[1] + 0.40)
# samosprawdzenie: przejścia ≥ 0,70 i drzwi niezablokowane
assert STOL[1] - BLAT[3] >= 0.70 - 1e-9                         # blat – stół
assert XP - ZABUDOWA_KOR[2] >= 0.70 and SLUPEK[0] - ZABUDOWA_KOR[2] >= 0.70   # przedpokój przy zabudowie
assert SZAFA_P1[0] - LOZKO[2] >= 0.70                           # łóżko – szafa
assert SZAFA_P1[1] > 1.80 and ZABUDOWA_KOR[1] > 1.80            # skrzydło drzwi pokoju 1 (y 1,00–1,80) wolne
assert -DZ - 0.70 - SOFA[2] >= 0.10                             # skrzydło drzwi salonu (0,70) nie zahacza o sofę
assert KRZESLA[0][0] >= SLUPEK[2] and KRZESLA[3][1] + KRZ <= KY1 # krzesła mieszczą się
assert UMYW_P[2] - UMYW_P[0] >= 0.35 and LOZKO[1] > BIURKO[3]

# ---- tryb luksus: wersja premium na tej samej geometrii (ściany zewn., szachty, okna, kocioł, piony bez zmian) ----
L_ZMYW = (XP + 0.04, KY0, XP + 0.49, KY0 + 0.60)                # zmywarka 45 pod kotłem gazowym
L_LODOWKA = (XP, KY1 - 0.60, XP + 0.60, KY1)                    # lodówka w zabudowie do sufitu
L_POLW = (KX1 - 1.15, BLAT[3] + 0.90, KX1, BLAT[3] + 1.70)      # półwysep 1,15 × 0,80 przy ścianie okiennej (blat pod parapetem)
L_NAWIS = 0.30                                                  # nawis blatu od strony hokerów
R_HOK = 0.19
L_HOKERY = [(L_POLW[0] + 0.30, L_POLW[3] + 0.25), (L_POLW[0] + 0.82, L_POLW[3] + 0.25)]
L_LAWKA_KOR = (0.0, 1.90, 0.45, 2.45)                           # ławka z lustrem
L_SZAFA_KOR = (0.0, 2.45, 0.50, 3.30)                           # szafa w przedpokoju
L_PRALNIA = (SZAFA_KOR[0], kor_d - 0.30, SZAFA_KOR[2], SZAFA_KOR[3])   # słupek: pralka + suszarka (wnęka + 0,30)
L_PRYSZNIC = (XR - 1.00, 0.0, XR, ls_b)                         # walk-in 1,00 × 1,46 w miejscu wanny
L_SZKLO_Y0 = 0.55                                               # szklana ścianka od 0,55 do ściany (wejście 0,55)
L_UMYW = (XP + 0.14, lw_b - 0.40, XP + 0.69, lw_b)              # szafka z blatem + umywalka nablatowa, lustro LED na obudowie szachtu
L_WC = (XP + 0.73, lw_b - 0.57, XP + 1.09, lw_b)                # WC podwieszane, stelaż w obudowie szachtu
L_GRZ = (XP + 0.75, 0.0, XP + 1.20, 0.07)                       # grzejnik drabinkowy
L_LAWA = (XL + 0.10, PDZ - 0.45, -0.95, PDZ)                    # ława tapicerowana przy ściance od sypialni
L_STOL = (XL + 0.45, PDZ - 1.25, XL + 2.05, PDZ - 0.45)         # stół 0,80 × 1,60
KRZ_L = 0.45
L_KRZESLA = [(L_STOL[0] + 0.40, L_STOL[1] - 0.05 - KRZ_L / 2), (L_STOL[2] - 0.40, L_STOL[1] - 0.05 - KRZ_L / 2),
             (L_STOL[2] + 0.05 + KRZ_L / 2, (L_STOL[1] + L_STOL[3]) / 2)]   # środki krzeseł
L_SOFA = (XL + 0.05, SALON[1] + 0.11, XL + 0.95, SALON[1] + 2.01)   # sofa 1,90 plecami do okna
L_STOLIK = (XL + 1.30, -2.75, XL + 1.90, -1.95)
L_FOTEL = (-1.68, SALON[1] + 0.05, -1.03, SALON[1] + 0.70)
L_TV = (SZACHT_SALON[0] - 0.30, SALON[1] + 0.11, SZACHT_SALON[0], SZACHT_SALON[3] - 0.10)   # konsola + TV na obudowie szachtu
L_DYWAN = (XL + 0.40, -3.15, -1.15, -1.55)
L_PANEL = (XL + 0.08, POKOJ1[3] - 0.08, -DZ - 0.02, POKOJ1[3])  # tapicerowana ściana za łóżkiem
L_LOZKO = (-2.45, POKOJ1[3] - 2.10, -0.55, L_PANEL[1])          # łóżko 180 × 200 (rama 1,90)
L_NOCNE = [(L_LOZKO[0] - 0.46, L_PANEL[1] - 0.42, L_LOZKO[0] - 0.02, L_PANEL[1]),
           (L_LOZKO[2] + 0.02, L_PANEL[1] - 0.42, -DZ - 0.02, L_PANEL[1])]
L_SZAFA_P1 = (XL + 0.55, POKOJ1[1], -1.00, POKOJ1[1] + 0.60)    # szafa do sufitu
L_TOALETKA = (XL, 2.45, XL + 0.45, 3.45)                        # toaletka przy oknie
L_PUF = (XL + 0.68, 2.95)
# samosprawdzenie wersji premium: przejścia i drzwi
assert L_POLW[1] - BLAT[3] >= 0.90 - 1e-9 and KY1 - L_POLW[3] >= 0.60   # przejście w aneksie, miejsce na hokery
assert L_POLW[0] - L_LODOWKA[2] >= 0.50 and L_HOKERY[1][0] + R_HOK <= KX1
assert XP - L_SZAFA_KOR[2] >= 0.80 and L_PRALNIA[1] - L_SZAFA_KOR[3] >= 0.60 and L_LAWKA_KOR[1] > 1.80
assert L_UMYW[2] <= L_WC[0] and L_WC[2] <= L_PRYSZNIC[0] - 0.15 and L_WC[3] == lw_b
assert L_LAWA[2] <= -DZ - 0.70 - 0.10                           # skrzydło drzwi salonu wolne
assert L_STOL[1] - 0.75 >= L_SOFA[3] and L_KRZESLA[2][1] - KRZ_L / 2 >= SZAFA_SALON[3]   # krzesła odsunięte, szafa dostępna
assert L_FOTEL[2] <= L_TV[0] - 0.10 and L_STOLIK[0] - L_SOFA[2] >= 0.35
assert L_LOZKO[1] - L_SZAFA_P1[3] >= 0.75 and L_SZAFA_P1[2] <= -DZ - 0.80 - 0.05   # łóżko – szafa, skrzydło drzwi pokoju 1
assert L_LOZKO[0] - L_TOALETKA[2] >= 0.70 - 1e-9 and L_NOCNE[1][2] - L_NOCNE[1][0] >= 0.40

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

def jodelka(r, kol=0.32, krok=0.11, c=(236, 227, 209)):
    # podłoga w jodełkę: kolumny deszczułek pod ±45°, siatka wspólna dla sąsiednich pomieszczeń
    x = math.floor(r[0] / kol) * kol
    while x < r[2] - 1e-9:
        cx0, cx1 = max(x, r[0]), min(x + kol, r[2])
        s = 1 if round(x / kol) % 2 == 0 else -1
        cmin, cmax = r[1] - max(s * cx0, s * cx1), r[3] - min(s * cx0, s * cx1)
        cc = math.floor(cmin / krok) * krok
        while cc <= cmax:
            if s == 1:
                xa, xb = max(cx0, r[1] - cc), min(cx1, r[3] - cc)
            else:
                xa, xb = max(cx0, cc - r[3]), min(cx1, cc - r[1])
            if xa < xb:
                d.line([P(xa, s * xa + cc), P(xb, s * xb + cc)], fill=c, width=2)
            cc += krok
        if cx0 > r[0]:
            d.line([P(cx0, r[1]), P(cx0, r[3])], fill=c, width=2)
        x += kol

POMIESZCZENIA = [KORYTARZ, SZAFA_KOR, SALON, SALON_USKOK, POKOJ1, LAZ_WASKA, LAZ_SZEROKA, KUCHNIA]
# 1) ściany: obrysy powiększone o ZEWN na ciemno, potem wnętrza; szczeliny DZ zostają ciemne = ściany działowe
for r in POMIESZCZENIA:
    rect(r, fill=CZERN, grow=ZEWN)
for r in POMIESZCZENIA:
    rect(r, fill=TLO)
if OTW:                                                         # usunięta ścianka: kontur przerywany
    rect(SCIANA_USUN, fill=TLO)
    if LUX:                                                     # dąb w jodełkę (poza łazienką), łazienka – płyty 0,60
        for r in (SALON, SALON_USKOK, POKOJ1, KORYTARZ, SZAFA_KOR, SCIANA_USUN, KUCHNIA):
            jodelka(r)
        for r in (LAZ_WASKA, LAZ_SZEROKA):
            for k in range(1, 7):
                if r[0] + k * 0.60 < r[2]:
                    d.line([P(r[0] + k * 0.60, r[1]), P(r[0] + k * 0.60, r[3])], fill=(228, 224, 218), width=2)
                if r[1] + k * 0.60 < r[3]:
                    d.line([P(r[0], r[1] + k * 0.60), P(r[2], r[1] + k * 0.60)], fill=(228, 224, 218), width=2)
    dashed_rect(SCIANA_USUN, ZLOTO, 3)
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
    if not LUX:
        mebel(SZAFA_KOR)
        d.line([P(SZAFA_KOR[0], kor_d), P(SZAFA_KOR[2], kor_d)], fill=CZERN, width=5)   # front zabudowy (drzwiczki)
if MEBLE and not OTW:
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
if PROP:
    # łazienka: prysznic walk-in w miejscu wanny, WC bez zmian
    rect(PRYSZNIC, fill=(232, 236, 236), outline=CZERN, width=3)
    d.line([P(PRYSZNIC[0], 0.45), P(PRYSZNIC[0], ls_b)], fill=(120, 150, 160), width=6)   # szklana ścianka
    cx, cy = P((PRYSZNIC[0] + PRYSZNIC[2]) / 2, ls_b - 0.30)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=SZARY, width=2)
    text(P((PRYSZNIC[0] + PRYSZNIC[2]) / 2, 0.75), 'prysznic', SANSB(16), fill=SZARY)
    text(P((PRYSZNIC[0] + PRYSZNIC[2]) / 2, 0.60), 'walk-in', SANSB(16), fill=SZARY)
    rect(WC, fill=MEBEL, outline=SZARY, width=3)
    x0, ytop = P(WC[0], WC[3])[0], P(0, WC[3])[1]
    x1 = P(WC[2], 0)[0]
    d.rectangle([x0, ytop, x1, ytop + round(0.17 * S)], fill=MEBEL, outline=SZARY, width=3)
    d.ellipse([x0 + 5, ytop + round(0.17 * S), x1 - 5, P(0, WC[1])[1]], fill=MEBEL, outline=SZARY, width=3)
    text((round((x0 + x1) / 2), P(0, WC[1])[1] + 16), 'WC', SANSB(16), fill=SZARY)
    mebel(UMYW_P)
    d.ellipse([P(UMYW_P[0] + 0.05, UMYW_P[3] - 0.04), P(UMYW_P[2] - 0.05, UMYW_P[1] + 0.05)], outline=SZARY, width=2)
    rect(GRZ_P, fill=SZARY)
    # aneks kuchenny: ciągła zabudowa, płyta indukcyjna, pralka pod blatem, kocioł gazowy bez zmian
    mebel(BLAT)
    for k in (0, 1):
        zx = ZLEW[0] + 0.06 + k * 0.36
        rect((zx, ZLEW[1] + 0.12, zx + 0.30, ZLEW[3] - 0.08), outline=SZARY, width=2)
    rect(KUCHENKA, fill=(70, 62, 60))
    for dx, dy in ((0.16, 0.17), (0.44, 0.17), (0.16, 0.43), (0.44, 0.43)):
        x, y = P(KUCHENKA[0] + dx, KUCHENKA[1] + dy)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(200, 192, 180), width=2)
    rect(PRALKA, outline=SZARY, width=2)
    text(P((PRALKA[0] + PRALKA[2]) / 2, PRALKA[1] + 0.44), 'pralka', SANSB(15), fill=SZARY)
    rect(KOCIOL, fill=(228, 222, 210))
    dashed_rect(KOCIOL, CZERN, 3)
    x, y = srodek(KOCIOL)
    text((x, y - 8), 'kocioł', SANSB(12))
    text((x, y + 8), 'gazowy', SANSB(12))
    text(P((ZLEW[0] + ZLEW[2]) / 2, BLAT[3] + 0.12), 'zlew', SANS(17), fill=SZARY)
    text(P((KUCHENKA[0] + KUCHENKA[2]) / 2, BLAT[3] + 0.12), 'płyta indukcyjna', SANS(17), fill=SZARY)
    mebel(SLUPEK)
    x, y = srodek(SLUPEK)
    text((x, y - 10), 'lodówka', SANSB(16), fill=SZARY)
    text((x, y + 10), '+ słupek', SANS(15), fill=SZARY)
    for kx, ky in KRZESLA:
        rect((kx, ky, kx + KRZ, ky + KRZ), fill=TLO, outline=SZARY, width=3)
    mebel(STOL)
    x, y = srodek(STOL)
    text((x, y - 10), 'stół', SANSB(16), fill=SZARY)
    text((x, y + 10), '0,80 × 1,10', SANS(14), fill=SZARY)
    # przedpokój: szafa wnękowa
    mebel(ZABUDOWA_KOR, krzyz=True)
    x, y = srodek(ZABUDOWA_KOR)
    d.rectangle([x - 30, y - 26, x + 30, y + 24], fill=MEBEL)
    text((x, y - 12), 'szafa', SANSB(16), fill=SZARY)
    text((x, y + 12), num(ZABUDOWA_KOR[3] - ZABUDOWA_KOR[1]), SANS(15), fill=SZARY)
    # sypialnia: łóżko 160 × 200, szafki nocne, szafa, biurko do pracy zdalnej
    mebel(LOZKO)
    for k in (0, 1):
        px = LOZKO[0] + 0.10 + k * 0.72
        rect((px, LOZKO[3] - 0.42, px + 0.68, LOZKO[3] - 0.10), fill=TLO, outline=SZARY, width=2)
    rect((LOZKO[0], LOZKO[1], LOZKO[2], LOZKO[3] - 0.55), fill=(228, 218, 196), outline=SZARY, width=3)
    x, y = srodek((LOZKO[0], LOZKO[1], LOZKO[2], LOZKO[3] - 0.55))
    text((x, y - 12), 'łóżko', SANSB(18), fill=SZARY)
    text((x, y + 12), '160 × 200', SANS(16), fill=SZARY)
    for r in NOCNE:
        mebel(r)
    mebel(SZAFA_P1, krzyz=True)
    x, y = srodek(SZAFA_P1)
    d.rectangle([x - 32, y - 26, x + 32, y + 24], fill=MEBEL)
    text((x, y - 12), 'szafa', SANSB(16), fill=SZARY)
    text((x, y + 12), num(SZAFA_P1[3] - SZAFA_P1[1]), SANS(15), fill=SZARY)
    rect(KRZ_B, fill=TLO, outline=SZARY, width=3)
    mebel(BIURKO)
    x, y = srodek(BIURKO)
    lbl = Image.new('RGBA', (180, 40), (0, 0, 0, 0))
    ImageDraw.Draw(lbl).text((90, 20), 'biurko 1,20', font=SANSB(16), fill=SZARY, anchor='mm')
    lbl = lbl.rotate(90, expand=True)
    img.paste(lbl, (x - 20, y - 90), lbl)
    # salon: sofa, stolik kawowy, szafka RTV
    mebel(SOFA)
    rect((SOFA[0], SOFA[3] - 0.25, SOFA[2], SOFA[3]), fill=(228, 218, 196), outline=SZARY, width=2)
    for k in (1, 2):
        xx = SOFA[0] + k * (SOFA[2] - SOFA[0]) / 3
        d.line([P(xx, SOFA[1] + 0.05), P(xx, SOFA[3] - 0.25)], fill=SZARY, width=2)
    text(P((SOFA[0] + SOFA[2]) / 2, SOFA[1] + 0.30), 'sofa', SANSB(17), fill=SZARY)
    mebel(STOLIK_K)
    mebel(RTV, 'szafka RTV', fs=16)
if LUX:
    KAMIEN, CIEMNY, TAPIC = (238, 235, 230), (52, 44, 42), (214, 200, 176)
    def napis(xy, linie, fs=15, kolor=SZARY):
        x, y = xy
        for i, s_ in enumerate(linie):
            text((x, y + (i - (len(linie) - 1) / 2) * (fs + 4)), s_, SANSB(fs) if i == 0 else SANS(fs - 1), fill=kolor)
    def pion(xy, s_, fs=15):                                    # napis obrócony o 90°
        lbl = Image.new('RGBA', (260, 40), (0, 0, 0, 0))
        ImageDraw.Draw(lbl).text((130, 20), s_, font=SANSB(fs), fill=SZARY, anchor='mm')
        lbl = lbl.rotate(90, expand=True)
        img.paste(lbl, (xy[0] - 20, xy[1] - 130), lbl)
    # --- łazienka: walk-in z deszczownicą, WC podwieszane, umywalka nablatowa, lustro LED ---
    rect(L_PRYSZNIC, fill=CIEMNY, outline=CZERN, width=3)
    d.line([P(L_PRYSZNIC[0], L_SZKLO_Y0), P(L_PRYSZNIC[0], ls_b)], fill=(120, 150, 160), width=6)   # szklana ścianka
    d.line([P(L_PRYSZNIC[2] - 0.08, 0.12), P(L_PRYSZNIC[2] - 0.08, ls_b - 0.12)], fill=ZLOTO, width=4)   # odpływ liniowy
    cx, cy = P((L_PRYSZNIC[0] + L_PRYSZNIC[2]) / 2, 1.02)
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], outline=ZLOTO, width=4)   # deszczownica Ø 30
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=ZLOTO)
    napis(P((L_PRYSZNIC[0] + L_PRYSZNIC[2]) / 2, 0.42), ['prysznic', 'walk-in', 'deszczownica'], 15, TLO)
    rect(L_GRZ, fill=SZARY)
    mebel(L_UMYW)
    rect((L_UMYW[0] + 0.03, L_UMYW[1] + 0.03, L_UMYW[2] - 0.03, L_UMYW[3]), fill=KAMIEN, outline=SZARY, width=2)
    d.ellipse([P(L_UMYW[0] + 0.12, L_UMYW[3] - 0.07), P(L_UMYW[2] - 0.12, L_UMYW[1] + 0.08)], fill=TLO, outline=SZARY, width=2)
    d.line([P(L_UMYW[0] + 0.02, lw_b - 0.02), P(L_UMYW[2] - 0.02, lw_b - 0.02)], fill=ZLOTO, width=5)   # lustro LED
    x0, ytop = P(L_WC[0], L_WC[3])[0], P(0, L_WC[3])[1]
    x1 = P(L_WC[2], 0)[0]
    d.rectangle([x0, ytop, x1, ytop + round(0.12 * S)], fill=(228, 222, 210), outline=SZARY, width=2)   # stelaż w obudowie
    d.ellipse([x0 + 5, ytop + round(0.12 * S), x1 - 5, P(0, L_WC[1])[1]], fill=MEBEL, outline=SZARY, width=3)
    text((round((x0 + x1) / 2), P(0, L_WC[1])[1] + 15), 'WC', SANSB(15), fill=SZARY)
    # drzwi przesuwne do łazienki (po stronie przedpokoju): otwór 0,60, skrzydło odsunięte wzdłuż ściany
    rect((kor_s - 0.01, 0.10, XP + 0.01, 0.70), fill=TLO)
    rect((kor_s - 0.05, 0.66, kor_s - 0.01, 1.32), fill=CZERN)
    dashed(P(kor_s - 0.03, 0.10), P(kor_s - 0.03, 0.66), SZARY, 3, 10, 7)
    ax, ay = P(kor_s - 0.13, 0.62)
    d.line([(ax, ay), (ax, ay - 46)], fill=SZARY, width=3)
    d.polygon([(ax, ay - 56), (ax - 8, ay - 42), (ax + 8, ay - 42)], fill=SZARY)
    # --- aneks: zabudowa z kamiennym blatem, płyta indukcyjna, zlew podwieszany, zmywarka pod kotłem ---
    rect(BLAT, fill=KAMIEN, outline=SZARY, width=3)
    rect((ZLEW[0] + 0.14, ZLEW[1] + 0.12, ZLEW[2] - 0.14, ZLEW[3] - 0.10), outline=SZARY, width=2)
    rect(KUCHENKA, fill=(40, 34, 33))
    for dx, dy in ((0.16, 0.17), (0.44, 0.17), (0.16, 0.43), (0.44, 0.43)):
        x, y = P(KUCHENKA[0] + dx, KUCHENKA[1] + dy)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=(200, 192, 180), width=2)
    rect(L_ZMYW, outline=SZARY, width=2)
    text(P((L_ZMYW[0] + L_ZMYW[2]) / 2, L_ZMYW[1] + 0.44), 'zmywarka', SANSB(12), fill=SZARY)
    rect(KOCIOL, fill=(228, 222, 210))
    dashed_rect(KOCIOL, CZERN, 3)
    x, y = srodek(KOCIOL)
    text((x, y - 8), 'kocioł', SANSB(12))
    text((x, y + 8), 'gazowy', SANSB(12))
    text(P((ZLEW[0] + ZLEW[2]) / 2, BLAT[3] + 0.12), 'zlew', SANS(17), fill=SZARY)
    text(P((KUCHENKA[0] + KUCHENKA[2]) / 2, BLAT[3] + 0.12), 'płyta indukcyjna', SANS(17), fill=SZARY)
    mebel(L_LODOWKA)
    napis(srodek(L_LODOWKA), ['lodówka', 'zabudowa'], 14)
    rect(L_POLW, fill=KAMIEN, outline=SZARY, width=3)
    dashed(P(L_POLW[0], L_POLW[3] - L_NAWIS), P(L_POLW[2], L_POLW[3] - L_NAWIS), SZARY, 2, 10, 7)
    text(P((L_POLW[0] + L_POLW[2]) / 2, L_POLW[1] + 0.25), 'półwysep', SANSB(16), fill=SZARY)
    for hx, hy in L_HOKERY:
        x, y = P(hx, hy)
        r_ = round(R_HOK * S)
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=TLO, outline=SZARY, width=3)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=ZLOTO)
    # --- przedpokój: szafa, ławka z lustrem, słupek pralka + suszarka ---
    mebel(L_SZAFA_KOR, krzyz=True)
    x, y = srodek(L_SZAFA_KOR)
    d.rectangle([x - 30, y - 26, x + 30, y + 24], fill=MEBEL)
    text((x, y - 12), 'szafa', SANSB(16), fill=SZARY)
    text((x, y + 12), num(L_SZAFA_KOR[3] - L_SZAFA_KOR[1]), SANS(15), fill=SZARY)
    rect(L_LAWKA_KOR, fill=TAPIC, outline=SZARY, width=3)
    d.line([P(0.03, L_LAWKA_KOR[1] + 0.04), P(0.03, L_LAWKA_KOR[3] - 0.04)], fill=ZLOTO, width=6)   # lustro
    napis(srodek(L_LAWKA_KOR), ['ławka', '+ lustro'], 14)
    mebel(L_PRALNIA)
    d.line([P(L_PRALNIA[0], L_PRALNIA[1]), P(L_PRALNIA[2], L_PRALNIA[1])], fill=CZERN, width=5)
    napis(srodek(L_PRALNIA), ['pralka +', 'suszarka'], 14)
    # --- salon: część wypoczynkowa (TV na obudowie szachtu) i jadalnia z ławą ---
    rect(L_DYWAN, fill=(243, 237, 224), outline=(226, 216, 198), width=2)
    mebel(L_SOFA)
    rect((L_SOFA[0], L_SOFA[1], L_SOFA[0] + 0.24, L_SOFA[3]), fill=TAPIC, outline=SZARY, width=2)   # oparcie od okna
    for yy_ in (L_SOFA[1] + 0.18, L_SOFA[3] - 0.18):
        d.line([P(L_SOFA[0] + 0.24, yy_), P(L_SOFA[2], yy_)], fill=SZARY, width=2)
    x, y = srodek(L_SOFA)
    pion((x + 14, y), 'sofa 1,90', 16)
    d.ellipse([P(L_STOLIK[0], L_STOLIK[3]), P(L_STOLIK[2], L_STOLIK[1])], fill=KAMIEN, outline=SZARY, width=3)
    mebel(L_FOTEL)
    rect((L_FOTEL[0], L_FOTEL[1], L_FOTEL[2], L_FOTEL[1] + 0.18), fill=TAPIC, outline=SZARY, width=2)
    text(P((L_FOTEL[0] + L_FOTEL[2]) / 2, L_FOTEL[1] + 0.42), 'fotel', SANSB(14), fill=SZARY)
    mebel(L_TV)
    rect((L_TV[2] - 0.05, L_TV[1] + 0.08, L_TV[2], L_TV[3] - 0.08), fill=CZERN)   # TV na ścianie z kamienia
    pion((srodek(L_TV)[0] - 2, srodek(L_TV)[1]), 'ściana TV', 13)
    mebel(L_LAWA)
    rect((L_LAWA[0], L_LAWA[3] - 0.15, L_LAWA[2], L_LAWA[3]), fill=TAPIC, outline=SZARY, width=2)
    text(P((L_LAWA[0] + L_LAWA[2]) / 2 + 0.70, L_LAWA[1] + 0.15), 'ława tapicerowana', SANSB(14), fill=SZARY)
    for kx, ky in L_KRZESLA:
        rect((kx - KRZ_L / 2, ky - KRZ_L / 2, kx + KRZ_L / 2, ky + KRZ_L / 2), fill=TLO, outline=SZARY, width=3)
    mebel(L_STOL)
    x, y = srodek(L_STOL)
    d.ellipse([x - 30, y - 30, x + 30, y + 30], outline=ZLOTO, width=3)   # lampa wisząca
    text((x - 74, y - 10), 'stół', SANSB(16), fill=SZARY)
    text((x - 74, y + 10), '0,80 × 1,60', SANS(14), fill=SZARY)
    # --- sypialnia: łóżko 180 × 200 z tapicerowaną ścianą, szafa do sufitu, toaletka ---
    rect(L_PANEL, fill=TAPIC, outline=ZLOTO, width=2)
    mebel(L_LOZKO)
    for k in (0, 1):
        px = L_LOZKO[0] + 0.12 + k * 0.85
        rect((px, L_LOZKO[3] - 0.45, px + 0.81, L_LOZKO[3] - 0.10), fill=TLO, outline=SZARY, width=2)
    rect((L_LOZKO[0], L_LOZKO[1], L_LOZKO[2], L_LOZKO[3] - 0.58), fill=(228, 218, 196), outline=SZARY, width=3)
    rect((L_LOZKO[0] + 0.02, L_LOZKO[1] + 0.10, L_LOZKO[2] - 0.02, L_LOZKO[1] + 0.40), fill=(222, 196, 140))   # pled
    x, y = srodek((L_LOZKO[0], L_LOZKO[1] + 0.40, L_LOZKO[2], L_LOZKO[3] - 0.58))
    text((x, y - 12), 'łóżko', SANSB(18), fill=SZARY)
    text((x, y + 12), '180 × 200', SANS(16), fill=SZARY)
    for r in L_NOCNE:
        mebel(r)
        x, y = srodek(r)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=ZLOTO, width=3)
    mebel(L_SZAFA_P1, krzyz=True)
    x, y = srodek(L_SZAFA_P1)
    d.rectangle([x - 62, y - 26, x + 62, y + 24], fill=MEBEL)
    text((x, y - 12), 'szafa do sufitu', SANSB(15), fill=SZARY)
    text((x, y + 12), num(L_SZAFA_P1[2] - L_SZAFA_P1[0]), SANS(15), fill=SZARY)
    mebel(L_TOALETKA)
    d.line([P(L_TOALETKA[0] + 0.03, L_TOALETKA[1] + 0.25), P(L_TOALETKA[0] + 0.03, L_TOALETKA[3] - 0.25)], fill=ZLOTO, width=5)   # lustro LED
    pion(srodek(L_TOALETKA), 'toaletka', 15)
    x, y = P(*L_PUF)
    d.ellipse([x - 28, y - 28, x + 28, y + 28], fill=TAPIC, outline=SZARY, width=3)
rect(SZACHT_SALON, outline=CZERN, width=3)                      # krawędź szachtu nad obrysem szafy
if not LUX:
    x, y = srodek(SZAFA_KOR)                                    # wnęka w korytarzu – podpis w obu wariantach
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

DZIENNA = r2(A['korytarz'] + A['kuchnia'])                     # propozycja: przedpokój + aneks kuchenny z jadalnią
assert r2(DZIENNA + A['salon'] + A['pokój 1'] + A['łazienka']) == POW_CEL
if PROP:
    opis(-1.95, -2.05, 'POKÓJ 2 · SALON', A['salon'], f'{xx_(sal_g, sal_d)} − szacht {xx_(sz_d, sz_g)}')
    x, y = P(-1.62, 1.62)
    text((x, y - 40), 'POKÓJ 1 · SYPIALNIA', SANSB(26))
    text((x, y + 2), f'{num(A["pokój 1"])} m²', SANSB(28), fill=ZLOTO_T)
    text((x, y + 40), xx_(p1_g, p1_d), SANS(22), fill=SZARY)
    x, y = P(1.72, 3.03)
    d.rectangle([x - 150, y - 70, x + 150, y + 72], fill=TLO)
    for i, (s, f, c) in enumerate([('STREFA DZIENNA', SANSB(28), CZERN), (f'{num(DZIENNA)} m²', SANSB(28), ZLOTO_T),
                                   ('przedpokój + aneks', SANS(21), SZARY), ('kuchenny z jadalnią', SANS(21), SZARY)]):
        text((x, y - 50 + i * 34), s, f, fill=c)
elif LUX:
    def opis_lux(cx, cy, linie, pol=160, wys=60):
        x, y = P(cx, cy)
        d.rectangle([x - pol, y - wys, x + pol, y + wys], fill=TLO)
        for i, (s_, f, c) in enumerate(linie):
            text((x, y - (len(linie) - 1) * 17 + i * 34), s_, f, fill=c)
    opis_lux(-1.62, -1.42, [('POKÓJ 2 · SALON', SANSB(24), CZERN), (f'{num(A["salon"])} m²', SANSB(26), ZLOTO_T), ('z jadalnią', SANS(20), SZARY)], 150, 52)
    opis_lux(-2.00, 1.91, [('POKÓJ 1 · SYPIALNIA', SANSB(22), CZERN), (f'{num(A["pokój 1"])} m²', SANSB(24), ZLOTO_T)], 145, 36)
    opis_lux(1.55, 2.84, [('STREFA DZIENNA', SANSB(26), CZERN), (f'{num(DZIENNA)} m²', SANSB(26), ZLOTO_T),
                          ('przedpokój + aneks', SANS(20), SZARY), ('z półwyspem', SANS(20), SZARY)], 148, 70)
else:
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
if PROP:                                                        # opis zmian z korzyściami
    bx, by = 1545, 1405
    text((bx, by), 'CO ZYSKUJĄ PAŃSTWO', SANSB(26), anchor='lm')
    d.line([(bx, by + 24), (bx + 120, by + 24)], fill=ZLOTO, width=3)
    PUNKTY = [
        ('Większa strefa dzienna', f'kuchnia otwarta na przedpokój ({num(DZIENNA)} m²),', 'stół dla 4 osób przy oknie'),
        ('Wygodna sypialnia', 'łóżko 160 × 200, szafki nocne', f'i szafa {num(SZAFA_P1[3] - SZAFA_P1[1])} m'),
        ('Miejsce do pracy zdalnej', 'biurko 1,20 m przy oknie w sypialni', ''),
        ('Więcej miejsca do przechowywania', f'szafa w przedpokoju {num(ZABUDOWA_KOR[3] - ZABUDOWA_KOR[1])} m, szafa w salonie', f'{num(szafa)} m, pełna zabudowa kuchenna'),
        ('Nowoczesna łazienka', 'prysznic walk-in w miejscu wanny', ''),
    ]
    yy = by + 62
    for i, (t, l1, l2) in enumerate(PUNKTY):
        d.ellipse([bx, yy - 14, bx + 28, yy + 14], fill=ZLOTO)
        text((bx + 14, yy + 1), str(i + 1), SANSB(17), fill=TLO)
        text((bx + 42, yy), t, SANSB(22), anchor='lm')
        for l in (l1, l2):
            if l:
                yy += 30
                text((bx + 42, yy), l, SANS(20), fill=SZARY, anchor='lm')
        yy += 44
if LUX:                                                         # kluczowe elementy wersji premium
    bx, by = 1545, 1405
    text((bx, by), 'WERSJA PREMIUM – CO ZAWIERA', SANSB(26), anchor='lm')
    d.line([(bx, by + 24), (bx + 120, by + 24)], fill=ZLOTO, width=3)
    PUNKTY = [
        ('Salon z jadalnią', 'stół 0,80 × 1,60 z ławą (do 6 osób), sofa, fotel'),
        ('Aneks z półwyspem', 'płyta indukcyjna, lodówka w zabudowie, 2 hokery'),
        ('Sypialnia z łóżkiem 180 × 200', 'tapicerowana ściana, szafa do sufitu, toaletka'),
        ('Łazienka premium', 'walk-in 1,00 × 1,46 z deszczownicą, WC podwieszane'),
        ('Przedpokój', 'szafa, ławka z lustrem, słupek pralka + suszarka'),
        ('Wykończenie', 'dąb w jodełkę, kamień, mosiężne detale'),
    ]
    yy = by + 60
    for i, (t, l1) in enumerate(PUNKTY):
        d.ellipse([bx, yy - 14, bx + 28, yy + 14], fill=ZLOTO)
        text((bx + 14, yy + 1), str(i + 1), SANSB(17), fill=TLO)
        text((bx + 42, yy), t, SANSB(22), anchor='lm')
        text((bx + 42, yy + 28), l1, SANS(19), fill=SZARY, anchor='lm')
        yy += 78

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
if LUX:
    TYTUL = 'Propozycja aranżacji – wersja premium · ul. Murarska, Wrocław'
    PODTYTUL = f'{num(SUMA)} m²  ·  2 pokoje  ·  aranżacja w standardzie premium'
elif PROP:
    TYTUL = 'Nowa propozycja aranżacji – ul. Murarska, Wrocław'
    PODTYTUL = f'{num(SUMA)} m²  ·  2 pokoje  ·  propozycja podziału przestrzeni'
elif KONC:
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
text((LX + 90, yy), ('drzwi z kierunkiem otwierania (wejście, pokój 1 0,80 · salon 0,70); łazienka 0,60 – drzwi przesuwne' if LUX else
                    'drzwi z kierunkiem otwierania (wejście, pokój 1' + ('' if PROP else ', kuchnia') + ' 0,80 · salon 0,70 · łazienka 0,60)'), SANS(23), anchor='lm')
yy = LY + 136
d.rectangle([LX, yy - 9, LX + 70, yy + 9], fill=CZERN)
text((LX + 90, yy), f'ściany: działowe {num(DZ)} m; zewnętrzne – grubość poglądowa', SANS(23), anchor='lm')
yy = LY + 180
d.rectangle([LX, yy - 14, LX + 70, yy + 14], fill=(214, 207, 196), outline=CZERN, width=2)
for k in range(0, 70, 12):
    d.line([(LX + k, yy + 13), (LX + min(k + 27, 70), yy + 13 - (min(k + 27, 70) - k))], fill=SZARY, width=2)
text((LX + 90, yy), 'szacht (pion instalacyjny)', SANS(23), anchor='lm')
yy = LY + 224
if OTW:
    dashed((LX, yy - 8), (LX + 70, yy - 8), ZLOTO, 3, 14, 8)
    dashed((LX, yy + 8), (LX + 70, yy + 8), ZLOTO, 3, 14, 8)
    text((LX + 90, yy), 'ścianka działowa do usunięcia (propozycja: otwarcie kuchni na przedpokój)', SANS(23), anchor='lm')
    text((LX, yy + 52), 'Propozycja poglądowa – zmiany ścian działowych wymagają sprawdzenia konstrukcji i ewentualnych zgód (wspólnota/nadzór budowlany).', SANSB(21), fill=ZALOZ, anchor='lm')
    text((LX, yy + 88), 'Kocioł gazowy pozostaje w kuchni. Przy instalacji gazowej otwarcie kuchni wymaga sprawdzenia przepisów (m.in. wentylacji, ewentualnie drzwi lub ścianki).', SANS(20), fill=ZALOZ, anchor='lm')
    if LUX:
        text((LX, yy + 122), 'Pralka w przedpokoju wymaga doprowadzenia wody i odpływu; ściana TV na obudowie szachtu i blat półwyspu pod parapetem (0,93) – do sprawdzenia na miejscu.', SANS(20), fill=ZALOZ, anchor='lm')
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
if OTW:
    text((W // 2, H - 36), f'Powierzchnie wg obecnego układu (razem {num(POW_CEL)} m² wg księgi wieczystej; pas po usuniętej ściance ok. {num(pole(SCIANA_USUN))} m² niewliczony). Meble przykładowe.', SANS(20), fill=SZARY)
elif KONC:
    text((W // 2, H - 40), f'Plan poglądowy. Wymiary wnętrz orientacyjne (pomiar taśmą), uzgodnione z powierzchnią {num(POW_CEL)} m² wg księgi wieczystej.', SANS(22), fill=SZARY)
else:
    text((W // 2, H - 64), f'Wymiary orientacyjne, uzgodnione z powierzchnią {num(POW_CEL)} m²; pomiary taśmą z dokładnością ok. ±1–2 cm.', SANS(20), fill=SZARY)
    text((W // 2, H - 30), 'Szkic poglądowy na podstawie pomiarów i zdjęć – nie jest dokumentacją techniczną.', SANS(22), fill=SZARY)

img.save(OUT + '.jpg', quality=92)
img.save(OUT + '.pdf', resolution=200)
print('wolne w kuchni', num(WOLNE_KUCHNIA), '| k =', round(K_LIN, 5), {k: num(v) for k, v in A.items()}, 'suma', num(SUMA), '| cofnięcie', num(COFNIECIE), '| pokój 1 poza korytarzem o', num(WYSTAJE))
