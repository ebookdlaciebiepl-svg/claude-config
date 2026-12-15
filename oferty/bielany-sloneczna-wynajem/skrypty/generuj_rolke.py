# Rolka „WYNAJEM” – dom (bliźniak), Bielany Wrocławskie, ul. Słoneczna (oferta Metrohouse WDFEJY463).
# Pełny ekran 9:16, oprawa „styl 1” (pasek z flagami, śnieg, pasek kontaktowy), pigułka „WYNAJEM”, oryginalne logo, portret i plakietka Metrohouse z assets/.
# Użycie: python3 -I generuj_rolke.py FOTO_DIR OUT_DIR [czasy klatek kontrolnych…]
#   FOTO_DIR: zdjęcia z ogłoszenia NN.jpg (kolejność jak w ogłoszeniu, 00 = pierwsze) – poza repo.
# Helpery (tekst z asercją kontrastu, panele, paski, śnieg, plansza końcowa, kodowanie): murarska/kampania/skrypty/generuj_kampanie.py.
# shot/caption/trans przeniesione z generuj_rolke_v2.py (tamten moduł przy imporcie wczytuje zdjęcia Murarskiej).
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../murarska/kampania/skrypty'))
import generuj_kampanie as g
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Akcent marki: żółty #FFCD00 (zamiast dawnego złota) i grube kroje jak we wzorach zleceniodawcy – podmiana w silniku Murarskiej
ZOLTY = (255, 205, 0)
g.GOLD = g.GOLD_L = g.GOLD_D = ZOLTY
WASKI = lambda s: ImageFont.truetype(f'{g.FD}/barlow-condensed-900-italic.ttf', s)   # hasła, tytuły, dolny pasek
CIEZKI = lambda s: ImageFont.truetype(f'{g.FD}/montserrat-900.ttf', s)               # ceny, telefon, pigułka
g.SERIF = WASKI   # tytuły rysowane przez silnik (r_header) też wąskim krojem

W, H, FPS = g.W, g.H, g.FPS
PASEK_G, PASEK_D = 211, 1768   # górny pasek 0..210, dolny od 1768 – wymiary z assets/wzory/rolka-okladka-wzor-styl-1.jpg
DY_PASEK = PASEK_G - 96        # o tyle niżej niż w silniku Murarskiej (pasek 96 px): kadry, pigułka, plansza końcowa
ETYKIETA = 'WYNAJEM'
ADRES = 'Bielany Wrocławskie, ul. Słoneczna'   # bez numeru domu

# ---------- dane oferty 1:1 (dane-oferty.md) ----------
HOOK = ('DOM DO WYNAJĘCIA', [(ADRES, g.SANSB, 44, g.WHITE),
                             ('201 m² · 4 pokoje · działka 455 m²', g.SANSB, 42, g.WHITE),
                             ('7 000 zł miesięcznie', CIEZKI, 52, g.GOLD_L)])
CAP = lambda t, s: (t, [(s, g.SANS, 42, g.LIGHT)])
CAPS = [HOOK, CAP('SALON Z JADALNIĄ', 'Duża wspólna przestrzeń na parterze'), CAP('KOMINEK', 'Klimatyzacja · rolety antywłamaniowe'),
        CAP('KUCHNIA', 'Meble na zamówienie · sprzęt AGD'), CAP('SYPIALNIE', '3 niezależne pokoje na piętrze'),
        CAP('ŁAZIENKA', 'Z wanną'), CAP('TARAS', 'Kameralny, z wyjściem do ogrodu'), CAP('OGRÓD', 'Działka 455 m² · altana z miejscem na grill')]
DANE = [('CZYNSZ NAJMU', '7 000 zł miesięcznie', '+ opłaty i media 1 200 zł miesięcznie'),
        ('POWIERZCHNIA', '201 m²', 'działka 455 m² · bliźniak z 2000 r. · garaż'),
        ('POKOJE', '4 pokoje', '3 niezależne pokoje na piętrze + salon'),
        ('KAUCJA', '12 000 zł', 'najem okazjonalny · minimum 12 miesięcy'),
        ('DOSTĘPNY', 'od 15.12.2026 r.', 'pełne umeblowanie i wyposażenie')]
CTA = [('ZAPRASZAM NA PREZENTACJĘ', g.SERIF, 104, g.GOLD_L, 400), ('DOM DO WYNAJĘCIA', CIEZKI, 40, g.GOLD, 560),
       (ADRES, g.SANS, 42, g.WHITE, 630), ('201 m² · 4 pokoje · 7 000 zł miesięcznie', g.SANSB, 42, g.WHITE, 700),
       ('MACIEJ STYCZEK', g.SERIF, 92, g.WHITE, 1130), ('METROHOUSE Wrocław · oferta nr WDFEJY463', g.SANS, 36, g.LIGHT, 1250)]
TEL = '572 518 617'

# Kontrola: na rolce tylko liczby z ogłoszenia, bez numeru domu
TXT = ' | '.join([c[0] + ' | ' + ' | '.join(l[0] for l in c[1]) for c in CAPS] + [' | '.join(r) for r in DANE] + [r[0] for r in CTA])
assert set(re.findall(r'\d+', TXT)) <= {'201', '4', '455', '7', '000', '1', '200', '2000', '3', '12', '15', '2026', '463'}, TXT
assert not re.search(r'Słoneczna \d', TXT) and '7 000 zł' in TXT and '12 000 zł' in TXT and '1 200 zł' in TXT

# ---------- ujęcia (z generuj_rolke_v2.py) ----------
def shot(n, a, b):
    """Kadr 9:16 w ruchu a -> b; (środek x, środek y, zoom) – zoom 1 = pełna wysokość zdjęcia."""
    im = g.warm(g.src(n), True)
    full = min(1, im.height * W / H / im.width)
    s = W / (full / max(a[2], b[2]) * im.width)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if s > 1: im = im.filter(ImageFilter.UnsharpMask(2, 50, 2))   # zdjęcia z ogłoszenia są mniejsze niż kadr
    def at(lt, total):
        p = min(1, lt / total)
        cx, cy, z = (u + (v - u) * p for u, v in zip(a, b))
        ww = full / z * im.width; hh = ww * H / W; x0, y0 = cx * im.width - ww / 2, cy * im.height - hh / 2
        assert x0 > -1 and y0 > -1 and x0 + ww < im.width + 1 and y0 + hh < im.height + 1, f'kadr poza obrazem {n}'
        img = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + ww, y0 + hh), Image.BICUBIC).convert('RGBA')
        img.alpha_composite(SCRIM)
        out = Image.new('RGBA', (W, H), g.BLACK + (255,)); out.paste(img, (0, DY_PASEK)); return out   # kadr niżej: górny pasek jest wyższy niż w silniku Murarskiej
    return at

def _scrim():
    a = np.zeros((H, W), np.uint8)
    a[:520] = np.linspace(150, 0, 520)[:, None]; a[1000:] = np.linspace(0, 190, H - 1000)[:, None]
    return Image.merge('RGBA', [Image.new('L', (W, H), v) for v in g.BLACK] + [Image.fromarray(a)])
SCRIM = _scrim()

def caption(img, title, lines):
    """Podpis w dolnej tercji, w strefie bezpiecznej: tytuł szeryfowy, żółta linia, fakty z ogłoszenia."""
    top = 1500 - 246 - 64 * (len(lines) - 1)
    assert top >= g.SAFE[0] and 1500 <= g.SAFE[1] and 960 <= g.SAFE[2]
    g.panel(img, (60, top, 960, 1500), 0.86, 24, g.GOLD + (255,))
    g.text(img, (510, top + 24), title, g.fit(title, g.SERIF, 100, 820), g.GOLD + (255,), 'ma')
    g.gold_rule(img, 510, top + 142, 160)
    for i, (s, mk, sz, c) in enumerate(lines):
        g.text(img, (510, top + 164 + 64 * i), s, g.fit(s, mk, sz, 820), c + (255,), 'ma')

def _aa(draw):
    m = Image.new('L', (W * 2, H * 2), 0); draw(ImageDraw.Draw(m)); return m.resize((W, H), Image.BILINEAR)

def trans(kind, A, B, u):
    """Przejście A -> B, u 0..1: zasłona ze złotą linią (wipe-*), koło (iris), przesunięcie (push-*), przenikanie (fade)."""
    if kind == 'fade': return Image.blend(A, B, u)
    if kind.startswith('push'):
        dx, dy = {'push-up': (0, -1), 'push-left': (-1, 0), 'push-down': (0, 1)}[kind]
        ox, oy = round(dx * W * u), round(dy * H * u)
        out = Image.new('RGBA', (W, H), g.BLACK + (255,)); out.paste(A, (ox, oy)); out.paste(B, (ox - dx * W, oy - dy * H))
        sx, sy = ox + W * (dx < 0), oy + H * (dy < 0)
        ImageDraw.Draw(out).line((sx, 0, sx, H) if dx else (0, sy, W, sy), fill=g.GOLD, width=6)
        return out
    if kind == 'iris':
        r = 2 * 1220 * u; box = (W - r, 2 * 880 - r, W + r, 2 * 880 + r)
        mask, line = _aa(lambda d: d.ellipse(box, fill=255)), _aa(lambda d: d.ellipse(box, outline=255, width=14))
    else:
        if kind == 'wipe-right': c = 2 * W * u; poly = [(0, 0), (c, 0), (c, 2 * H), (0, 2 * H)]
        elif kind == 'wipe-down': c = 2 * H * u; poly = [(0, 0), (2 * W, 0), (2 * W, c), (0, c)]
        else: k = 520; c = -k + (2 * W + 2 * k) * u; poly = [(0, 0), (c + k, 0), (c - k, 2 * H), (0, 2 * H)]  # wipe-diag
        mask, line = _aa(lambda d: d.polygon(poly, fill=255)), _aa(lambda d: d.line(poly[1:3], fill=255, width=14))
    out = Image.composite(B, A, mask)
    out.paste(Image.new('RGBA', (W, H), g.GOLD + (255,)), (0, 0), line)
    return out

# ---------- plansze ----------
BG = {}
def bg(n):
    if n not in BG: BG[n] = g.dark_bg(W, H, n)
    return BG[n].copy()

def sc_dane(t, dur, dy=70):
    img = bg('17')
    g.r_header(img, 'NAJWAŻNIEJSZE DANE', ADRES, g.ease(t / 0.3), dy)
    g.panel(img, (60, 500 + dy, 960, 524 + dy + 166 * len(DANE)), 0.75, 28, g.GOLD + (255,))
    y = 530 + dy
    for i, (k, v, s) in enumerate(DANE):
        a = g.ease((t - 0.15 - 0.2 * i) / 0.3)
        if a <= 0: break
        def dr(tg, ck, y=y, k=k, v=v, s=s, cena=i == 0):
            for xy, st, f, c in [((110, y), k, g.SANSB(26), g.GOLD), ((110, y + 34), v, CIEZKI(58 if cena else 48), g.GOLD_L if cena else g.WHITE),
                                 ((110, y + (106 if cena else 96)), s, g.fit(s, g.SANS, 30, 800), g.LIGHT)]:
                g.text(tg, xy, st, f, c + (255,), 'la', ck)
        g.faded(img, a, dr); y += 166
    return img

def sc_cta(t, dur):
    img = bg('01')
    g.panel(img, (60, 340, 960, 1500), 0.8, 28, g.GOLD + (255,))
    def dr(ov, ck):
        for s, mk, sz, c, y in CTA: g.text(ov, (510, y), s, g.fit(s, mk, sz, 820), c + (255,), 'ma', ck)
        g.gold_rule(ov, 510, 800, 200)
        f = CIEZKI(76); s = 'tel. ' + TEL; bw = ImageDraw.Draw(ov).textlength(s, font=f) + 110; x0 = 510 - bw / 2
        ImageDraw.Draw(ov).rounded_rectangle((x0, 880, x0 + bw, 1040), 80, fill=g.GOLD + (255,))   # przycisk z telefonem
        g.text(ov, (510, 960), s, f, g.BLACK + (255,), 'mm', ck)
    g.faded(img, g.ease(t / 0.3), dr)
    return img

# ---------- oryginalne elementy marki (pliki zleceniodawcy w assets/, bez zmiany kolorów i proporcji) ----------
def _wez(p, h=None, box=None):
    im = Image.open(f'{g.REPO}/assets/{p}').convert('RGB')
    if box: im = im.crop(box)
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if h else im
IKONA = _wez('logo/logo-domek-ikona.png', 114, (72, 72, 952, 952))   # ikona z ramką, rozmiar jak we wzorze
PLAK = _wez('baner/metrohouse-gwiazdki.png')                         # plakietka Metrohouse z 5 gwiazdkami (wycinek 1:1 ze wzoru okładki)
FLAGI = [_wez(f'flagi/{n}.png') for n in ('pl', 'uk', 'ua', 'kr', 'it', 'cn')]
FLAGI_X = (191, 281, 373, 464, 555, 646)                             # pozycje flag jak we wzorze (y = 64)
TLO = IKONA.getpixel((0, 0))                                        # czerń tła plików marki – plansza końcowa bez widocznych szwów

def endboard():
    """Plansza końcowa: logo poziome; portret + kod QR do WhatsApp; telefon; plakietka Metrohouse z gwiazdkami; adres strony."""
    img = Image.new('RGBA', (W, H), TLO + (255,)); boxes = []
    def wklej(im, x, y): img.paste(im, (x, y)); boxes.append((x, y, x + im.width, y + im.height))
    lg = _wez('logo/logo-domek-poziome.png', 300); wklej(lg, (W - lg.width) // 2, 296)
    wklej(_wez('portret/maciej-styczek.jpg', 440), 70, 620)
    qr = _wez('qr/whatsapp-572518617.png'); k = qr.width + 24; x, y = 950 - k, 632   # QR 1:1 (bez skalowania), biała karta ze żółtą ramką
    ImageDraw.Draw(img).rounded_rectangle((x, y, x + k, y + k), 22, fill=g.WHITE, outline=g.GOLD, width=4)
    img.paste(qr, (x + 12, y + 12)); boxes.append((x, y, x + k, y + k))
    n = len(g.BOXES)
    g.text(img, (x + k / 2, y + k + 16), 'Napisz na WhatsApp', g.SANSB(32), g.GOLD, 'ma')
    g.text(img, (W / 2, 1110), 'tel. ' + TEL, CIEZKI(80), g.WHITE, 'ma')
    wklej(PLAK, (W - PLAK.width) // 2, 1236)
    g.text(img, (W / 2, 1440), g.URL, g.SANSB(38), g.GOLD, 'ma')
    assert all(bx[0] >= 40 and bx[2] <= 1040 and bx[3] <= g.SAFE[1] for bx in boxes)
    return img, boxes + list(g.BOXES[n:])
END, END_BOXES = endboard()
def sc_end(lt, total):
    g.BOXES.extend(END_BOXES)   # śnieg omija logo, portret, telefon i plakietkę
    a = g.ease(lt / 0.4)
    return Image.blend(Image.new('RGBA', (W, H), TLO + (255,)), END, a) if a < 1 else END.copy()

# ---------- sekwencja: (ujęcie, podpis, czas pełnej widoczności, przejście do następnego, czas przejścia) ----------
SEQ = [
    (shot('01', (0.50, 0.5, 1), (0.57, 0.5, 1.06)), CAPS[0], 2.2, 'wipe-diag', 0.7),   # front domu – hook
    (shot('03', (0.40, 0.5, 1), (0.58, 0.5, 1)), CAPS[1], 1.3, 'push-left', 0.5),      # salon z jadalnią
    (shot('09', (0.62, 0.5, 1), (0.79, 0.5, 1)), CAPS[2], 1.2, 'iris', 0.7),           # salonik z kominkiem
    (shot('04', (0.54, 0.5, 1), (0.62, 0.5, 1.06)), CAPS[3], 1.2, 'push-up', 0.5),     # kuchnia
    (shot('11', (0.55, 0.5, 1), (0.70, 0.5, 1)), CAPS[4], 1.2, 'wipe-right', 0.7),     # sypialnia
    (shot('15', (0.50, 0.5, 1), (0.54, 0.5, 1.06)), CAPS[5], 1.1, 'push-down', 0.5),   # łazienka
    (shot('02', (0.58, 0.5, 1.05), (0.50, 0.5, 1)), CAPS[6], 1.2, 'wipe-down', 0.7),   # taras od ogrodu
    (shot('17', (0.42, 0.5, 1.05), (0.56, 0.5, 1)), CAPS[7], 1.4, 'fade', 0.4),        # ogród
    (sc_dane, None, 4.2, 'cut', 0), (sc_cta, None, 3.6, 'cut', 0), (sc_end, None, 3.6, 'cut', 0),
]
assert all(a[3] != b[3] for a, b in zip(SEQ[:8], SEQ[1:8]))
assert len(SEQ) >= 6   # żadne dwa kolejne przejścia nie są takie same
V, t = [], 0   # dla ujęcia: (początek widoczności, czas widoczności, początek przejścia, koniec)
for i, (_, _, hold, _, T) in enumerate(SEQ):
    Tin = SEQ[i - 1][4] if i else 0
    V.append((t - Tin, Tin + hold + T, t + hold, t + hold + T)); t += hold + T
TOTAL = t

def fr(k, t, cap=True):
    img = SEQ[k][0](t - V[k][0], V[k][1])
    if cap and SEQ[k][1]: caption(img, *SEQ[k][1])
    return img

def blend(i, t, u):
    """Przejście; podpisy nigdy naraz – poprzedni gaśnie do połowy przejścia, potem wchodzi następny (jak v3 Murarskiej)."""
    ca, cb = SEQ[i][1], SEQ[i + 1][1]
    img = trans(SEQ[i][3], fr(i, t, False), fr(i + 1, t, False), u)
    c = ca if u < 0.5 else cb
    if not c: return img
    nxt = img.copy(); caption(nxt, *c); return Image.blend(img, nxt, abs(1 - 2 * u))

def styl1(img, t, flagi):
    """Oprawa „styl 1” wg wzoru okładki: śnieg (omija napisy), górny pasek (ikona logo, flagi, plakietka Metrohouse z gwiazdkami),
    dolny pasek bez logo (żółta linia, nazwisko, telefon), pigułka „WYNAJEM” tuż pod górnym paskiem."""
    img = img.convert('RGBA'); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x, ph, v, k in g.SNIEG:   # śnieg jak w g.styl1
        m.paste(g.KROPKI[round(4 + 10 * v * v)], (round(x * W + 14 * np.sin(0.9 * t + 6.28 * k)), round((ph * H + (60 + 80 * v) * t) % H)))
    for b in g.BOXES: d.rectangle((b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8), fill=0)
    img.paste(g.WHITE, (0, 0), m); out = img.convert('RGB'); d = ImageDraw.Draw(out)
    d.rectangle((0, 0, W, PASEK_G - 1), fill=TLO); out.paste(IKONA, (42, 45)); out.paste(PLAK, (732, 38))
    for fl, x in list(zip(FLAGI, FLAGI_X))[:flagi]: out.paste(fl, (x, 64))   # miejsca flag, które jeszcze nie weszły, zostają czarne
    d.rectangle((0, PASEK_D, W, H), fill=TLO); d.rectangle((0, PASEK_D, W, PASEK_D + 4), fill=g.GOLD)
    d.text((50, 1834), 'MACIEJ STYCZEK · METROHOUSE WROCŁAW', font=WASKI(42), fill=g.WHITE, anchor='ls')   # jak we wzorze: wąski pochylony krój
    d.text((50, 1896), TEL, font=WASKI(54), fill=g.GOLD, anchor='ls')
    f = CIEZKI(30); pw = round(d.textlength(ETYKIETA, font=f)) + 60; y = PASEK_G + 20
    d.rounded_rectangle((40, y, 40 + pw, y + 58), 29, fill=g.GOLD)
    g.text(out, (40 + pw / 2, y + 29), ETYKIETA, f, g.BLACK, 'mm')
    return out

def frame_at(t, flagi=None):
    g.BOXES.clear()
    i = next((k for k, v in enumerate(V) if t < v[3]), len(SEQ) - 1)
    mid = t > V[i][2] and i < len(SEQ) - 1 and SEQ[i][4]
    img = blend(i, t, g.ease((t - V[i][2]) / SEQ[i][4])) if mid else fr(i, t)
    # nowa flaga od pierwszej klatki wejścia kolejnego ujęcia: ujęcie 1 = PL, 2 = +UK, 3 = +UA, 4 = +KR, 5 = +IT, 6 = +CN, potem komplet
    return styl1(img, t, flagi or sum(t >= v[0] for v in V[:6]))

if __name__ == '__main__':
    os.makedirs(g.OUT, exist_ok=True)
    n = round(TOTAL * FPS); assert 20 <= TOTAL <= 30
    frame_at(1.2, 6).save(f'{g.OUT}/okladka-wynajem.jpg', quality=92)   # okładka: front domu, hook, komplet flag
    if sys.argv[3:]:   # czasy klatek kontrolnych (JPG do OUT) zamiast pełnego renderu
        for s in sys.argv[3:]: frame_at(float(s)).save(f'{g.OUT}/klatka-{float(s):05.2f}.jpg', quality=90)
    else:
        g.encode(f'{g.OUT}/rolka-wynajem.mp4', frame_at, n)
    print(f'rolka: {TOTAL:.1f} s, {n} klatek; czasy ujęć: {[round(v[0], 1) for v in V]}; najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})')
