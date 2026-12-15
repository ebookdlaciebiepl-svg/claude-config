# Rolka ofertowa 9:16 „Mieszkanie po generalnym remoncie” (sprzedaż przez METROHOUSE) z nagrania VID-WA0002.
# Silnik (kadr bez znaku CapCut, vidstab, ocieplenie, ciemne karty 75%, strefy bezpieczne, assert kontrastu 4.5:1,
# muzyka -18 LUFS) z posty/2026-11-sprzedaz-mieszkania/generuj.py – tu podmieniamy tylko ujęcia, sceny i firmowanie.
# Firmuje METROHOUSE: logo wycięte z assets/baner/baner-kontakt.webp (sam żółty blok, piksele 1:1, bez skalowania
# w pionie/poziomie osobno), BEZ imienia, nazwiska, e-maila i portretu agenta. Dane oferty nieznane – nie wpisujemy ich.
# Pominięte fragmenty źródła: 0:00–0:09 (numer na drzwiach), ok. 0:52–1:00 i 1:08 (numer/kartki), 1:52+ (pokaz, CapCut).
# Uruchom: python3 -I oferty/mieszkanie-remont/generuj.py <wideo.mp4> <muzyka.mp3> [siatka.jpg] [katalog-klatek]
from PIL import Image
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
_spec = importlib.util.spec_from_file_location(
    'sprzedaz', os.path.join(REPO, 'posty', '2026-11-sprzedaz-mieszkania', 'generuj.py'))
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)   # czyta sys.argv[1:3] (wideo, muzyka) – te same argumenty
gk, gr, np = sm.gk, sm.gr, sm.np

PLUSY = ['Wymieniona elektryka', 'Wymieniona hydraulika', 'Wymieniona kanalizacja', 'Ciepłe mieszkanie',
         'Nowe sufity podwieszane', 'Nowe tapety', 'Nowe oświetlenie LED w 2 sypialniach', '2 oddzielne łazienki',
         'Nowe szpalety', 'Wszystkie lampy LED', '2 nowe kuchnie']
# (start w źródle [s], czas sceny [s], nagłówek karty, plusy) – ujęcie dobrane do treści
PLUS_SCENY = [
    (41.0, 3.5, 'INSTALACJE', PLUSY[0:3]),    # łazienka: bojler, gniazdka, umywalka
    (18.0, 3.0, 'KOMFORT', PLUSY[3:5]),       # sypialnia 1: okno, podświetlany sufit podwieszany
    (61.0, 3.0, 'SYPIALNIE', PLUSY[5:7]),     # sypialnia 2: tapeta, listwa LED w suficie
    (94.0, 2.7, 'ŁAZIENKI', PLUSY[7:8]),      # łazienka 2
    (64.0, 3.0, 'WYKOŃCZENIE', PLUSY[8:10]),  # okno z ościeżami, lampa
    (74.5, 3.0, 'KUCHNIE', PLUSY[10:11]),     # kuchnia z oświetleniem pod szafkami
]
assert sum((p for *_, p in PLUS_SCENY), []) == PLUSY, 'nie wszystkie plusy (albo zła kolejność)'

sm.SEG = [(12.0, 3.0)] + [(a, d) for a, d, *_ in PLUS_SCENY] + [(15.5, 3.0)]   # hook, plusy, cena
sm.BOARD_T, sm.BOARD_D = 13.0, 3.8
sm.DUR = [d for _, d in sm.SEG] + [sm.BOARD_D]
sm.STARTS = np.concatenate([[0], np.cumsum(sm.DUR)[:-1]])
sm.TOTAL = float(sum(sm.DUR))
assert 25 <= sm.TOTAL <= 35, sm.TOTAL

BANER_MH = (1160, 0, 2000, 366)    # żółty blok Metrohouse z banera (lewa część z danymi agenta odcięta)
LOGO_MH = (1218, 96, 1932, 270)    # ciasny kadr tego bloku pod logo w rogu (nadal żółte tło banera)


def mh(box, width=None):
    im = Image.open(gk.BANER).convert('RGB').crop(box)
    if width:   # skala jednolita – proporcje zachowane
        im = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    return im


def reel_header(img, d):
    """Logo Metrohouse w lewym górnym rogu (zamiast logo marki – rolkę firmuje Metrohouse)."""
    li = mh(LOGO_MH, 300)
    img.paste(li, (60, 140), gk.rmask(li.width, li.height, 14))


def pill(text):
    """Złota pigułka na 2 linie (CTA z gk.CTA mieści tylko 1 linię)."""
    f, lines, lh = gk.fit(text, gk.M700, gk.IW - 92, 200, 50, 34, 1.25)
    h = lh * len(lines) + 56

    def dr(img, d, x, y):
        gk.gold_shape(img, (x, y, x + gk.IW, y + h), r=44)
        gk.txts(img, d, [((x + 46, y + 28 + i * lh), l, f, gk.DARK) for i, l in enumerate(lines)])
    return h, dr


def plus_scene(head, items):
    cards = [[gk.Hd(head, 96, 56, 200), gk.G(26), gk.R()], [gk.L(items, 50)]]
    return lambda img, d: gk.stack(img, d, cards, 740, gr.SAFE_BOT - 20)


def endboard(img, d):
    """Plansza końcowa: blok Metrohouse z banera (1:1) + wezwanie + telefon. Bez imienia, e-maila, portretu."""
    pad = 30
    ban = mh(BANER_MH)
    f1, f2 = gk.F(gk.M700, 52), gk.F(gk.M700, 64)
    s1, s2 = 'Proszę napisać wiadomość', 'tel. 572 518 617'
    ch = pad + ban.height + 50 + 64 + 30 + 78 + pad
    y0 = round((gr.SAFE_TOP + gr.SAFE_BOT - ch) / 2)
    x0 = (gk.W - ban.width) // 2 - pad
    gk.card(img, (x0, y0, gk.W - x0, y0 + ch), alpha=1, r=28, color=gk.DARK)
    img.paste(ban, ((gk.W - ban.width) // 2, y0 + pad))
    y = y0 + pad + ban.height + 50
    gk.txt(img, d, ((gk.W - gk.tw(f1, s1)) / 2, y), s1, f1, gk.WHITE)
    gk.txt(img, d, ((gk.W - gk.tw(f2, s2)) / 2, y + 64 + 30), s2, f2, gk.GOLD)


sm.reel_header = reel_header
sm.REEL = (
    [lambda img, d: gk.stack(img, d, [[gk.Hd('MIESZKANIE PO GENERALNYM REMONCIE', 96, 60, 460), gk.G(28), gk.R(),
                                       gk.G(30), gk.T('Na sprzedaż · METROHOUSE', gk.M700, 54, 36)]],
                             gr.SAFE_TOP + 20, gr.SAFE_BOT - 20)]
    + [plus_scene(h, p) for *_, h, p in PLUS_SCENY]
    + [lambda img, d: gk.stack(img, d, [[pill('Cena i szczegóły – proszę napisać wiadomość')]],
                               700, gr.SAFE_BOT - 20),
       endboard])
assert len(sm.REEL) == len(sm.DUR)

if __name__ == '__main__':
    ctl = sys.argv[4] if len(sys.argv) > 4 else None
    if ctl:
        os.makedirs(ctl, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        sm.reel(sm.build_bg(tmp), HERE, ctl)
    for a, b in [('rolka.mp4', 'rolka-oferta.mp4'), ('rolka-bez-muzyki.mp4', 'rolka-oferta-bez-muzyki.mp4'),
                 ('okladka-rolki.jpg', 'okladka-oferta.jpg')]:
        os.replace(os.path.join(HERE, a), os.path.join(HERE, b))
    worst = min(gk.CHECKS)
    print(f'rolka ok, {sm.TOTAL:.1f} s; tekstów: {len(gk.CHECKS)}, najniższy kontrast {worst[0]:.2f}:1 ({worst[1]!r})')
    if len(sys.argv) > 3 and ctl:   # siatka: klatki kontrolne scen + okładka
        ims = [Image.open(os.path.join(ctl, f)) for f in sorted(os.listdir(ctl))]
        ims.append(Image.open(os.path.join(HERE, 'okladka-oferta.jpg')))
        tw_, th_, gp = 216, 384, 10
        grid = Image.new('RGB', (gp + 6 * (tw_ + gp), gp + 2 * (th_ + gp)), (235, 235, 235))
        for i, im in enumerate(ims[:12]):
            grid.paste(im.resize((tw_, th_), Image.LANCZOS), (gp + i % 6 * (tw_ + gp), gp + i // 6 * (th_ + gp)))
        grid.save(sys.argv[3], quality=88)
        print('siatka:', sys.argv[3])
