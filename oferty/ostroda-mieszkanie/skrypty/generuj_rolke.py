# Rolka „NA SPRZEDAŻ” – mieszkanie 70,2 m², 3 pokoje + kuchnia, Ostróda, ul. 11 Listopada 13A/1 (woj. warmińsko-mazurskie).
# Oprawa wyłącznie METROHOUSE (plakietka + flagi), bez spadających punktów; kontakt: agent METROHOUSE Olsztyn – portret w dolnym pasku i na planszy końcowej.
# Kopia oferty/bielany-sloneczna-wynajem/skrypty/generuj_rolke.py dostosowana do tej oferty: brak ceny/piętra (nie podano).
# Użycie: python3 -I generuj_rolke.py FOTO_DIR OUT_DIR [czasy klatek kontrolnych…]
#   FOTO_DIR: zdjęcia od zleceniodawcy 01.jpg..18.jpg oraz agent.jpg (portret agenta, kwadrat) – poza repo. Muzyka: muzyka/biblioteka/.
# Helpery (tekst z asercją kontrastu, panele, kodowanie): murarska/kampania/skrypty/generuj_kampanie.py.
import os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../murarska/kampania/skrypty'))
import generuj_kampanie as g
import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# Akcent marki: żółty #FFCD00 (zamiast dawnego złota) i grube kroje jak we wzorach zleceniodawcy – podmiana w silniku Murarskiej
ZOLTY = (255, 205, 0)
g.GOLD = g.GOLD_L = g.GOLD_D = ZOLTY
WASKI = lambda s: ImageFont.truetype(f'{g.FD}/barlow-condensed-900-italic.ttf', s)   # hasła, tytuły, dolny pasek
CIEZKI = lambda s: ImageFont.truetype(f'{g.FD}/montserrat-900.ttf', s)               # ceny, telefon, pigułka
g.SERIF = WASKI   # tytuły rysowane przez silnik (r_header) też wąskim krojem

W, H, FPS = g.W, g.H, g.FPS
PASEK_G, PASEK_D = 211, 1768   # górny pasek 0..210, dolny od 1768 – wymiary z assets/wzory/rolka-okladka-wzor-styl-1.jpg
DY_PASEK = PASEK_G - 96        # o tyle niżej niż w silniku Murarskiej (pasek 96 px): kadry, pigułka, plansza końcowa
ETYKIETA = 'NA SPRZEDAŻ'
ADRES, WOJ = 'Ostróda, ul. 11 Listopada 13A/1', 'woj. warmińsko-mazurskie'   # pełny adres mieszkania – decyzja zleceniodawcy dla tej oferty

# ---------- dane oferty 1:1 (dane-oferty.md) – jedyne liczby: metraż, liczba pokoi, nazwa ulicy, numer KW i telefon ----------
M2, POKOJE, STAN = '70,2 m²', '3 pokoje + kuchnia', 'do wprowadzenia'
KW = 'EL1O/00029797/5'
OSOBA, ROLA, TEL, TEL_URI, EMAIL = 'Dariusz Jastrzębowski', 'Agent · METROHOUSE Olsztyn', '781 768 036', 'tel:+48781768036', 'djastrzebowski@metrohouse.pl'
# Adres biura METROHOUSE Olsztyn (od zleceniodawcy): (plansza końcowa, dolny pasek). Zawsze podpisany jako BIURO –
# ulica nazywa się tak samo jak ulica mieszkania w Ostródzie, widz nie może ich pomylić.
BIURO = ('Biuro METROHOUSE Olsztyn: ul. 11 Listopada 13, Olsztyn', 'BIURO OLSZTYN: UL. 11 LISTOPADA 13')
HOOK = ('MIESZKANIE Z KOMINKIEM', [(f'{M2} · {POKOJE}', CIEZKI, 50, g.WHITE), (ADRES, g.SANSB, 42, g.LIGHT)], 620)   # podpis u góry – kominek zostaje widoczny
CAP = lambda t, s: (t, [(s, g.SANS, 42, g.LIGHT)])
# podpisy: stan wg zleceniodawcy + cechy widoczne na zdjęciach
CAPS = [HOOK, CAP('ODNOWIONE I ODŚWIEŻONE', 'Do wprowadzenia – wystarczy wstawić meble'), CAP('JASNE POKOJE', 'Widok na salon z kominkiem'),
        CAP('JASNY POKÓJ', 'Jasne panele na podłodze'), CAP('POKÓJ NA PODDASZU', 'Z oknem dachowym'),
        CAP('KUCHNIA', 'Z oknem'), CAP('ŁAZIENKA', 'Z wanną') + (560,), CAP('PRZEDPOKÓJ', 'Wejście do mieszkania')]
DANE = [('POWIERZCHNIA', M2, 'mieszkanie na sprzedaż'),
        ('POKOJE', POKOJE, 'odnowione i odświeżone · ' + STAN),
        ('LOKALIZACJA', ADRES, 'województwo warmińsko-mazurskie'),
        ('KSIĘGA WIECZYSTA', KW, ''),
        ('KONTAKT', OSOBA, f'{ROLA} · tel. {TEL}')]
CTA = [('ZAPRASZAMY NA PREZENTACJĘ', g.SERIF, 104, g.GOLD_L, 400), ('PROSIMY O KONTAKT TELEFONICZNY', CIEZKI, 40, g.GOLD, 560),
       (ADRES, g.SANS, 42, g.WHITE, 630), (f'{M2} · {POKOJE}', g.SANSB, 42, g.WHITE, 700),
       (OSOBA.upper(), g.SERIF, 92, g.WHITE, 1130), (ROLA, g.SANS, 36, g.LIGHT, 1250)]

# Kontrola: w danych oferty żadnych liczb poza metrażem, liczbą pokoi, adresem mieszkania, numerem KW i telefonem (adres biura osobno – BIURO); pełny adres 13A/1; KW z literą O po „EL1”
TXT = ' | '.join([c[0] + ' | ' + ' | '.join(l[0] for l in c[1]) for c in CAPS] + [' | '.join(r) for r in DANE] + [r[0] for r in CTA])
assert set(re.findall(r'\d+', TXT)) == {'70', '2', '3', '11', '13', '1', '00029797', '5', '781', '768', '036'}, TXT
assert set(re.findall(r'Listopada\S* ?\S*', TXT)) == {'Listopada 13A/1'} and ADRES.startswith('Ostróda') and '70,2 m²' in TXT and '3 pokoje + kuchnia' in TXT and all(b.startswith(('Biuro', 'BIURO')) for b in BIURO) and 'właściciel ' not in TXT.lower()
assert re.fullmatch(r'EL1O/\d{8}/\d', KW) and KW[3] == 'O' and TEL_URI == 'tel:+48' + TEL.replace(' ', '')

# ---------- ujęcia (z generuj_rolke_v2.py) ----------
def shot(n, a, b):
    """Kadr 9:16 w ruchu a -> b; (środek x, środek y, zoom) – zoom 1 = pełna wysokość zdjęcia."""
    im = ImageEnhance.Brightness(g.warm(g.src(n), True)).enhance(1.05)   # ten sam preset dla wszystkich: lekko cieplej i jaśniej, bez przesycenia
    full = min(1, im.height * W / H / im.width)
    s = W / (full / max(a[2], b[2]) * im.width)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if s > 1: im = im.filter(ImageFilter.UnsharpMask(2, 50, 2))   # zdjęcia są mniejsze niż kadr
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

def caption(img, title, lines, dol=1500):
    """Podpis w strefie bezpiecznej (domyślnie dolna tercja; `dol` = dolna krawędź, gdy podpis zasłaniałby kominek / wannę): tytuł szeryfowy, żółta linia, stan i cechy widoczne na zdjęciu."""
    top = dol - 246 - 64 * (len(lines) - 1)
    assert top >= g.SAFE[0] + 50 and dol <= g.SAFE[1] and 960 <= g.SAFE[2]
    g.panel(img, (60, top, 960, dol), 0.86, 24, g.GOLD + (255,))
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

def sc_dane(t, dur, dy=150):
    img = bg('15')
    g.r_header(img, 'NAJWAŻNIEJSZE DANE', 'Mieszkanie z kominkiem · na sprzedaż', g.ease(t / 0.3), dy)
    g.panel(img, (60, 500 + dy, 960, 524 + dy + 166 * len(DANE)), 0.75, 28, g.GOLD + (255,))
    y = 530 + dy
    for i, (k, v, s) in enumerate(DANE):
        a = g.ease((t - 0.15 - 0.2 * i) / 0.3)
        if a <= 0: break
        def dr(tg, ck, y=y, k=k, v=v, s=s, cena=i == 0):
            for xy, st, f, c in [((110, y), k, g.SANSB(26), g.GOLD), ((110, y + 34), v, g.fit(v, CIEZKI, 58 if cena else 48, 800), g.GOLD_L if cena else g.WHITE),
                                 ((110, y + (106 if cena else 96)), s, g.fit(s, g.SANS, 30, 800), g.LIGHT)]:
                if st: g.text(tg, xy, st, f, c + (255,), 'la', ck)
        g.faded(img, a, dr); y += 166
    return img

def sc_cta(t, dur):
    img = bg('16')
    g.panel(img, (60, 340, 960, 1500), 0.8, 28, g.GOLD + (255,))
    def dr(ov, ck):
        for s, mk, sz, c, y in CTA: g.text(ov, (510, y), s, g.fit(s, mk, sz, 820), c + (255,), 'ma', ck)
        g.gold_rule(ov, 510, 800, 200)
        f = CIEZKI(76); s = 'tel. ' + TEL; bw = ImageDraw.Draw(ov).textlength(s, font=f) + 110; x0 = 510 - bw / 2
        ImageDraw.Draw(ov).rounded_rectangle((x0, 880, x0 + bw, 1040), 80, fill=g.GOLD + (255,))   # przycisk z telefonem
        g.text(ov, (510, 960), s, f, g.BLACK + (255,), 'mm', ck)
    g.faded(img, g.ease(t / 0.3), dr)
    return img

# ---------- elementy oprawy: tylko METROHOUSE (pliki w assets/, bez zmiany kolorów i proporcji) + portret agenta ----------
def _wez(p): return Image.open(f'{g.REPO}/assets/{p}').convert('RGB')
PLAK = _wez('baner/metrohouse-gwiazdki.png')                         # plakietka Metrohouse z 5 gwiazdkami
FLAGI = [_wez(f'flagi/{n}.png') for n in ('pl', 'uk', 'ua', 'kr', 'it', 'cn')]
FLAGI_X = tuple(42 + 91 * i for i in range(6))                       # flagi od lewej krawędzi (po usunięciu ikony), plakietka po prawej
TLO = PLAK.getpixel((0, 0))                                          # czerń tła plików Metrohouse – paski i plansza końcowa bez szwów

def portret(d, ramka):
    """Portret agenta w kole o średnicy d z żółtą ramką; kadr kwadratowy, skala jednolita (bez zniekształceń)."""
    im = g.src('agent'); assert im.width == im.height, 'portret musi być kwadratem'
    k = d + 2 * ramka; out = Image.new('RGBA', (k, k), (0, 0, 0, 0))
    out.paste(Image.new('RGB', (k, k), ZOLTY), (0, 0), g.rmask(k, k, k / 2))
    out.paste(im.resize((d, d), Image.LANCZOS), (ramka, ramka), g.rmask(d, d, d / 2))
    return out
FOTO_M, FOTO_D = portret(104, 4), portret(300, 8)

def qr_tel():
    """Kod QR „zadzwoń” (tel:+48…) – generowany tutaj, moduł 10 px, bez skalowania."""
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=2); q.add_data(TEL_URI); q.make()
    return q.make_image().convert('RGB')

def endboard():
    """Plansza końcowa: plakietka Metrohouse, nagłówek, portret agenta + kod QR do połączenia, imię i nazwisko, rola, telefon, e-mail, adres biura."""
    img = Image.new('RGBA', (W, H), TLO + (255,)); g.BOXES.clear()
    img.paste(PLAK, ((W - PLAK.width) // 2, 306))
    g.text(img, (W / 2, 480), 'KONTAKT W SPRAWIE SPRZEDAŻY', g.fit('KONTAKT W SPRAWIE SPRZEDAŻY', WASKI, 96, 900), g.GOLD, 'ma')
    img.alpha_composite(FOTO_D, (290 - FOTO_D.width // 2, 622))
    qr = qr_tel(); k = qr.width + 24; x, y = 790 - k // 2, 622 + (FOTO_D.height - k) // 2
    ImageDraw.Draw(img).rounded_rectangle((x, y, x + k, y + k), 22, fill=g.WHITE, outline=g.GOLD, width=4)
    img.paste(qr, (x + 12, y + 12))
    g.text(img, (790, y + k + 14), 'Zadzwoń', g.SANSB(34), g.GOLD, 'ma')
    for s, mk, sz, c, yy in [(OSOBA, g.SANSB, 60, g.WHITE, 1030), (ROLA, g.SANS, 36, g.LIGHT, 1112), ('tel. ' + TEL, CIEZKI, 84, g.GOLD, 1172),
                             (EMAIL, g.SANSB, 38, g.WHITE, 1292), (BIURO[0], g.SANS, 34, g.LIGHT, 1364)]:
        g.text(img, (W / 2, yy), s, g.fit(s, mk, sz, 960), c, 'ma')
    assert max(b[3] for b in g.BOXES) <= g.SAFE[1] and x >= 40 and x + k <= 1040
    return img
END = endboard()
def sc_end(lt, total):
    a = g.ease(lt / 0.4)
    return Image.blend(Image.new('RGBA', (W, H), TLO + (255,)), END, a) if a < 1 else END.copy()

# ---------- sekwencja: (ujęcie, podpis, czas pełnej widoczności, przejście do następnego, czas przejścia) ----------
SEQ = [
    (shot('16', (0.50, 0.5, 1), (0.45, 0.5, 1.06)), CAPS[0], 2.2, 'wipe-diag', 0.7),   # salon z kominkiem (pionowe) – hook
    (shot('15', (0.34, 0.5, 1), (0.50, 0.5, 1)), CAPS[1], 1.6, 'push-left', 0.5),      # duży pokój z oknem
    (shot('09', (0.30, 0.5, 1), (0.42, 0.5, 1)), CAPS[2], 1.2, 'iris', 0.7),           # pokój, widok na salon z kominkiem
    (shot('11', (0.36, 0.5, 1), (0.50, 0.5, 1)), CAPS[3], 1.2, 'push-up', 0.5),        # jasny pokój
    (shot('12', (0.42, 0.5, 1), (0.50, 0.5, 1.06)), CAPS[4], 1.2, 'wipe-right', 0.7),  # poddasze z oknem dachowym
    (shot('03', (0.34, 0.5, 1), (0.52, 0.5, 1)), CAPS[5], 1.1, 'push-down', 0.5),      # kuchnia z oknem
    (shot('06', (0.50, 0.5, 1), (0.55, 0.5, 1.06)), CAPS[6], 1.2, 'wipe-down', 0.7),   # łazienka z wanną
    (shot('01', (0.50, 0.5, 1.05), (0.50, 0.5, 1)), CAPS[7], 1.3, 'fade', 0.4),        # przedpokój
    (sc_dane, None, 4.4, 'cut', 0), (sc_cta, None, 3.6, 'cut', 0), (sc_end, None, 4.0, 'cut', 0),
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
    """Oprawa: górny pasek (flagi + plakietka Metrohouse z gwiazdkami, bez innego logo), dolny pasek (żółta linia, portret agenta,
    imię i nazwisko · biuro, telefon, adres biura), pigułka kategorii tuż pod górnym paskiem. Bez spadających punktów."""
    out = img.convert('RGB'); d = ImageDraw.Draw(out)
    d.rectangle((0, 0, W, PASEK_G - 1), fill=TLO); out.paste(PLAK, (732, 38))
    for fl, x in list(zip(FLAGI, FLAGI_X))[:flagi]: out.paste(fl, (x, 64))   # miejsca flag, które jeszcze nie weszły, zostają czarne
    d.rectangle((0, PASEK_D, W, H), fill=TLO); d.rectangle((0, PASEK_D, W, PASEK_D + 4), fill=g.GOLD)
    out.paste(FOTO_M, (40, PASEK_D + 22), FOTO_M)
    s = f'{OSOBA} · METROHOUSE Olsztyn'.upper()
    d.text((172, 1834), s, font=g.fit(s, WASKI, 42, 870), fill=g.WHITE, anchor='ls')   # biały, żółty i jasny na czerni – kontrast > 13:1
    d.text((172, 1896), TEL, font=WASKI(54), fill=g.GOLD, anchor='ls')
    d.text((1040, 1896), BIURO[1], font=g.fit(BIURO[1], WASKI, 38, 560), fill=g.LIGHT, anchor='rs')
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

MUZYKA, MUZ_START = f'{g.REPO}/muzyka/biblioteka/atlasaudio-calm-music-594874.mp3', 15.0   # „Calm Music” (atlasaudio), instrumentalny; fragment od 15 s (początek utworu ma szczyty 0 dBFS)

def lufs(args):
    """Głośność zintegrowana (EBU R128) i true peak wyjścia ffmpeg dla podanych wejść/filtrów."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *args, '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])

def miks(niemy, mp4):
    """Podkład wg CLAUDE.md: fade-in 0,5 s, fade-out 1,5 s, −16 LUFS (bez lektora), AAC 48 kHz 192 kb/s; obraz bez ponownego kodowania."""
    wej = ['-ss', str(MUZ_START), '-t', f'{TOTAL:.3f}', '-i', MUZYKA]
    fady = f'afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.5:.3f}:d=1.5'
    af = f'{fady},volume={-16 - lufs(wej + ["-af", fady + ",ebur128=peak=true"])[0]:.2f}dB'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', niemy, *wej, '-map', '0:v', '-map', '1:a', '-af', af, '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], check=True)
    i, tp = lufs(['-i', mp4, '-map', '0:a', '-af', 'ebur128=peak=true']); assert abs(i + 16) < 0.7 and tp < -1, (i, tp)
    return i, tp

if __name__ == '__main__':
    os.makedirs(g.OUT, exist_ok=True)
    n = round(TOTAL * FPS); assert 20 <= TOTAL <= 30
    frame_at(1.2, 6).save(f'{g.OUT}/okladka-ostroda.jpg', quality=92)   # okładka: salon z kominkiem, hook, komplet flag
    if sys.argv[3:]:   # czasy klatek kontrolnych (JPG do OUT) zamiast pełnego renderu
        for s in sys.argv[3:]: frame_at(float(s)).save(f'{g.OUT}/klatka-{float(s):05.2f}.jpg', quality=90)
    else:
        g.encode(f'{g.OUT}/_niemy.mp4', frame_at, n)
        print('muzyka: %.1f LUFS, true peak %.1f dBTP' % miks(f'{g.OUT}/_niemy.mp4', f'{g.OUT}/rolka-ostroda.mp4')); os.remove(f'{g.OUT}/_niemy.mp4')
    print(f'rolka: {TOTAL:.1f} s, {n} klatek; czasy ujęć: {[round(v[0], 1) for v in V]}; najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})')
