# Rolka 9:16 + karuzela 5 slajdów 4:5 „Sprzedaż mieszkania” z nagrania WhatsApp (VID-20251111-WA0002).
# Nagranie NIE jest powiązane z ofertą w repo -> treść ogólna, ujęcia jako „przykładowe ujęcia wnętrza”.
# Styl i funkcje: posty/karuzele-agent/generuj_karuzele.py (karty, złoto, logo, portret) i generuj_rolki.py (warstwy, plansza).
# Ze źródła: bez pierwszych 10 s (numer na drzwiach), bez slajdów zdjęć 1:52–2:35 i czarnego outro CapCut 2:36–4:23.
# Znak CapCut (prawy dolny róg, y ok. 795–815 w 480x848) wypada poza kadr: crop 432x768 od y=4 (do y=772), potem stabilizacja.
# Oryginalny dźwięk wyciszony (zastąpiony muzyką lub ciszą).
# Uruchom: python3 -I posty/2026-11-sprzedaz-mieszkania/generuj.py <wideo.mp4> <muzyka.mp3> [siatka.jpg] [katalog-klatek]
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import json
import numpy as np
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'karuzele-agent'))
import generuj_karuzele as gk  # noqa: E402
import generuj_rolki as gr     # noqa: E402  (ustawia gk.H = 1920; karuzela przełącza z powrotem na 1350)

SRC, MUZ = sys.argv[1], sys.argv[2]
W, FPS, XF = 1080, 30, 0.35
CROP = 'crop=432:768:24:4'          # bez znaku CapCut (y >= 795) i z zapasem; 432/768 = 9:16
LOOK = ('colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03,'
        'eq=brightness=0.025:saturation=0.95:gamma=1.04')   # ciepło, lekko jaśniej, bez przesycenia
# (start w źródle [s], czas sceny [s]); klip ma czas sceny + XF na przenikanie
SEG = [(12.0, 3.0),   # hook – pokój 1, okno i żyrandol
       (22.4, 4.0),   # 1. przygotowanie wnętrza – kuchnia
       (62.8, 4.0),   # 2. zdjęcia i rolka – pokój 2, światło z okna
       (97.3, 4.0),   # 3. wycena i stan prawny – łazienka
       (74.8, 3.5)]   # CTA – kuchnia 2
BOARD_T, BOARD_D = 13.5, 4.0         # kadr pod planszą końcową (rozmyty, przyciemniony)
DUR = [d for _, d in SEG] + [BOARD_D]
STARTS = np.concatenate([[0], np.cumsum(DUR)[:-1]])
TOTAL = float(sum(DUR))


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------------- tło rolki (ffmpeg) ----------------
def build_bg(tmp):
    parts = []
    for i, (a, d) in enumerate(SEG):
        trf, out = os.path.join(tmp, f's{i}.trf'), os.path.join(tmp, f's{i}.mp4')
        base = ['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a), '-t', str(d + XF), '-i', SRC, '-an']
        run(base + ['-vf', f'{CROP},vidstabdetect=shakiness=6:accuracy=15:result={trf}', '-f', 'null', '-'])
        run(base + ['-vf', f'{CROP},vidstabtransform=input={trf}:smoothing=20:optzoom=1:interpol=bicubic,'
                    f'scale={W}:1920:flags=lanczos,unsharp=5:5:0.6,{LOOK},fps={FPS},format=yuv420p',
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out])
        parts.append(out)
    still = os.path.join(tmp, 'board.png')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(BOARD_T), '-i', SRC, '-frames:v', '1',
         '-vf', f'{CROP},scale={W}:1920:flags=lanczos,{LOOK},gblur=sigma=18,eq=brightness=-0.22', still])
    bo = os.path.join(tmp, 'board.mp4')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-t', str(BOARD_D), '-i', still,
         '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', bo])
    parts.append(bo)
    fc, prev = [], '0:v'
    for k in range(1, len(parts)):
        fc.append(f'[{prev}][{k}:v]xfade=transition=fade:duration={XF}:offset={STARTS[k]:.3f}[x{k}]')
        prev = f'x{k}'
    bg = os.path.join(tmp, 'bg.mp4')
    run(['ffmpeg', '-y', '-loglevel', 'error'] + sum((['-i', p] for p in parts), []) +
        ['-filter_complex', ';'.join(fc), '-map', f'[{prev}]', '-t', str(TOTAL),
         '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', bg])
    return bg


def frames(path):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         stdout=subprocess.PIPE)
    n = W * 1920 * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(1920, W, 3)
    p.wait()


def frame_at(path, t):
    out = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    return Image.frombytes('RGB', (W, 1920), out)


# ---------------- warstwy tekstu rolki ----------------
REEL_ALPHA = 0.75   # karta ciemniejsza niż w karuzelach: pod nią jasne, ruchome wnętrza (kontrast >= 4.5:1 przy każdym tle)


def dark_cards():
    card0 = gk.card
    gk.card = lambda img, box, alpha=REEL_ALPHA, r=36, color=(0, 0, 0): card0(img, box, alpha, r, color)
    return card0


def reel_header(img, d):
    """Małe logo w lewym górnym rogu + nazwa marki na ciemnej karcie (tło to jasne wnętrza)."""
    ls, x, y = 100, 60, 140
    fb = gk.F(gk.M700, 22)
    s = 'NIERUCHOMOŚCI BEZ STRESU'
    gk.card(img, (x - 14, y - 14, x + ls + 20 + gk.tw(fb, s) + 24, y + ls + 14), r=(ls + 28) // 2)
    li, lm = gk.logo(ls, gk.DARK)
    img.paste(li, (x, y), lm)
    bb = d.textbbox((0, 0), s, font=fb)
    gk.txt(img, d, (x + ls + 20, y + (ls - (bb[3] - bb[1])) / 2 - bb[1]), s, fb, gk.WHITE)


def tip(n, head, body):
    cards = [[gk.Hd(f'{n}.\u00a0{head}', 88, 56, 300), gk.G(26), gk.R(), gk.G(30), gk.T(body, gk.M500, 50, 34)]]
    return lambda img, d: gk.stack(img, d, cards, 880, gr.SAFE_BOT - 20)


REEL = [
    lambda img, d: gk.stack(img, d, [[gk.Hd('SPRZEDAJĄ PAŃSTWO MIESZKANIE?', 112, 60, 460), gk.G(28), gk.R(), gk.G(30),
                                      gk.T('3 rzeczy, które warto zrobić przed ogłoszeniem', gk.M700, 54, 36), gk.G(28),
                                      gk.T('przykładowe ujęcia wnętrza', gk.M500, 30, 26, gk.GOLD_L)]],
                            gr.SAFE_TOP + 20, gr.SAFE_BOT - 20),
    tip(1, 'PRZYGOTOWANIE WNĘTRZA', 'Porządek, światło, drobne naprawy.'),
    tip(2, 'ZDJĘCIA I ROLKA', 'Pierwsze wrażenie kupujący mają w telefonie.'),
    tip(3, 'WYCENA I STAN PRAWNY', 'Cena oparta na transakcjach z okolicy, dokumenty gotowe wcześniej.'),
    lambda img, d: gk.stack(img, d, [[gk.Hd('Pomogę sprzedać spokojnie i bez stresu.', 92, 56, 330), gk.G(44), gk.R()],
                                     [gk.CTA('Proszę napisać wiadomość', 'arrow')]],
                            700, gr.SAFE_BOT - 20, gap=40),
    gr.endboard,
]


def reel(bg, out_dir, ctl_dir):
    gk.W, gk.H = W, 1920
    card0 = dark_cards()
    try:
        scenes = []
        for s, dr in enumerate(REEL):
            P, A, bands = gr.layer(dr, frame_at(bg, STARTS[s] + min(1.0, DUR[s] / 2)))
            gr.safe_check(A, bands, f'scena {s + 1}')
            scenes.append((P, A, bands))
        head = gr.layer(reel_header, frame_at(bg, 0.5))[:2]
    finally:
        gk.card = card0
    gr.DUR, gr.XF = DUR, XF

    silent = os.path.join(out_dir, 'rolka-bez-muzyki.mp4')
    enc = subprocess.Popen(
        ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x1920', '-r', str(FPS),
         '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a', '-shortest',
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-profile:v', 'high',
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
         '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-movflags', '+faststart', silent],
        stdin=subprocess.PIPE)
    ctl_t = [round(a + min(d - 0.5, 2.0), 2) for a, d in zip(STARTS, DUR)]
    n = 0
    for fr in frames(bg):
        t = n / FPS
        if t >= TOTAL:
            break
        big = Image.fromarray(fr)
        img = gr.compose(t, big, STARTS, TOTAL, scenes, head)
        enc.stdin.write(img.tobytes())
        if n == round(1.6 * FPS):
            Image.fromarray(img).save(os.path.join(out_dir, 'okladka-rolki.jpg'), quality=92)
        if ctl_dir and round(t, 2) in ctl_t:
            Image.fromarray(img).save(os.path.join(ctl_dir, f'rolka-{t:05.2f}s.jpg'), quality=90)
        n += 1
    enc.stdin.close()
    assert enc.wait() == 0
    assert abs(n / FPS - TOTAL) < 0.1, f'za mało klatek tła: {n}'

    # wersja z muzyką: „Lofi Calm”, -18 LUFS (2 przebiegi loudnorm), fade-in 0,5 s, fade-out 1,5 s
    m = subprocess.run(['ffmpeg', '-hide_banner', '-t', str(TOTAL), '-i', MUZ, '-af',
                        'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    ln = (f"loudnorm=I=-18:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-t', str(TOTAL), '-i', MUZ, '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', '-af', f'{ln},afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.5}:d=1.5,aresample=48000',
         '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart',
         os.path.join(out_dir, 'rolka.mp4')])


# ---------------- karuzela ----------------
KADRY = [13.5, 23.5, 64.5, 99.0, 76.5]   # tła slajdów 1–5 (bez znaku CapCut dzięki CROP)


def photo_bg(t):
    """Kadr z nagrania 4:5: ciepła korekta, rozmycie i przyciemnienie pod karty."""
    out = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1',
                          '-vf', f'{CROP},crop=432:540:0:100,scale=1080:1350:flags=lanczos,{LOOK}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    im = Image.frombytes('RGB', (1080, 1350), out).filter(ImageFilter.GaussianBlur(5))
    im = ImageEnhance.Brightness(im).enhance(0.5)
    # pionowy cień u góry (nagłówek, numeracja) i u dołu
    a = np.asarray(im, np.float32)
    y = np.linspace(0, 1, 1350)[:, None, None]
    a *= 1 - 0.35 * np.clip(1 - y / 0.25, 0, 1)
    g = np.random.default_rng(int(t * 10)).normal(0, 4.5, (1350, 1080, 1))   # ziarno jak w karuzelach
    return Image.fromarray(np.clip(a + g, 0, 255).astype('uint8'))


def step(n, head, body):
    return [gk.Hd(f'{n}.\u00a0{head}', 88, 52, 200), gk.G(24), gk.R(), gk.G(28), gk.T(body, gk.M500, 48, 32, gap=1.32)]


K = dict(dir='.', seed=0, c=('#3A2A18', '#8A6A3A'),
         slides=lambda: [
             ('hook', 'SPRZEDAJĄ PAŃSTWO MIESZKANIE?', '5 kroków do spokojnej sprzedaży',
              'Który krok jest dla Państwa najtrudniejszy?', 'arrow'),
             ('cards', [step(1, 'WYCENA', 'Cena oparta na transakcjach z okolicy, nie na życzeniach.'),
                        step(2, 'DOKUMENTY', 'Księga wieczysta, zaświadczenia – przygotowane wcześniej.')]),
             ('cards', [step(3, 'PRZYGOTOWANIE WNĘTRZA', 'Porządek, światło, drobne naprawy.'),
                        step(4, 'ZDJĘCIA I ROLKA', 'Pierwsze wrażenie kupujący mają w telefonie.')]),
             ('cards', [step(5, 'BEZPIECZNA TRANSAKCJA', 'Sprawdzeni kupujący, jasne warunki, spokojnie u notariusza.')]),
             ('end', 'Chcą Państwo sprzedać bez stresu?', 'Proszę napisać – pomogę na każdym etapie.'),
         ])


def carousel(out_dir):
    gk.W, gk.H = W, 1350
    bgs = [photo_bg(t) for t in KADRY]
    bg0 = gk.background
    gk.background = lambda c1, c2, seed: bgs[seed - 1].copy()   # render() woła background(*c, seed*10 + n)
    try:
        slides = []
        for n, spec in enumerate(K['slides'](), 1):
            im = gk.render(K, n, spec)
            assert im.size == (W, 1350)
            im.save(os.path.join(out_dir, f'slajd-{n}.jpg'), quality=92)
            slides.append(im)
    finally:
        gk.background = bg0
        gk.H = 1920
    return slides


if __name__ == '__main__':
    ctl = sys.argv[4] if len(sys.argv) > 4 else None
    if ctl:
        os.makedirs(ctl, exist_ok=True)
    slides = carousel(HERE)
    print('karuzela ok')
    with tempfile.TemporaryDirectory() as tmp:
        reel(build_bg(tmp), HERE, ctl)
    print('rolka ok')
    worst = min(gk.CHECKS)
    print(f'sprawdzonych tekstów: {len(gk.CHECKS)}, najniższy kontrast {worst[0]:.2f}:1 ({worst[1]!r})')
    if len(sys.argv) > 3:   # siatka: 5 slajdów + okładka rolki
        tw_, th_, gp = 270, 338, 12
        cov = Image.open(os.path.join(HERE, 'okladka-rolki.jpg')).resize((190, th_), Image.LANCZOS)
        grid = Image.new('RGB', (gp + 5 * (tw_ + gp) + 190 + gp, th_ + 2 * gp), (235, 235, 235))
        for i, im in enumerate(slides):
            grid.paste(im.resize((tw_, th_), Image.LANCZOS), (gp + i * (tw_ + gp), gp))
        grid.paste(cov, (gp + 5 * (tw_ + gp), gp))
        grid.save(sys.argv[3], quality=88)
        print('siatka:', sys.argv[3])
