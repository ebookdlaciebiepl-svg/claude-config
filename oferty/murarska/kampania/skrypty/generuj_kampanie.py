# Kampania MURARSKA (Meta: FB + IG): karuzela 4:5 (1080x1350) + rolka 9:16 (1080x1920, 30 s) + okładka.
# Koncept „Dziś / Po odświeżeniu”: zdjęcie stanu obecnego nad wizualizacją AI (każda wizualizacja z etykietą).
# Uzycie: python3 -I generuj_kampanie.py ZRODLA_DIR OUT_DIR   (ZRODLA: 16.jpg..25.jpg, poza repo)
# Rolka: klatki RGB -> ffmpeg (bez muzyki, cicha ścieżka AAC). Teksty sprawdzane na kontrast >= 4.5:1.
# Rolki w „stylu 1” (styl1(): pasek górny z flagami i Metrohouse, pasek dolny z kontaktem, śnieg) – karuzela bez zmian.
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
REPO = '/home/user/claude-config'
FD = f'{REPO}/assets/fonty'
LOGO = f'{REPO}/assets/logo/logo-ciemne-tlo.webp'
BANER = f'{REPO}/assets/baner/baner-kontakt.webp'
BLACK, GOLD, LIGHT, WHITE = (20, 12, 12), (206, 168, 82), (243, 235, 221), (255, 255, 255)
GOLD_D, GOLD_L = (174, 137, 54), (246, 219, 141)
SERIF = lambda s: ImageFont.truetype(f'{FD}/cormorant-garamond-700.ttf', s)
SANS = lambda s: ImageFont.truetype(f'{FD}/montserrat-500.ttf', s)
SANSB = lambda s: ImageFont.truetype(f'{FD}/montserrat-700.ttf', s)
URL = 'www.nieruchomosci-bez-stresu.org'
AI_LABEL = 'Wizualizacja – propozycja aranżacji'

# Dane oferty 1:1 (nie zaokrąglać); cena/m² liczona i sprawdzona
CENA, M2 = 430000, 42
assert round(CENA / M2) == 10238
CENA_S, CENA_M2_S = '430 000 zł', '10 238 zł/m²'

# ---------- kontrast (WCAG) ----------
WORST = [99, '']
BOXES = []   # prostokąty napisów bieżącej klatki – śnieg (styl1) ich nie zasłania
def _L(a):
    a = np.asarray(a, dtype=float) / 255
    a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return a @ np.array([0.2126, 0.7152, 0.0722])

def text(img, xy, s, f, fill, anchor='la', check=True):
    """Tekst z asercją kontrastu względem najjaśniejszego i najciemniejszego piksela tła pod napisem."""
    d = ImageDraw.Draw(img)
    box = d.textbbox(xy, s, font=f, anchor=anchor); BOXES.append(box)
    if check:
        box = (max(0, box[0]), max(0, box[1]), min(img.width, box[2]), min(img.height, box[3]))
        L = _L(img.convert('RGB').crop(box))
        lt = _L(np.array([fill[:3]]))[0]
        c = min((max(lt, x) + 0.05) / (min(lt, x) + 0.05) for x in (L.min(), L.max()))
        assert c >= 4.5, f'za niski kontrast {c:.2f}:1 dla {s!r}'
        if c < WORST[0]: WORST[:] = [c, s]
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def fit(s, mk, start, maxw, d=ImageDraw.Draw(Image.new('L', (1, 1)))):
    size = start
    while d.textlength(s, font=mk(size)) > maxw: size -= 2
    return mk(size)

# ---------- obrazy ----------
def src(n): return Image.open(f'{SRC}/{n}.jpg').convert('RGB')

def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height)  # skala jednolita – proporcje zachowane
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = round((im.width - w) * fx), round((im.height - h) * fy)
    return im.crop((x0, y0, x0 + w, y0 + h))

def warm(im, real):
    # ten sam lekki „preset” dla wszystkich: delikatnie mniej nasycone, ciepło
    im = ImageEnhance.Color(im).enhance(0.92 if real else 0.95)
    return Image.blend(im, Image.new('RGB', im.size, (255, 236, 205)), 0.04)

def kb(base, w, h, p, z=1.07):
    # Ken Burns: najazd 1.00 -> z, subpikselowo (bez drgań)
    zz = 1 + (z - 1) * p
    bw, bh = base.width / zz, base.height / zz
    x0, y0 = (base.width - bw) / 2, (base.height - bh) / 2
    return base.transform((w, h), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC)

def rmask(w, h, r):
    m = Image.new('L', (w * 3, h * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), r * 3, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def panel(img, box, alpha=0.78, r=24, outline=None):
    x0, y0, x1, y1 = map(int, box)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1, y1), r, fill=BLACK + (round(255 * alpha),),
                                         outline=outline, width=2 if outline else 0)
    img.alpha_composite(ov)

def pill(img, x, y, s, f, kind):
    """Etykieta przy lewej krawędzi zdjęcia: real = jasna ramka, ai = złota; tło ciemne (czytelne na każdym kadrze)."""
    d = ImageDraw.Draw(img)
    tw = d.textlength(s, font=f); ph = round(f.size * 1.75); pw = round(tw + f.size * 1.4)
    panel(img, (x, y, x + pw, y + ph), alpha=0.86, r=ph // 2, outline=(GOLD if kind == 'ai' else LIGHT) + (255,))
    text(img, (x + pw / 2, y + ph / 2), s, f, GOLD_L if kind == 'ai' else WHITE, 'mm')
    return y + ph

def gold_frame(img, box, w=3):
    ImageDraw.Draw(img).rectangle(box, outline=GOLD, width=w)

def put_photo(img, ph, x, y, real, f_tag, f_lab, tag=True):
    """Zdjęcie + obowiązkowe oznaczenie: realne „DZIŚ · stan obecny”, AI „PO ODŚWIEŻENIU” + „Wizualizacja – …”."""
    img.paste(ph, (x, y)); gold_frame(img, (x, y, x + ph.width - 1, y + ph.height - 1))
    if not tag: return
    if real:
        pill(img, x + 24, y + 22, 'DZIŚ · stan obecny', f_tag, 'real')
    else:
        yy = pill(img, x + 24, y + 22, 'PO ODŚWIEŻENIU', f_tag, 'ai')
        pill(img, x + 24, yy + 10, AI_LABEL, f_lab, 'ai')

def logo_round(size):
    l = Image.open(LOGO).convert('RGB').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse((4, 4, size * 4 - 4, size * 4 - 4), fill=255)
    return l, m.resize((size, size), Image.LANCZOS)

def gold_rule(img, cx, y, half):
    d = ImageDraw.Draw(img)
    for i in range(-half, half):  # cienka linia z gradientem złota #AE8936 -> #F6DB8D -> #AE8936
        u = 1 - abs(i) / half
        c = tuple(round(a + (b - a) * u) for a, b in zip(GOLD_D, GOLD_L))
        d.line((cx + i, y, cx + i, y + 2), fill=c)

def arrow_right(d, x, y, length, color, w=4):
    d.line((x, y, x + length, y), fill=color, width=w)
    d.polygon([(x + length + 4, y), (x + length - 14, y - 10), (x + length - 14, y + 10)], fill=color)

def dark_bg(w, h, n=20, fx=0.5):
    b = cover(src(n), w, h, fx).filter(ImageFilter.GaussianBlur(28))
    b = ImageEnhance.Brightness(b).enhance(0.28).convert('RGBA')
    b.alpha_composite(Image.new('RGBA', (w, h), BLACK + (150,)))
    return b

# Pary „Dziś -> po odświeżeniu”: (nazwa, realne, AI, fy realnego, fy AI)
PAIRS = [
    ('POKÓJ', 17, 20, 0.55, 0.55),
    ('KUCHNIA', 22, 19, 0.45, 0.5),
    ('ŁAZIENKA', 23, 18, 0.6, 0.55),
    ('KORYTARZ', 21, 25, 0.5, 0.5),
]
ATUTY = [
    'Dostępne od zaraz – pełne umeblowanie i wyposażenie',
    'Wymienione okna na wschód i zachód – słonecznie i cicho',
    'Własne ogrzewanie gazowe – piec dwufunkcyjny',
    'Domofon i światłowód · piwnica 3 m²',
    'Park Zachodni i Park Pilczycki w pobliżu',
    'Tramwaje i autobusy przy ul. Legnickiej',
    'Szkoły, sklepy, ogólnodostępne parkingi',
]
DANE = [
    ('LOKALIZACJA', 'Wrocław, ul. Murarska', 'Fabryczna – okolica Pilczyc i Kozanowa'),
    ('POWIERZCHNIA', '42 m²', 'wg księgi wieczystej · wysokość 2,42 m'),
    ('UKŁAD', '2 osobne pokoje', '+ oddzielna kuchnia, łazienka z wanną, korytarz'),
    ('BUDYNEK', '2. piętro', 'kamienica z 1930 r., 3 kondygnacje'),
    ('CZYNSZ', 'ok. 400 zł/mies.', 'obejmuje m.in. wodę, ścieki, śmieci, administrację'),
    ('CENA', CENA_S, CENA_M2_S),
]

# =====================================================================
# KARUZELA 1080x1350
# =====================================================================
CW, CH, CM = 1080, 1350, 60

def c_header(img, title, sub, y=70):
    text(img, (CW / 2, y), title, fit(title, SERIF, 86, CW - 2 * CM), GOLD, 'ma')
    gold_rule(img, CW // 2, y + 104, 170)
    if sub: text(img, (CW / 2, y + 128), sub, fit(sub, SANS, 36, CW - 2 * CM), LIGHT, 'ma')

def c_footer(img, n, k=10):
    f = SANS(26)
    text(img, (CM, CH - 52), 'ul. Murarska, Wrocław · 42 m² · ' + CENA_S, f, LIGHT, 'ls')
    text(img, (CW - CM, CH - 52), f'{n}/{k}', f, GOLD, 'rs')

def c_logo(img, size=96, xy=None):
    l, m = logo_round(size); img.paste(l, xy or (CW - size - 36, 36), m)

def slide_hook():
    img = Image.new('RGBA', (CW, CH), BLACK + (255,))
    hero = warm(cover(src(20), CW, 780, 0.5, 0.5), False)
    img.paste(hero, (0, 0))
    yy = pill(img, 32, 32, 'PO ODŚWIEŻENIU', SANSB(28), 'ai'); pill(img, 32, yy + 10, AI_LABEL, SANS(26), 'ai')
    c_logo(img, 110)
    # wstawka „dziś”
    iw, ih = 380, 255
    ins = warm(cover(src(17), iw, ih), True)
    x, y = 40, 780 - ih - 40
    img.paste(ins, (x, y)); gold_frame(img, (x - 1, y - 1, x + iw, y + ih), 4)
    pill(img, x + 14, y + 14, 'DZIŚ · stan obecny', SANSB(22), 'real')
    ImageDraw.Draw(img).line((0, 780, CW, 780), fill=GOLD, width=4)
    t1 = '42 m² W KAMIENICY Z 1930 R.'
    text(img, (CW / 2, 820), t1, fit(t1, SERIF, 92, CW - 2 * CM), GOLD, 'ma')
    text(img, (CW / 2, 935), CENA_S, SANSB(104), WHITE, 'ma')
    text(img, (CW / 2, 1070), CENA_M2_S + ' · 2 osobne pokoje · od zaraz', fit('x' * 44, SANS, 36, CW - 2 * CM), LIGHT, 'ma')
    text(img, (CW / 2, 1125), 'Wrocław, ul. Murarska (Fabryczna)', SANS(36), LIGHT, 'ma')
    f = SANSB(32); s = 'PROSZĘ PRZESUNĄĆ: DZIŚ I PO ODŚWIEŻENIU'
    d = ImageDraw.Draw(img); tw = d.textlength(s, font=f)
    x0 = (CW - tw - 70) / 2
    text(img, (x0, 1235), s, f, GOLD, 'lm'); arrow_right(d, x0 + tw + 18, 1235, 46, GOLD)
    return img

def slide_pair(n, name, real, ai, fyr, fya):
    img = dark_bg(CW, CH, ai)
    c_header(img, name, 'Dziś  |  po odświeżeniu – propozycja aranżacji')
    pw, ph = CW - 2 * CM, 470
    put_photo(img, warm(cover(src(real), pw, ph, 0.5, fyr), True), CM, 250, True, SANSB(28), SANS(26))
    put_photo(img, warm(cover(src(ai), pw, ph, 0.5, fya), False), CM, 250 + ph + 24, False, SANSB(28), SANS(26))
    c_footer(img, n)
    return img

def slide_dane(n):
    img = dark_bg(CW, CH, 24)
    c_header(img, 'NAJWAŻNIEJSZE DANE', None)
    panel(img, (CM, 215, CW - CM, 1250), 0.72, 28, GOLD + (255,))
    y = 250
    for i, (k, v, s) in enumerate(DANE):
        text(img, (CM + 50, y), k, SANSB(24), GOLD, 'la')
        cena = k == 'CENA'
        text(img, (CM + 50, y + 34), v, SANSB(58 if cena else 46), GOLD_L if cena else WHITE, 'la')
        text(img, (CM + 50, y + (104 if cena else 92)), s, fit(s, SANS, 28, CW - 2 * CM - 100), LIGHT, 'la')
        y += 168
        if i < len(DANE) - 1:
            ImageDraw.Draw(img).line((CM + 50, y - 20, CW - CM - 50, y - 20), fill=GOLD_D, width=1)
    c_footer(img, n)
    return img

def bullet(tg, x, y, s, f, maxw, ck=True, lh=None):
    """Punkt listy: jedna czcionka dla wszystkich; za długi tekst łamany po „ – ” na dwie linie."""
    lh = lh or round(f.size * 1.3)
    d = ImageDraw.Draw(tg)
    lines = [s]
    if d.textlength(s, font=f) > maxw - 40:  # łam po „ – ”, a bez myślnika – po słowach, możliwie po równo
        if ' – ' in s: lines = [s.split(' – ')[0] + ' –', s.split(' – ')[1]]
        else:
            w = s.split(); k = min(range(1, len(w)), key=lambda i: abs(d.textlength(' '.join(w[:i]), font=f) - d.textlength(' '.join(w[i:]), font=f)))
            lines = [' '.join(w[:k]), ' '.join(w[k:])]
    assert all(d.textlength(l, font=f) <= maxw - 40 for l in lines), s
    y0 = y - (len(lines) - 1) * lh / 2
    d.ellipse((x, y0 - 8, x + 16, y0 + 8), fill=GOLD + (255,))
    for i, l in enumerate(lines): text(tg, (x + 40, y0 + i * lh), l, f, WHITE + (255,), 'lm', ck)

def bullet_list(img, items, x, y, f, maxw, step):
    for s in items:
        bullet(img, x, y, s, f, maxw); y += step
    return y

def slide_atuty(n):
    img = dark_bg(CW, CH, 22)
    c_header(img, 'LOKALIZACJA I ATUTY', 'Cicha boczna uliczka, dużo zieleni')
    panel(img, (CM, 270, CW - CM, 1250), 0.72, 28, GOLD + (255,))
    bullet_list(img, ATUTY, CM + 50, 365, SANS(36), CW - 2 * CM - 100, 130)
    c_footer(img, n)
    return img

def slide_plan(n):
    img = dark_bg(CW, CH, 24)
    c_header(img, 'PLAN I NOWY UKŁAD', None)
    pw = (CW - 2 * CM - 24) // 2; ph = 470
    put_photo(img, plan_img('plan-mieszkania.jpg', pw, ph), CM, 260, True, None, None, tag=False)
    put_photo(img, plan_img('plan-propozycja-aranzacji.jpg', pw, ph), CM + pw + 24, 260, True, None, None, tag=False)
    # etykiety nad planami (na ciemnym tle – nie zasłaniają wymiarów)
    pill(img, CM, 196, 'Plan z wymiarami – stan obecny', SANSB(22), 'real')
    pill(img, CM + pw + 24, 196, 'Propozycja aranżacji', SANSB(22), 'ai')
    td = cover(src(24).crop((0, 110, 1448, 1086)), CW - 2 * CM, 440, 0.5, 0.5)
    put_photo(img, td, CM, 755, False, None, None, tag=False)
    yy = pill(img, CM + 20, 775, 'WIZUALIZACJA 3D', SANSB(26), 'ai'); pill(img, CM + 20, yy + 8, AI_LABEL, SANS(24), 'ai')
    s = 'Propozycja poglądowa – zmiany układu wymagają sprawdzenia i ewentualnych zgód.'
    text(img, (CW / 2, 1225), s, fit(s, SANS, 24, CW - 2 * CM), LIGHT, 'ma')
    c_footer(img, n)
    return img

def plan_img(name, w, h):
    # rysunek planu z repo (bez legendy i tytułu), wyśrodkowany na jasnym tle planu
    p = Image.open(f'{REPO}/oferty/murarska/plan/{name}').convert('RGB').crop((470, 300, 2020, 1905))
    p.thumbnail((w - 16, h - 16), Image.LANCZOS)
    bg = Image.new('RGB', (w, h), p.getpixel((5, 5))); bg.paste(p, ((w - p.width) // 2, (h - p.height) // 2))
    return bg

def slide_credipass(n):
    img = dark_bg(CW, CH, 19)
    c_header(img, 'BONUS DLA KUPUJĄCYCH', None)
    panel(img, (CM, 230, CW - CM, 1250), 0.74, 28, GOLD + (255,))
    text(img, (CW / 2, 300), 'Bezpłatne wyliczenie', SERIF(84), GOLD_L, 'ma')
    text(img, (CW / 2, 395), 'zdolności kredytowej', SERIF(84), GOLD_L, 'ma')
    text(img, (CW / 2, 530), 'w 30 minut', SANSB(76), WHITE, 'ma')
    gold_rule(img, CW // 2, 650, 200)
    for i, s in enumerate(['ze specjalistą Credipass', 'w biurze Metrohouse, ul. Kniaziewicza 38', 'przy gorącej kawie']):
        text(img, (CW / 2, 700 + i * 70), s, fit(s, SANS, 40, CW - 2 * CM - 100), WHITE, 'ma')
    for i, s in enumerate(['Zapraszamy też na prezentację mieszkania.', 'Proszę wysłać wiadomość – umówimy termin.']):
        text(img, (CW / 2, 1010 + i * 62), s, fit(s, SANSB, 36, CW - 2 * CM - 100), GOLD, 'ma')
    c_footer(img, n)
    return img

def endboard(w, h, top, lsize, cta=None):
    img = Image.new('RGBA', (w, h), BLACK + (255,))
    l, m = logo_round(lsize); img.paste(l, ((w - lsize) // 2, top), m)
    y = top + lsize + 50
    if cta:
        for s, f, c in cta:
            text(img, (w / 2, y), s, fit(s, f[0], f[1], w - 200), c, 'ma'); y += round(f[1] * 1.35)
        y += 20
    b = Image.open(BANER).convert('RGB'); bw = w - 120
    b = b.resize((bw, round(b.height * bw / b.width)), Image.LANCZOS)  # proporcje banera zachowane
    img.paste(b, (60, y)); y += b.height + 40
    text(img, (w / 2, y), URL, SANSB(38), GOLD, 'ma')
    return img, y

def slide_kontakt(n):
    img, _ = endboard(CW, CH, 90, 330, [
        ('Zapraszamy na prezentację', (SERIF, 76), GOLD_L),
        ('Proszę wysłać wiadomość lub zadzwonić', (SANS, 38), WHITE)])
    c_footer(img, n)
    return img

# =====================================================================
# ROLKA 1080x1920, 30 fps
# =====================================================================
W, H, FPS = 1080, 1920, 30
RW, RH, RY1, RY2 = W - 2 * 40, 520, 520, 1060   # dwa kadry 1000x520, w strefie 250..1580
LOGO_S, LOGO_M = logo_round(130)
# strefa bezpieczna Reels: kluczowy tekst w y 250..1520, x < 960
SAFE = (250, 1520, 960)

# ---------- „styl 1” – wspólna oprawa rolek (wzór: rolka BF z flagami) ----------
# Paski wycięte 1:1 z klatek rolki-wzoru (mediana klatek, bez płatków); flagi wchodzą po jednej, z każdym nowym zdjęciem.
PASEK_G, PASEK_D = (Image.open(f'{REPO}/assets/baner/pasek-{n}.png').convert('RGB') for n in ('gorny', 'dolny'))
FLAGI_X = (120, 220, 318, 416, 514, 612, 712)   # początek pola flagi w pasku: PL, UK, UA, KR, IT, CN; 712 = koniec
SNIEG = np.random.default_rng(7).random((110, 4))  # płatek: x, faza y, wielkość (większy = szybszy), faza kołysania
KROPKI = {d: rmask(d, d, d / 2) for d in range(4, 15)}

def styl1(img, t, flagi=6, logo=True):
    """Gotowa klatka -> RGB: śnieg (omija napisy z text()), pasek górny z `flagi` flagami, pasek dolny, „RYNEK WTÓRNY”."""
    img = img.convert('RGBA'); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x, ph, v, k in SNIEG:
        m.paste(KROPKI[round(4 + 10 * v * v)], (round(x * W + 14 * np.sin(0.9 * t + 6.28 * k)), round((ph * H + (60 + 80 * v) * t) % H)))
    for b in BOXES: d.rectangle((b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8), fill=0)
    img.paste(WHITE, (0, 0), m)
    img.paste(PASEK_G, (0, 0)); img.paste(PASEK_D, (0, H - PASEK_D.height))
    d = ImageDraw.Draw(img)
    d.rectangle((FLAGI_X[flagi], 0, 712, 88), fill=PASEK_G.getpixel((116, 40)))   # flagi, które jeszcze nie weszły
    f = SANSB(30); s = 'RYNEK WTÓRNY'; pw = round(d.textlength(s, font=f)) + 60   # złota pigułka jak etykieta we wzorze
    d.rounded_rectangle((40, 116, 40 + pw, 174), 29, fill=GOLD)
    text(img, (40 + pw / 2, 145), s, f, BLACK, 'mm')
    if logo: img.paste(LOGO_S, (W - 130 - 40, 112), LOGO_M)   # logo marki zawsze w tym samym rogu, pod paskiem
    return img.convert('RGB')

def faded(img, a, draw):
    # a >= 1: rysuj wprost na klatce (z asercją kontrastu); a < 1: na warstwie z przezroczystością (wejście)
    if a >= 1: return draw(img, True)
    if a <= 0: return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ov, False)
    ov.putalpha(Image.eval(ov.getchannel('A'), lambda v: round(v * a)))
    img.alpha_composite(ov)

def r_header(img, l1, l2, a=1.0, dy=0):
    def dr(tg, ck):
        if l1 is None:  # hook: tytuł szeryfowy + cena bezszeryfowa (czytelne cyfry)
            h = '42 m² W KAMIENICY Z 1930 R.'
            text(tg, (W / 2, 272), h, fit(h, SERIF, 96, 840), GOLD + (255,), 'ma', ck)
            text(tg, (W / 2, 372), l2, fit(l2, SANSB, 66, 840), WHITE + (255,), 'ma', ck)
            gold_rule(tg, W // 2, 470, 160); return
        text(tg, (W / 2, 290 + dy), l1, fit(l1, SERIF, 96, 840), GOLD + (255,), 'ma', ck)
        gold_rule(tg, W // 2, 408 + dy, 160)
        text(tg, (W / 2, 432 + dy), l2, fit(l2, SANS, 42, 840), LIGHT + (255,), 'ma', ck)
    faded(img, a, dr)

BASES = {}
def base(n, real, fy):
    k = (n, fy)
    if k not in BASES: BASES[k] = warm(cover(src(n), round(RW * 1.07), round(RH * 1.07), 0.5, fy), real)
    return BASES[k]

def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)

def sc_pair(t, dur, pair, l1, l2, first=False):
    name, real, ai, fyr, fya = pair
    img = dark_bg(W, H, ai).copy()
    a = 1 if first else ease(t / 0.35)
    r_header(img, l1, l2, a)
    p = t / dur
    A = kb(base(real, True, fyr), RW, RH, p)
    B = kb(base(ai, False, fya), RW, RH, p)
    # zdjęcie „dziś” od razu; wizualizacja odsłaniana złotą kurtyną od lewej (0,5–1,2 s)
    put_photo(img, A, 40, RY1, True, SANSB(30), SANS(28))
    u = ease((t - (0.25 if first else 0.5)) / (0.5 if first else 0.7))
    if u > 0:
        cut = round(RW * u)
        layer = img.copy(); put_photo(layer, B, 40, RY2, False, SANSB(30), SANS(28))
        if u < 1:
            m = Image.new('L', (W, H), 255); ImageDraw.Draw(m).rectangle((40 + cut, RY2, W, RY2 + RH), fill=0)
            img = Image.composite(layer, img, m)
            ImageDraw.Draw(img).line((40 + cut, RY2 - 6, 40 + cut, RY2 + RH + 6), fill=GOLD_L, width=6)
        else:
            img = layer
    return img

def sc_dane(t, dur, dy=0, dane=DANE):
    img = dark_bg(W, H, 24).copy()
    r_header(img, 'NAJWAŻNIEJSZE DANE', 'Wrocław, ul. Murarska', ease(t / 0.3), dy)
    panel(img, (60, 500 + dy, 1020, 524 + dy + 166 * len(dane)), 0.75, 28, GOLD + (255,))
    y = 530 + dy
    for i, (k, v, s) in enumerate(dane):
        a = ease((t - 0.15 - 0.22 * i) / 0.3)
        if a <= 0: break
        cena = k == 'CENA'
        def dr(tg, ck, y=y, k=k, v=v, s=s, cena=cena):
            for xy, st, f, c in [((110, y), k, SANSB(26), GOLD), ((110, y + 34), v, SANSB(60 if cena else 48), GOLD_L if cena else WHITE),
                                 ((110, y + (108 if cena else 96)), s, fit(s, SANS, 30, 840), LIGHT)]:
                text(tg, xy, st, f, c + (255,), 'la', ck)
        faded(img, a, dr)
        y += 166
    return img

def sc_atuty(t, dur):
    img = dark_bg(W, H, 22).copy()
    r_header(img, 'LOKALIZACJA I ATUTY', 'Cicha boczna uliczka, dużo zieleni', ease(t / 0.3))
    panel(img, (60, 500, 1020, 1520), 0.75, 28, GOLD + (255,))
    y = 580
    for i, s in enumerate(ATUTY):
        a = ease((t - 0.15 - 0.2 * i) / 0.3)
        if a <= 0: break
        faded(img, a, lambda tg, ck, y=y, s=s: bullet(tg, 100, y, s, SANS(38), 860, ck))
        y += 134
    return img

def sc_plan(t, dur):
    img = dark_bg(W, H, 24).copy()
    r_header(img, 'PLAN I NOWY UKŁAD', 'z wymiarami + propozycja aranżacji', ease(t / 0.3))
    put_photo(img, plan_img('plan-mieszkania.jpg', RW, RH), 40, RY1, True, None, None, tag=False)
    pill(img, 64, RY1 + 20, 'Plan – stan obecny', SANSB(28), 'real')
    td = kb(cover(src(24).crop((0, 110, 1448, 1086)), round(RW * 1.07), round(RH * 1.07)), RW, RH, t / dur)
    put_photo(img, td, 40, RY2, True, None, None, tag=False)
    yy = pill(img, 64, RY2 + 20, 'WIZUALIZACJA 3D', SANSB(30), 'ai')
    pill(img, 64, yy + 10, AI_LABEL, SANS(28), 'ai')
    return img

def sc_cta(t, dur, dy=0):
    img = dark_bg(W, H, 19).copy()
    a = ease(t / 0.3)
    panel(img, (60, 300 + dy, 1020, 1520), 0.8, 28, GOLD + (255,))
    faded(img, a, lambda ov, ck: cta_text(ov, ck, dy))
    return img

def cta_text(ov, ck, dy=0):
    rows = [('Zapraszamy na prezentację', SERIF, 80, GOLD_L, 360), ('BONUS', SANSB, 34, GOLD, 520),
            ('Bezpłatne wyliczenie', SERIF, 84, WHITE, 580), ('zdolności kredytowej', SERIF, 84, WHITE, 675),
            ('w 30 minut', SANSB, 70, GOLD_L, 800), ('ze specjalistą Credipass', SANS, 40, WHITE, 935),
            ('biuro Metrohouse, ul. Kniaziewicza 38', SANS, 40, WHITE, 995), ('przy gorącej kawie', SANS, 40, WHITE, 1055)]
    for s, mk, sz, c, y in rows: text(ov, (W / 2, y + dy), s, fit(s, mk, sz, 840), c + (255,), 'ma', ck)
    gold_rule(ov, W // 2, 1150 + dy, 200)
    # przycisk
    f = SANSB(44); s = 'PROSZĘ WYSŁAĆ WIADOMOŚĆ'; d = ImageDraw.Draw(ov); tw = d.textlength(s, font=f)
    bw = min(tw + 100, 860); x0 = (W - bw) / 2
    d.rounded_rectangle((x0, 1210 + dy, x0 + bw, 1320 + dy), 55, fill=GOLD + (255,))
    text(ov, (W / 2, 1265 + dy), s, fit(s, SANSB, 44, bw - 80), BLACK + (255,), 'mm', ck)
    text(ov, (W / 2, 1380 + dy), 'tel. 572 518 617', SANSB(46), WHITE + (255,), 'ma', ck)

END = None
def sc_end(t, dur):
    global END
    if END is None:
        END, _ = endboard(W, H, 300, 520, [('Maciej Styczek · METROHOUSE Wrocław', (SANSB, 40), WHITE)])
    a = ease(t / 0.4)
    return Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), END, a) if a < 1 else END.copy()

SCENES = [  # (czas trwania, funkcja)
    (3.8, lambda t, d: sc_pair(t, d, PAIRS[0], None, CENA_S + ' · ' + CENA_M2_S, first=True)),
    (2.8, lambda t, d: sc_pair(t, d, PAIRS[1], 'KUCHNIA', 'Oddzielna, z oknem')),
    (2.8, lambda t, d: sc_pair(t, d, PAIRS[2], 'ŁAZIENKA', 'Z wanną')),
    (2.8, lambda t, d: sc_pair(t, d, PAIRS[3], 'KORYTARZ', 'Wysokość pomieszczeń 2,42 m')),
    (4.0, sc_dane),
    (3.8, sc_atuty),
    (3.2, sc_plan),
    (3.8, sc_cta),
    (2.6, sc_end),
]

_s = np.cumsum([d for d, _ in SCENES])
FLAGI_T = (0, 0.25, _s[0], _s[0] + 0.5, _s[1], _s[1] + 0.5)   # nowa flaga z każdym nowym zdjęciem: start sceny, odsłonięcie wizualizacji

def frame_at(t, flagi=None):
    BOXES.clear(); t0 = 0
    for i, (dur, fn) in enumerate(SCENES):
        if t < t0 + dur or i == len(SCENES) - 1:   # plansza końcowa ma duże logo – bez logo w rogu
            return styl1(fn(t - t0, dur), t, flagi or sum(t >= x for x in FLAGI_T), i < len(SCENES) - 1)
        t0 += dur

def encode(mp4, frame_fn, n):
    # klatki RGB -> H.264 + cicha ścieżka AAC (bez muzyki)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '128k', mp4]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n): pr.stdin.write(frame_fn(i / FPS).tobytes())
    pr.stdin.close(); assert pr.wait() == 0

def main():
    os.makedirs(OUT, exist_ok=True)
    # --- karuzela ---
    slides = [slide_hook()]
    for i, p in enumerate(PAIRS): slides.append(slide_pair(i + 2, *p))
    slides += [slide_dane(6), slide_atuty(7), slide_plan(8), slide_credipass(9), slide_kontakt(10)]
    assert len(slides) == 10
    for i, s in enumerate(slides, 1):
        assert s.size == (CW, CH)
        s.convert('RGB').save(f'{OUT}/karuzela-{i:02d}.jpg', quality=92)
    print(f'karuzela: {len(slides)} slajdów; najniższy kontrast {WORST[0]:.2f}:1 ({WORST[1]!r})')
    # --- rolka ---
    total = sum(d for d, _ in SCENES); n = round(total * FPS)
    # kontrola kontrastu tekstów rolki: klatki końcowe scen, teksty na panelach/pigułkach (asercje w text())
    for dur, fn in SCENES: fn(dur - 0.01, dur)
    frame_at(3.7, 6).save(f'{OUT}/okladka-kampania.jpg', quality=92)   # okładka: komplet flag
    encode(f'{OUT}/rolka-kampania.mp4', frame_at, n)
    print(f'rolka: {total:.1f} s, {n} klatek; najniższy kontrast {WORST[0]:.2f}:1 ({WORST[1]!r})')

if __name__ == '__main__': main()  # import = same helpery (generuj_rolke_v2.py)
