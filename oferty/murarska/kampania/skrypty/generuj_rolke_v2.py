# Rolka MURARSKA v2 (test A/B do rolka-kampania.mp4): pełny ekran 9:16, na zmianę „DZIŚ · stan obecny” (zdjęcie)
# -> „PO ODŚWIEŻENIU” (wizualizacja AI z etykietą). Inna kolejność pokoi i inne kadry niż w v1, różne przejścia:
# zasłona ze złotą linią (poziomo / pionowo / po skosie), koło, przesunięcia. U góry stale „RYNEK WTÓRNY”.
# Użycie: python3 -I generuj_rolke_v2.py ZRODLA_DIR OUT_DIR FOTO_DIR
#   ZRODLA_DIR: 18/19/20/25.jpg (wizualizacje AI) i 24.jpg; FOTO_DIR: NNNN-poprawione.jpg (zdjęcia realne) – poza repo.
# Helpery, dane oferty 1:1, asercje kontrastu i kodowanie: generuj_kampanie.py (wyników v1 nie zmienia).
import functools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I nie dodaje katalogu skryptu do ścieżki
import generuj_kampanie as g
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOTO = sys.argv[3]
W, H, FPS = g.W, g.H, g.FPS
DY = 70                 # treść plansz niżej niż w v1 – miejsce na „RYNEK WTÓRNY”
TOP_Y, LAB_Y = 288, 366  # etykieta u góry (widoczna też w kadrze 4:5: y 285..1635), pod nią oznaczenia zdjęć
g.dark_bg = functools.lru_cache(None)(g.dark_bg)  # tło plansz liczone raz; wywołujący robią .copy()

def shot(im, real, a, b):
    """Kadr 9:16 w ruchu a -> b; (środek x, środek y, zoom) – zoom 1 = pełna wysokość/szerokość obrazu."""
    im = g.warm(im.convert('RGB'), real)
    full = min(1, im.height * W / H / im.width)       # szerokość kadru 9:16 przy zoomie 1 (ułamek szerokości obrazu)
    s = W / (full / max(a[2], b[2]) * im.width)       # skala robocza: najciaśniejszy kadr = 1080 px
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if s > 1: im = im.filter(ImageFilter.UnsharpMask(2, 50, 2))  # wizualizacje są mniejsze niż kadr – lekkie wyostrzenie
    def at(p):
        cx, cy, z = (u + (v - u) * p for u, v in zip(a, b))
        ww = full / z * im.width; hh = ww * H / W; x0, y0 = cx * im.width - ww / 2, cy * im.height - hh / 2
        assert x0 > -1 and y0 > -1 and x0 + ww < im.width + 1 and y0 + hh < im.height + 1, 'kadr poza obrazem'
        return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + ww, y0 + hh), Image.BICUBIC)
    return at

def _scrim():
    # przyciemnienie góry (logo, etykiety) i dołu (podpis) – jasny tekst na ciemnym tle
    a = np.zeros((H, W), np.uint8)
    a[:520] = np.linspace(150, 0, 520)[:, None]; a[1000:] = np.linspace(0, 190, H - 1000)[:, None]
    return Image.merge('RGBA', [Image.new('L', (W, H), v) for v in g.BLACK] + [Image.fromarray(a)])
SCRIM = _scrim()

def caption(img, title, lines):
    """Podpis w dolnej tercji, w strefie bezpiecznej Reels: tytuł szeryfowy, złota linia, fakty z danych oferty."""
    top = 1500 - 246 - 60 * (len(lines) - 1)
    assert top >= g.SAFE[0] and 1500 <= g.SAFE[1] and 960 <= g.SAFE[2]
    g.panel(img, (60, top, 960, 1500), 0.86, 24, g.GOLD + (255,))
    g.text(img, (510, top + 30), title, g.fit(title, g.SERIF, 96, 820), g.GOLD + (255,), 'ma')
    g.gold_rule(img, 510, top + 142, 160)
    for i, (s, mk, sz, c) in enumerate(lines):
        g.text(img, (510, top + 164 + 60 * i), s, g.fit(s, mk, sz, 820), c + (255,), 'ma')

def clip(mv, real):
    def fn(lt, total):
        img = mv(min(1, lt / total)).convert('RGBA'); img.alpha_composite(SCRIM)
        if real: g.pill(img, 40, LAB_Y, 'DZIŚ · stan obecny', g.SANSB(30), 'real')
        else:  # każda wizualizacja ma widoczne oznaczenie
            yy = g.pill(img, 40, LAB_Y, 'PO ODŚWIEŻENIU', g.SANSB(30), 'ai'); g.pill(img, 40, yy + 10, g.AI_LABEL, g.SANS(28), 'ai')
        return img
    return fn

def top_tag(img):
    # „RYNEK WTÓRNY” – stale u góry, złoto na ciemnej pigułce (kontrast sprawdzany na każdej klatce)
    f = g.SANSB(32); s = 'RYNEK WTÓRNY'; pw = round(ImageDraw.Draw(img).textlength(s, font=f)) + 64; ph = 56
    g.panel(img, ((W - pw) / 2, TOP_Y, (W + pw) / 2, TOP_Y + ph), 0.9, ph // 2, g.GOLD + (255,))
    g.text(img, (W / 2, TOP_Y + ph / 2), s, f, g.GOLD + (255,), 'mm')

def _aa(draw):
    # maska / linia wygładzona: rysunek 2x i pomniejszenie
    m = Image.new('L', (W * 2, H * 2), 0); draw(ImageDraw.Draw(m)); return m.resize((W, H), Image.BILINEAR)

def trans(kind, A, B, u):
    """Przejście A -> B, u 0..1: zasłona ze złotą linią (wipe-*), koło (iris), przesunięcie (push-*), przenikanie (fade)."""
    if kind == 'fade': return Image.blend(A, B, u)
    if kind.startswith('push'):
        dx, dy = {'push-up': (0, -1), 'push-left': (-1, 0), 'push-down': (0, 1)}[kind]
        ox, oy = round(dx * W * u), round(dy * H * u)
        out = Image.new('RGBA', (W, H), g.BLACK + (255,)); out.paste(A, (ox, oy)); out.paste(B, (ox - dx * W, oy - dy * H))
        sx, sy = ox + W * (dx < 0), oy + H * (dy < 0)   # szew między kadrami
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
    out.paste(Image.new('RGBA', (W, H), g.GOLD + (255,)), (0, 0), line)   # złota linia podziału „dziś | po odświeżeniu”
    return out

foto = lambda n: Image.open(f'{FOTO}/{n}-poprawione.jpg')
HOOK = ('SŁONECZNIE I CICHO', [('2 pokoje · 42 m² · Wrocław, ul. Murarska', g.SANSB, 44, g.WHITE),
                               ('czynsz ok. 400 zł/mies.', g.SANSB, 46, g.GOLD_L)])
CAP = lambda t, s: (t, [(s, g.SANS, 42, g.LIGHT)])
LAZ, KOR, SAL = CAP('ŁAZIENKA', 'Z wanną'), CAP('KORYTARZ', 'Domofon i światłowód'), CAP('SALON', 'Wymienione okna – wschód i zachód')

# Kontrola napisów z danymi oferty (1:1): tylko liczby z oferty, bez numeru budynku, bez sugestii remontu
TXT = ' | '.join([c[0] + ' | ' + ' | '.join(l[0] for l in c[1]) for c in (HOOK, LAZ, KOR, SAL)])
assert set(re.findall(r'\d+', TXT)) <= {'2', '42', '400'} and '42 m²' in TXT and 'ok. 400 zł/mies.' in TXT
assert not re.search(r'Murarska \d|remon|odnowion', TXT)

END = g.endboard(W, H, 370, 500, [('Maciej Styczek · METROHOUSE Wrocław', (g.SANSB, 40), g.WHITE)])[0]
def sc_end(lt, total):
    a = g.ease(lt / 0.4)
    return Image.blend(Image.new('RGBA', (W, H), g.BLACK + (255,)), END, a) if a < 1 else END.copy()

# Kolejność inna niż w v1 (tam: pokój, kuchnia, łazienka, korytarz); stare -> nowe, żadne dwa kolejne przejścia nie są takie same.
# (ujęcie, podpis, czas pełnej widoczności, przejście do następnego, czas przejścia)
SEQ = [
    (clip(shot(foto(8414), True, (0.445, 0.5, 1), (0.43, 0.49, 1.05)), True), HOOK, 1.7, 'wipe-right', 0.7),   # kuchnia: dziś
    (clip(shot(g.src(19), False, (0.83, 0.5, 1), (0.79, 0.5, 1.05)), False), HOOK, 1.3, 'push-up', 0.5),
    (clip(shot(foto(8409), True, (0.445, 0.5, 1), (0.445, 0.47, 1.08)), True), LAZ, 1.0, 'wipe-down', 0.7),    # łazienka
    (clip(shot(g.src(18), False, (0.52, 0.5, 1.08), (0.52, 0.5, 1)), False), LAZ, 1.3, 'push-left', 0.5),
    (clip(shot(foto(8407), True, (0.44, 0.5, 1), (0.42, 0.5, 1)), True), KOR, 1.0, 'iris', 0.7),               # korytarz
    (clip(shot(g.src(25), False, (0.42, 0.52, 1.07), (0.42, 0.5, 1)), False), KOR, 1.3, 'push-down', 0.5),
    (clip(shot(foto(8401), True, (0.34, 0.5, 1), (0.38, 0.5, 1)), True), SAL, 1.0, 'wipe-diag', 0.7),          # salon
    (clip(shot(g.src(20), False, (0.46, 0.5, 1), (0.43, 0.5, 1.05)), False), SAL, 1.5, 'fade', 0.4),
    (lambda lt, total: g.sc_dane(lt, total, DY, g.DANE[1:]), None, 3.4, 'cut', 0),   # lokalizacja jest w nagłówku planszy
    (lambda lt, total: g.sc_cta(lt, total, DY - 10), None, 3.5, 'cut', 0),
    (sc_end, None, 2.6, 'cut', 0),
]
assert all(a[3] != b[3] for a, b in zip(SEQ[:8], SEQ[1:8]))
V, _t = [], 0   # dla ujęcia: (początek widoczności, czas widoczności, początek przejścia, koniec)
for i, (_, _, hold, _, T) in enumerate(SEQ):
    Tin = SEQ[i - 1][4] if i else 0
    V.append((_t - Tin, Tin + hold + T, _t + hold, _t + hold + T)); _t += hold + T
TOTAL = _t

def finish(img, last=False):
    top_tag(img)
    if not last: img.paste(g.LOGO_S, (W - 130 - 40, 90), g.LOGO_M)   # logo zawsze w tym samym rogu (jak w v1)
    return img.convert('RGB')

def fr(k, t, cap=True):
    img = SEQ[k][0](t - V[k][0], V[k][1])
    if cap and SEQ[k][1]: caption(img, *SEQ[k][1])
    return img

def blend(i, t, u, kind=None):
    """Przejście między ujęciami; podpis stoi w miejscu nad obrazem (nie jedzie z kadrem, linia podziału go nie przecina)."""
    ca, cb = SEQ[i][1], SEQ[i + 1][1]
    if not (ca and cb): return trans(kind or SEQ[i][3], fr(i, t), fr(i + 1, t), u)
    img = trans(kind or SEQ[i][3], fr(i, t, False), fr(i + 1, t, False), u)
    if ca is cb: caption(img, *ca); return img   # stare -> nowe w tym samym pokoju
    nxt = img.copy(); caption(img, *ca); caption(nxt, *cb)
    return Image.blend(img, nxt, u)              # następny pokój: podpisy przenikają się w miejscu

def frame_at(t):
    i = next((k for k, v in enumerate(V) if t < v[3]), len(SEQ) - 1)
    mid = t > V[i][2] and i < len(SEQ) - 1
    return finish(blend(i, t, g.ease((t - V[i][2]) / SEQ[i][4])) if mid else fr(i, t), i == len(SEQ) - 1)

def cover():
    # okładka: kuchnia w połowie zasłony – po lewej wizualizacja (z etykietami), po prawej stan obecny
    img = blend(0, V[0][2] + 0.35, 0.62)
    g.pill(img, 700, LAB_Y, 'DZIŚ · stan obecny', g.SANSB(30), 'real')
    return finish(img)

def main():
    os.makedirs(g.OUT, exist_ok=True)
    n = round(TOTAL * FPS); assert 20 <= TOTAL <= 30
    cover().save(f'{g.OUT}/okladka-kampania-v2.jpg', quality=92)
    if sys.argv[4:]:   # opcjonalnie: czasy klatek kontrolnych (JPG do OUT) zamiast pełnego renderu
        for s in sys.argv[4:]: frame_at(float(s)).save(f'{g.OUT}/klatka-{float(s):05.2f}.jpg', quality=90)
        return
    g.encode(f'{g.OUT}/rolka-kampania-v2.mp4', frame_at, n)
    print(f'rolka v2: {TOTAL:.1f} s, {n} klatek; najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})')

if __name__ == '__main__': main()
