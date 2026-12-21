# Rolki „PRZED → PO” – mieszkanie w Ostródzie, ul. 11 Listopada 13A/1: kuchnia, salon, pokój, sypialnia, łazienka, spiżarnia.
# Osiem wariantów (zmienna środowiskowa WARIANT=1…8; opis wariantów 4–8 przy konfiguracji): 1 „Państwa styl” (dzień, światło), 2 „Wieczorem” (inne zdjęcia „po”),
# 3 „Dzień czy wieczór?” – serie po trzy zdjęcia: PRZED 1 s -> DZIEŃ 1,5 s -> WIECZÓR 1,5 s (12 różnych przejść w jednej rolce).
# Wariant 3 ma też delikatny syntetyczny dzwoneczek na początku każdej serii (własny, bez zewnętrznych plików); REMIKS=1 = tylko nowy
# miks audio do gotowego mp4 w OUT_DIR (obraz kopiowany bez renderowania).
# TABLETKA=A|B|C (krycie czarnego tła środkowego panelu 60 / 45 / 30 %; domyślnie B w wariancie 3, w wariantach 1–2 pełne 86 %).
# Każda para: PRZED 1 s -> przejście -> PO 3 s; każda z 12 zmian (6 + 6) ma inne przejście i inny hook wzrokowy.
# Zdjęcia „po” to wirtualna aranżacja – pod dużym „PO” zawsze podpis „propozycja aranżacji · wizualizacja”; nad nim jedno hasło korzyści.
# Oprawa, plansze (dane, CTA, końcowa), dolny pasek i miks muzyki: generuj_rolke.py (import, bez kopiowania).
# Użycie: [WARIANT=2] [JEZYK=en] [TABLETKA=B] python3 -I generuj_rolke_przed_po.py FOTO_DIR OUT_DIR [czasy klatek kontrolnych…]
#   FOTO_DIR: 43..60.webp (pary od zleceniodawcy) oraz agent.jpg (portret agenta, kwadrat) – poza repo.
import glob, math, os, re, subprocess, sys
KAT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [KAT, os.path.join(KAT, '../../murarska/kampania/skrypty')]
import generuj_kampanie as g
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
# pary są w .webp; zdjęć pierwszej rolki (jej sekwencja buduje się przy imporcie, tu nieużywana) może nie być – wtedy szary kadr zastępczy
g.src = lambda n: Image.open(p[0]).convert('RGB') if (p := glob.glob(f'{g.SRC}/{n}.*')) else Image.new('RGB', (1600, 1200), (90, 90, 90))
import generuj_rolke as r

W, H, FPS, ZOLTY, ease = r.W, r.H, r.FPS, r.ZOLTY, g.ease
Y0, PH = r.PASEK_G, r.PASEK_D - r.PASEK_G          # pole zdjęcia między paskami
CY = Y0 + PH // 2
WIZ = 'propozycja aranżacji · wizualizacja'
T_PRZED, T_PO, T_OTW = 1.0, 3.0, 1.6

# Para: (przed, po, nazwa, środek kadru przed, środek kadru po, dokąd kadr PO odjeżdża, przejście, czas przejścia, hasło przy PO)
# Ten sam środek przed/po = kadry nakładają się w przejściu. Hasła: tylko korzyści i cechy z dane-oferty.md, bez liczb.
WARIANTY = {
    1: dict(plik='przed-po', otw=('PAŃSTWA POMYSŁ, PAŃSTWA STYL', 'Przed i po · ' + WIZ), cta='ZAPRASZAMY NA PREZENTACJĘ',
            muz=('andriig-peaceful-peaceful-music-633095.mp3', 0.0),
            pary=[('43', '44', 'KUCHNIA', 0.42, 0.42, 0.48, 'suwak', 0.6, 'Kolor frontów? Państwa wybór'),
                  ('45', '46', 'SALON', 0.42, 0.42, 0.60, 'blysk', 0.5, 'Kominek w roli głównej'),
                  ('48', '47', 'POKÓJ', 0.45, 0.34, 0.52, 'kostka', 0.6, 'Ustawna przestrzeń, dowolne kolory ścian'),
                  ('49', '50', 'SYPIALNIA', 0.42, 0.42, 0.72, 'kolo', 0.6, 'Jasny pokój, naturalne światło'),
                  ('52', '51', 'ŁAZIENKA', 0.50, 0.50, 0.50, 'zaluzje', 0.6, 'Gotowa na Państwa aranżację'),
                  ('54', '53', 'SPIŻARNIA', 0.45, 0.45, 0.40, 'swiatlo', 0.9, 'Światło z okna dachowego')]),
    2: dict(plik='przed-po-2', otw=('A WIECZOREM? PRZED I PO', 'Propozycja aranżacji na wieczór · wizualizacja'), cta='ZAPRASZAMY NA OGLĘDZINY',
            muz=('velariomusic-peaceful-music-605271.mp3', 60.0),
            pary=[('43', '57', 'KUCHNIA', 0.42, 0.42, 0.46, 'zmierzch', 0.8, 'Ciepłe światło na wieczór'),
                  ('45', '56', 'SALON', 0.42, 0.42, 0.60, 'drzwi', 0.6, 'Wieczór przy kominku'),
                  ('48', '60', 'POKÓJ', 0.45, 0.36, 0.54, 'wjazd', 0.7, 'Jedna przestrzeń, różne nastroje'),
                  ('49', '59', 'SYPIALNIA', 0.42, 0.42, 0.70, 'zegar', 0.7, 'Przytulnie o każdej porze'),
                  ('52', '55', 'ŁAZIENKA', 0.50, 0.50, 0.50, 'szachownica', 0.8, 'Odważniejsze kolory? Państwa decyzja'),
                  ('54', '58', 'SPIŻARNIA', 0.45, 0.45, 0.40, 'ostrosc', 0.7, 'Miejsce na Państwa pomysł')]),
    # Seria: (nazwa, przed, dzień, wieczór, środki kadrów ×3, przejście przed->dzień, czas, przejście dzień->wieczór, czas, hasło na dzień i wieczór)
    # „46N” / „53N” = wersja wieczorna zrobiona programowo z ujęcia dziennego (nie ma jeszcze osobnych zdjęć od zleceniodawcy)
    3: dict(plik='dzien-noc', otw=('DZIEŃ CZY WIECZÓR? PRZED I PO', 'Propozycja aranżacji · wizualizacja'), cta='ZAPRASZAMY DO OSTRÓDY',
            muz=('atlasaudio-calm-meditation-630762.mp3', 10.0), pary=[], dzwonki=True,
            serie=[('SALON', '45', '46', '46N', 0.42, 0.42, 0.50, 'blysk', 0.5, 'ksiezyc', 0.8, 'Z kominkiem o każdej porze'),
                   ('ŁAZIENKA', '52', '51', '55', 0.50, 0.50, 0.50, 'szachownica', 0.8, 'swiatlo', 0.9, 'Jasna czy ciemna? Państwa wybór'),
                   ('SYPIALNIA', '49', '50', '59', 0.42, 0.42, 0.42, 'kolo', 0.6, 'zegar', 0.7, 'Gra światłem, dwa nastroje'),
                   ('KUCHNIA', '43', '44', '57', 0.42, 0.42, 0.42, 'suwak', 0.6, 'zmierzch', 0.8, 'Kolory dobierają Państwo sami'),
                   ('SPIŻARNIA', '54', '53', '53N', 0.45, 0.45, 0.42, 'ostrosc', 0.7, 'gwiazdy', 0.9, 'Poddasze gotowe na Państwa pomysł'),
                   ('POKÓJ', '48', '47', '60', 0.45, 0.36, 0.38, 'kostka', 0.6, 'roleta', 0.9, 'Ustawna przestrzeń, Państwa styl')])}
# Wariant 4: serie dowolnej długości – (nazwa, hasło, ujęcia [(zdjęcie, środek kadru, etykieta)] od PRZED, przejścia [(rodzaj, czas)]).
# Każde przejście zmienia jedną rzecz (styl, wanna -> prysznic, jasna -> ciemna, dzień -> wieczór) i ma hook pasujący do tej zmiany.
# Kuchnia i spiżarnia nie mają nowych wizualizacji (ujęcia z wariantu 3) – żeby je pominąć, wpisać ich nazwy w POMIN.
POMIN = ()        # np. ('KUCHNIA', 'SPIŻARNIA')
DZ, WI = 'PO · DZIEŃ', 'PO · WIECZÓR'
WARIANTY[4] = dict(plik='przed-po-4', otw=('JEDNO MIESZKANIE, WIELE POMYSŁÓW', 'Przed i po · ' + WIZ), cta='ZAPRASZAMY DO KONTAKTU',
    muz=('atlasaudio-calm-meditation-635573.mp3', 6.0), pary=[], dzwonki=True, otwf=('45', '71', '63', 0.50),
    serie4=[x for x in [
        ('SALON', 'Jeden salon, różne style', [('45', 0.44, ''), ('71', 0.53, DZ), ('72', 0.53, 'PO · INNY STYL'), ('63', 0.53, WI)],
         [('blysk', 0.5), ('walek', 0.8), ('ksiezyc', 0.8)]),
        ('ŁAZIENKA', 'Wanna czy prysznic? Państwa decyzja', [('52', 0.50, ''), ('68', 0.50, 'PO · Z WANNĄ'), ('70', 0.50, 'PO · Z PRYSZNICEM'), ('69', 0.50, 'PO · CIEMNA WERSJA')],
         [('szachownica', 0.8), ('fala', 0.8), ('swiatlo', 0.9)]),
        ('SYPIALNIA', 'Spokojna sypialnia, dzień i wieczór', [('49', 0.42, ''), ('66', 0.56, DZ), ('67', 0.56, WI)], [('kolo', 0.6), ('zegar', 0.7)]),
        ('KUCHNIA', 'Kuchnia w Państwa kolorach', [('43', 0.42, ''), ('44', 0.42, DZ), ('57', 0.42, WI)], [('suwak', 0.6), ('zmierzch', 0.8)]),
        ('SPIŻARNIA', 'Spiżarnia według Państwa pomysłu', [('54', 0.45, ''), ('53', 0.45, DZ), ('53N', 0.42, WI)], [('ostrosc', 0.7), ('gwiazdy', 0.9)]),
        ('POKÓJ', 'Ten sam pokój, inny nastrój', [('48', 0.45, ''), ('64', 0.58, DZ), ('65', 0.58, WI)], [('kostka', 0.6), ('roleta', 0.9)])]
        if x[0] not in POMIN])
# Wariant 5: samo PRZED -> PO (PO 3 s, jedna propozycja na pomieszczenie, na zmianę ujęcie dzienne i wieczorne), bez spiżarni; nowe hasła i przejścia.
WARIANTY[5] = dict(plik='przed-po-5', otw=('TE SAME ŚCIANY, NOWE MOŻLIWOŚCI', 'Przed i po · ' + WIZ), cta='ZAPRASZAMY NA SPOTKANIE',
    muz=('andriig-peaceful-peaceful-music-633095.mp3', 70.0), pary=[], dzwonki=True, otwf=('43', '84', '84', 0.42),
    serie4=[('KUCHNIA', 'Jasna kuchnia w Państwa stylu', [('43', 0.42, ''), ('84', 0.42, 'PO')], [('paleta', 0.8)]),
            ('ŁAZIENKA', 'Ciepłe światło, spokojne kolory', [('82', 0.50, ''), ('81', 0.50, 'PO')], [('lampa', 0.8)]),
            ('SALON', 'Kominek w centrum salonu', [('45', 0.44, ''), ('79F', 0.50, 'PO')], [('odslona', 1.0)]),   # „F” = całe zdjęcie 4:3 wpasowane w kadr (sofa i oba fotele)
            ('SYPIALNIA', 'Odnowiona, gotowa na Państwa kolory', [('49', 0.42, ''), ('75', 0.56, 'PO')], [('zaluzje', 0.6)]),
            ('POKÓJ', 'Dobra przestrzeń, wiele ustawień', [('48', 0.45, ''), ('74', 0.58, 'PO')], [('wjazd', 0.7)])])
# Warianty 6–8: aranżacje w stylu „ziemia, natura, lata 20.–30.” (cegła, drewno, zieleń, len, mosiądz). Zdjęcia 16:9 i salon idą w kadrze „F”.
# Nazwa pomieszczenia wg funkcji na wizualizacji: ujęcia z łóżkiem (99–101) mają okno pokoju 48, ujęcie z sofą i biurkiem (98) – układ pokoju 49.
WARIANTY[6] = dict(plik='natura-6', otw=('CEGŁA, DREWNO, ZIELEŃ', 'Przed i po · ' + WIZ), cta='ZAPRASZAMY NA PREZENTACJĘ',
    muz=('atlasaudio-calm-music-594874.mp3', 120.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('45F', '85F', '85F', 0.50), otwx=350,
    serie4=[('SALON', 'Kominek, zieleń i ciepło', [('45', 0.44, ''), ('85F', 0.50, 'PO')], [('plomien', 0.9)]),
            ('KUCHNIA', 'Drewno i cegła na co dzień', [('43', 0.42, ''), ('91', 0.42, 'PO')], [('cegly', 0.9)]),
            ('ŁAZIENKA', 'Cegła i drewno także w łazience', [('52', 0.50, ''), ('96', 0.50, 'PO')], [('fala', 0.8)]),
            ('POKÓJ', 'Zielone ściany, spokojna przestrzeń', [('49', 0.42, ''), ('98F', 0.50, 'PO')], [('lisc', 0.8)]),
            ('SYPIALNIA', 'Sen w kolorach natury', [('48', 0.45, ''), ('100', 0.55, 'PO')], [('ostrosc', 0.7)])])
WARIANTY[7] = dict(plik='lata-20-30-7', otw=('TAK JEST. TAK MOŻE BYĆ.', 'Klimat lat 20. i 30. · wizualizacja'), cta='UMÓWMY SIĘ NA SPOTKANIE',
    muz=('velariomusic-peaceful-music-605271.mp3', 0.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('52', '97', '97', 0.50),
    serie4=[('ŁAZIENKA', 'Cegła, kamień i mosiądz', [('52', 0.50, ''), ('97', 0.50, 'PO')], [('szachownica', 0.8)]),
            ('SALON', 'Złote ramy, aksamit, kryształ', [('45', 0.44, ''), ('87F', 0.50, 'PO')], [('deco', 0.9)]),
            ('KUCHNIA', 'Szałwiowa zieleń i jodełka', [('43', 0.42, ''), ('95', 0.45, 'PO')], [('drzwi', 0.6)]),
            ('SYPIALNIA', 'Len, cegła i złote zasłony', [('48', 0.45, ''), ('99', 0.55, 'PO')], [('kostka', 0.6)])])
WARIANTY[8] = dict(plik='dzien-wieczor-8', otw=('CIEPŁO ZIEMI OD RANA DO WIECZORA', 'Przed i po · ' + WIZ), cta='ZAPRASZAMY NA OGLĄDANIE',
    muz=('atlasaudio-calm-meditation-630762.mp3', 70.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('48', '100', '101', 0.50),
    serie4=[('SYPIALNIA', 'Ciepłe lampy na wieczór', [('48', 0.45, ''), ('100', 0.55, DZ), ('101', 0.55, WI)], [('blysk', 0.5), ('lampa', 0.8)]),
            ('SALON', 'Ochra i ogień w kominku', [('45', 0.44, ''), ('89F', 0.50, 'PO')], [('odslona', 1.0)]),
            ('KUCHNIA', 'Rano słońce, wieczorem ciepłe światło', [('43', 0.42, ''), ('93', 0.45, DZ), ('94', 0.45, WI)], [('suwak', 0.6), ('zmierzch', 0.8)]),
            ('POKÓJ', 'Miejsce do pracy i odpoczynku', [('49', 0.42, ''), ('98F', 0.50, 'PO')], [('wjazd', 0.7)])])
S1, S2 = 'STYL 1', 'STYL 2'
WARIANTY[9] = dict(plik='dwa-style-9', otw=('TO SAMO MIESZKANIE. DWA STYLE.', 'Który wybiorą Państwo? · wizualizacja'), cta='STYL 1 CZY STYL 2?',
    cta2='PROSIMY NAPISAĆ W KOMENTARZU', pasy=(S1, S2), tpo=2.0,
    muz=('atlasaudio-calm-music-594874.mp3', 44.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('125', '105', '108', 0.50),
    serie4=[('KORYTARZ', 'Pierwsze wrażenie już od progu', [('125', 0.50, ''), ('105', 0.50, S1), ('108', 0.50, S2)], [('zgory', 0.6), ('zdolu', 0.6)]),
            ('SALON', 'Aksamit, złoto i ogień w kominku', [('45', 0.44, ''), ('119F', 0.50, S1), ('121F', 0.50, S2)], [('zlewej', 0.6), ('zprawej', 0.6)]),
            ('KUCHNIA', 'Jasna elegancja czy głęboka czerwień?', [('43', 0.42, ''), ('110', 0.47, S1), ('111', 0.47, S2)], [('wyjscie', 0.7), ('goradol', 0.6)]),
            ('SYPIALNIA', 'Oliwka czy granat i złoto?', [('48', 0.45, ''), ('124', 0.42, S1), ('122', 0.42, S2)], [('chowanie', 0.7), ('ukos', 0.6)])])
P9 = [x[0] for sr in WARIANTY[9]['serie4'] for x in sr[3]]; assert all(len(sr[2]) <= 3 for sr in WARIANTY[9]['serie4'])   # rolka 9: najwyżej 2 PO na serię
assert not set(P9) & ({p[6] for v in WARIANTY.values() for p in v['pary']} | {x for sr in WARIANTY[3]['serie'] for x in (sr[7], sr[9])} | {x[0] for w in range(4, 9) for sr in WARIANTY[w]['serie4'] for x in sr[3]})   # żadne przejście rolki 9 nie było w rolkach 1–8
# Rolka 10: jak 9, ale z lektorem – czasy serii pod nagranie (piąty element serii: czas PRZED i czasy kolejnych PO); początek serii 0,2–0,25 s przed zdaniem lektora.
# glos: kolejne zdania nagrania (pliki lNN.wav w katalogu LEKTOR) = (numer sceny, sekunda sceny, w której zdanie się zaczyna)
WARIANTY[10] = dict(plik='lektor-10', otw=('DWA STYLE. JEDNO MIESZKANIE.', 'Styl 1 czy styl 2? · wizualizacja'), cta='STYL 1 CZY STYL 2?',
    cta2='PROSIMY NAPISAĆ W KOMENTARZU', pasy=(S1, S2), totw=8.0, tpl=(5.1, 3.9, 3.0),
    glos=[(0, 0.15), (0, 3.6), (1, 0.2), (1, 3.05), (2, 0.25), (3, 0.25), (4, 0.25), (5, 0.25), (5, 2.6), (6, 0.2), (7, 0.2)],
    muz=('atlasaudio-calm-meditation-635573.mp3', 62.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('49', '117', '98', 0.60),
    serie4=[('POKÓJ', 'Aksamit, złoto albo cegła, zieleń', [('49', 0.42, ''), ('117', 0.62, S1), ('98F', 0.50, S2)], [('nprawa', 0.5), ('pgora', 0.5)], (3.0, 1.2, 1.5)),
            ('KUCHNIA', 'Oliwkowa klasyka albo nowoczesny marmur', [('43', 0.42, ''), ('112', 0.47, S1), ('109', 0.47, S2)], [('plewa', 0.4), ('wdol', 0.4)], (0.7, 1.05, 1.45)),
            ('KORYTARZ', 'Korytarz, który robi pierwsze wrażenie', [('125', 0.50, ''), ('107', 0.50, 'PO')], [('zaslony', 0.45)], (0.7, 1.45)),
            ('SALON', 'Kominek w kamieniu albo w cegle', [('45', 0.44, ''), ('120F', 0.50, S1), ('85F', 0.50, S2)], [('wyjrog', 0.4), ('wlewa', 0.4)], (1.3, 1.0, 0.85)),
            ('SYPIALNIA', 'Sypialnia na spokojne wieczory', [('48', 0.45, ''), ('123', 0.42, S1), ('100', 0.55, S2)], [('chowlg', 0.5), ('ukosld', 0.5)], (0.8, 0.9, 3.1))])
P10 = [x[0] for sr in WARIANTY[10]['serie4'] for x in sr[3]]; assert all(len(sr[2]) <= 3 for sr in WARIANTY[10]['serie4']) and not set(P10) & set(P9)   # najwyżej 2 PO; inne przejścia niż w rolce 9
# Rolki 11–12: lektor porównuje. 11: PRZED → porównanie w podzielonym kadrze
# (przejścia por*: linia staje w połowie, potem odsłania całe PO) → PO. 12: PRZED → dwa style naraz (zdjęcie 'a+b': STYL 1 u góry, STYL 2 na dole).
DUO = S1 + ' · ' + S2
WARIANTY[11] = dict(plik='porownanie-11', otw=('PORÓWNAJMY: DZIŚ I PO ZMIANIE', 'Przed i po · wizualizacja'), cta='KTÓRA ZMIANA NAJLEPSZA?',
    cta2='PROSIMY NAPISAĆ W KOMENTARZU', totw=2.6, tpl=(7.3, 5.4, 3.0), duck=14.0,
    glos=[(0, 0.3), (1, 0.25), (2, 0.25), (3, 0.25), (4, 0.25), (5, 0.25), (5, 4.5), (6, 0.15), (6, 2.95), (7, 0.15)],
    muz=('velariomusic-peaceful-music-605271.mp3', 100.0), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('43', '95', '95', 0.44),
    serie4=[('KUCHNIA', 'Szałwiowa zieleń, podłoga w jodełkę', [('43', 0.42, ''), ('95', 0.45, 'PO')], [('porp', 1.75)], (2.4, 2.45)),
            ('SALON', 'Dziś biel, po zmianie ochra', [('45F', 0.50, ''), ('89F', 0.50, 'PO')], [('porl', 1.4)], (1.8, 1.4)),
            ('ŁAZIENKA', 'Po zmianie cegła i drewno', [('52', 0.50, ''), ('96', 0.50, 'PO')], [('porg', 1.4)], (1.4, 1.4)),
            ('KORYTARZ', 'Wieczorem elegancki i przytulny', [('125', 0.50, ''), ('106', 0.50, 'PO')], [('pord', 1.4)], (0.9, 1.6)),
            ('SYPIALNIA', 'Cegła i ciepłe światło', [('48', 0.45, ''), ('101', 0.55, 'PO')], [('pors', 1.5)], (1.0, 4.7))])
WARIANTY[12] = dict(plik='porownanie-stylow-12', otw=('JEDNO WNĘTRZE, DWA POMYSŁY', 'Styl 1 czy styl 2? · wizualizacja'), cta='STYL 1 CZY STYL 2?',
    cta2='PROSIMY NAPISAĆ W KOMENTARZU', pasy=(S1, S2), totw=4.1, tpl=(8.1, 7.0, 3.0), duck=14.5,
    glos=[(0, 0.3), (1, 0.25), (2, 0.25), (3, 0.25), (4, 0.25), (4, 4.3), (5, 0.15), (5, 3.6), (6, 0.15)],
    muz=('atlasaudio-calm-music-594874.mp3', 79.8), pary=[], dzwonki=True, dzw=(20.0, -32.0), otwf=('45', '87', '121', 0.44),
    serie4=[('SALON', 'Szmaragd z kryształem czy cegła, bordo', [('45', 0.44, ''), ('87+121', 0.50, DUO)], [('duolp', 0.5)], (1.1, 3.6)),
            ('KUCHNIA', 'Głęboka czerwień czy oliwkowa zieleń?', [('43', 0.42, ''), ('113+114', 0.50, DUO)], [('duoszczeki', 0.5)], (0.9, 2.6)),
            ('SYPIALNIA', 'Len i cegła czy oliwka, złoto', [('48', 0.45, ''), ('99+124', 0.50, DUO)], [('duopl', 0.5)], (1.2, 3.2)),
            ('POKÓJ', 'Aksamit i bordo czy cegła, zieleń', [('49', 0.42, ''), ('118+98', 0.50, DUO), ('118', 0.50, S1), ('98F', 0.50, S2)],
             [('duosrodek', 0.5), ('wgore', 0.45), ('wprawo', 0.45)], (1.0, 2.6, 1.1, 1.1))])
for w in (11, 12): assert not {x[0] for sr in WARIANTY[w]['serie4'] for x in sr[3]} & set(P9 + P10)   # inne przejścia niż w rolkach 9–10
# ---------- wersje językowe: JEZYK=en (nie LANG – to zmienna locale systemu). Nowy język = nowy słownik w SL + czasy lektora w WJ + głos w lektor_google.py ----------
JEZ = os.environ.get('JEZYK', 'pl')
SL = {'en': {'NA SPRZEDAŻ': 'FOR SALE', 'PRZED': 'BEFORE', 'PO': 'AFTER', 'stan bieżący': 'current state', 'STYL 1': 'STYLE 1', 'STYL 2': 'STYLE 2',
             'propozycja aranżacji · wizualizacja': 'design proposal · visualisation',
             'POKÓJ': 'ROOM', 'KUCHNIA': 'KITCHEN', 'KORYTARZ': 'HALLWAY', 'SALON': 'LIVING ROOM', 'SYPIALNIA': 'BEDROOM',
             'Aksamit, złoto albo cegła, zieleń': 'Velvet, gold or brick, green', 'Oliwkowa klasyka albo nowoczesny marmur': 'Olive classic or modern marble',
             'Korytarz, który robi pierwsze wrażenie': 'Hallway that makes a first impression', 'Kominek w kamieniu albo w cegle': 'Fireplace in stone or in brick',
             'Sypialnia na spokojne wieczory': 'A bedroom for calm evenings',
             'DWA STYLE. JEDNO MIESZKANIE.': 'TWO STYLES. ONE APARTMENT.', 'Styl 1 czy styl 2? · wizualizacja': 'Style 1 or style 2? · visualisation',
             'STYL 1 CZY STYL 2?': 'STYLE 1 OR STYLE 2?', 'PROSIMY NAPISAĆ W KOMENTARZU': 'PLEASE TELL US IN THE COMMENTS',
             'NAJWAŻNIEJSZE DANE': 'KEY FACTS', 'Mieszkanie z kominkiem · na sprzedaż': 'Apartment with a fireplace · for sale',
             'POWIERZCHNIA': 'AREA', 'POKOJE': 'ROOMS', 'LOKALIZACJA': 'LOCATION', 'KONTAKT': 'CONTACT',
             '70,2 m²': '70.2 m²', '3 pokoje + kuchnia': '3 rooms + kitchen', '70,2 m² · 3 pokoje + kuchnia': '70.2 m² · 3 rooms + kitchen',
             'mieszkanie na sprzedaż': 'apartment for sale', 'odnowione i odświeżone · do wprowadzenia': 'renovated and refreshed · ready to move in',
             'województwo warmińsko-mazurskie': 'Warmian-Masurian Voivodeship, Poland',
             'KONTAKT W SPRAWIE SPRZEDAŻY': 'CONTACT ABOUT THE SALE', 'Zadzwoń': 'Call',
             'Biuro METROHOUSE Olsztyn: ul. 11 Listopada 13, Olsztyn': 'METROHOUSE Olsztyn office: ul. 11 Listopada 13, Olsztyn',
             'BIURO OLSZTYN: UL. 11 LISTOPADA 13': 'OLSZTYN OFFICE: UL. 11 LISTOPADA 13'}}
WJ = {('en', 10): dict(totw=6.2, tpl=(5.1, 4.3, 3.0), duck=13.5,   # czasy pod angielskie zdania lektora (en-GB-Chirp3-HD-Algieba)
                       glos=[(0, 0.15), (0, 2.2), (1, 0.2), (1, 3.25), (2, 0.25), (3, 0.25), (4, 0.25), (5, 0.25), (5, 2.2), (6, 0.2), (7, 0.2)])}
T = lambda x: SL.get(JEZ, {}).get(x, x)
WAR = int(os.environ.get('WARIANT', 1)); V = WARIANTY[WAR]
if JEZ != 'pl':
    V = dict(V, **WJ[JEZ, WAR]); V.update(plik=f"{V['plik']}-{JEZ}", otw=tuple(map(T, V['otw'])), cta=T(V['cta']), cta2=T(V['cta2']), pasy=tuple(map(T, V['pasy'])),
                                          serie4=[(T(n), T(h), [(z, cx, T(e)) for z, cx, e in uj], *rest) for n, h, uj, *rest in V['serie4']])
    assert all(len(sr[1].split()) <= 6 for sr in V['serie4'])
    WIZ, S1, S2 = T(WIZ), T(S1), T(S2)
    for nazwa in ('text', 'fit', 'r_header'):   # literały plansz w generuj_rolke.py i silniku: tłumaczone w locie (dokładne dopasowanie, reszta bez zmian)
        setattr(g, nazwa, (lambda f: lambda *a, **kw: f(*[T(x) if isinstance(x, str) else x for x in a], **kw))(getattr(g, nazwa)))
PARY, OTW, SERIE, S4 = V['pary'], V['otw'], V.get('serie', []), V.get('serie4', [])
NAZWY = [x[0] for x in SERIE + S4]; OTWF = V.get('otwf', ('43', '44', '57', 0.42))     # otwarcie w trzech pasach: PRZED | DZIEŃ | WIECZÓR
for w in (4, 5, 6, 7, 8, 9, 10, 11, 12): assert len({x[0] for sr in WARIANTY[w]['serie4'] for x in sr[3]}) == sum(len(sr[3]) for sr in WARIANTY[w]['serie4'])   # warianty 4–8: każde przejście w rolce inne
TAB = os.environ.get('TABLETKA', 'B' if WAR >= 3 else 'X'); ALFA = {'A': 0.60, 'B': 0.45, 'C': 0.30, 'X': 0.86}[TAB]   # krycie tła środkowego panelu
T_DZIEN = T_NOC = 1.5; E_DZIEN, E_NOC = 'PO · DZIEŃ', 'PO · WIECZÓR'
STAN, PRZED, PO = T('stan bieżący'), T('PRZED'), T('PO')   # wariant 3: trzeci wiersz kapsuły (panelu) na ujęciach PRZED, w miejscu podpisu ujęć PO
NAD = 'OSTRÓDA · ' + T(r.POKOJE).upper()
assert len({p[6] for v in WARIANTY.values() for p in v['pary']}) == 12                       # warianty 1 + 2: dwanaście różnych przejść
assert len({x for sr in WARIANTY[3]['serie'] for x in (sr[7], sr[9])}) == 12                 # wariant 3: dwanaście różnych przejść w jednej rolce
HASLA = [p[8] for v in WARIANTY.values() for p in v['pary']] + [sr[11] for sr in WARIANTY[3]['serie']] + [sr[1] for w in (4, 5, 6, 7, 8, 9, 10, 11, 12) for sr in WARIANTY[w]['serie4']]
assert len(set(HASLA)) == len(HASLA) and all(len(h.split()) <= 6 for h in HASLA)                      # każde hasło inne, najwyżej 6 słów
if JEZ != 'pl':   # telefon z numerem kierunkowym, etykieta, adres biura; kod QR (TEL_URI) bez zmian
    r.TEL, r.ETYKIETA, r.BIURO = '+48 ' + r.TEL, T(r.ETYKIETA), tuple(map(T, r.BIURO)); r.END = r.endboard()
    r.DANE = [tuple(map(T, d)) for d in r.DANE[:-1]] + [(T('KONTAKT'), r.OSOBA, f'{r.ROLA} · tel. {r.TEL}')]; r.CTA[3] = (T(r.CTA[3][0]),) + r.CTA[3][1:]
r.DANE = [d for d in r.DANE if d[0] in map(T, ('POWIERZCHNIA', 'POKOJE', 'LOKALIZACJA', 'KONTAKT'))]   # plansza danych: tylko te cztery wiersze
r.CTA[0] = (V['cta'],) + r.CTA[0][1:]
if 'cta2' in V: r.CTA[1] = (V['cta2'],) + r.CTA[1][1:]   # rolka 9: plansza CTA jest pytaniem
TXT = ' | '.join([NAD, *OTW] + [p[2] + ' ' + p[8] for p in PARY] + [sr[0] + ' ' + sr[11] for sr in SERIE] + [' '.join([sr[0], sr[1]] + [u[2] for u in sr[2]]) for sr in S4] + [' | '.join(d) for d in r.DANE] + [c[0] for c in r.CTA])
assert set(re.findall(r'\d+', TXT)) <= {'70', '2', '3', '11', '13', '1', '781', '768', '036', '20', '30'} | ({'48'} if JEZ != 'pl' else set()) and 'KSIĘG' not in TXT.upper(), TXT

ZDJ = sorted({n for p in PARY for n in p[:2]} | {n.rstrip('N') for sr in SERIE for n in sr[1:4]} | {n.rstrip('NF') for sr in S4 for u in sr[2] for n in u[0].split('+')} | ({n.rstrip('NF') for n in OTWF[:3]} if WAR >= 3 else set()) | {'43', '44', '57'} - ({'57'} if WAR == 1 else {'44'} if WAR == 2 else set()))
assert all(glob.glob(f'{g.SRC}/{n}.*') for n in ZDJ), 'brak zdjęć w FOTO_DIR'
FOTO = {n: g.warm(g.src(n), True) for n in ZDJ}                          # ten sam preset dla przed i po
r.BG['15'] = r.BG['16'] = g.dark_bg(W, H, '43')                          # tło plansz danych i CTA: rozmyta kuchnia

def wieczor(im):
    """Wersja wieczorna z ujęcia dziennego: ciemniej i cieplej, winieta, jasne punkty (lampy, LED-y, ogień) zostają i dostają poświatę."""
    a = np.asarray(im, float) / 255; lum = a @ np.array([0.2126, 0.7152, 0.0722])
    yy, xx = np.mgrid[0:im.height, 0:im.width]; win = 1 - 0.45 * np.clip(np.hypot(xx / im.width - 0.5, yy / im.height - 0.5) / 0.7, 0, 1) ** 2
    ciemne = a * np.array([0.60, 0.47, 0.36]) * win[..., None]
    m = np.asarray(Image.fromarray((np.clip((lum - 0.72) / 0.2, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), float)[..., None] / 255
    return Image.fromarray((np.clip(ciemne + m * a * np.array([1.0, 0.86, 0.62]) * 0.75, 0, 1) * 255).astype(np.uint8))
FIT_Y = (90, 936)      # pole zdjęcia (px od góry pola): pod etykietą kategorii, nad hasłem (1146 − Y0 = 936)
def wpasuj(im, k=2):
    """Kadr „fit”: całe zdjęcie na 94 % szerokości pola (zapas na 5 % najazdu), między etykietą kategorii a hasłem,
    na rozmytym i przyciemnionym tle z tego samego zdjęcia, w cienkiej żółtej ramce."""
    w, h = W * k, PH * k; sk = max(w / im.width, h / im.height)
    tlo = im.resize((round(im.width * sk) + 1, round(im.height * sk) + 1)); tlo = tlo.crop(((tlo.width - w) // 2, (tlo.height - h) // 2, (tlo.width + w) // 2, (tlo.height + h) // 2))
    out = Image.blend(tlo.filter(ImageFilter.GaussianBlur(30 * k)), Image.new('RGB', (w, h), g.BLACK), 0.55)
    fw = round(0.94 * w); fh = round(fw * im.height / im.width); x = (w - fw) // 2; y = (FIT_Y[0] + FIT_Y[1]) * k // 2 - fh // 2
    assert PH / 2 - (PH / 2 - y / k) * 1.05 >= FIT_Y[0] - 40 and PH / 2 + ((y + fh) / k - PH / 2) * 1.05 <= FIT_Y[1]     # także przy pełnym najeździe nic nie wchodzi pod hasło
    out.paste(im.resize((fw, fh), Image.LANCZOS), (x, y)); ImageDraw.Draw(out).rectangle((x - 3 * k, y - 3 * k, x + fw + 3 * k - 1, y + fh + 3 * k - 1), outline=ZOLTY, width=3 * k)
    return out
def duo(a, b, k=2):
    """Rolka 12: dwa style w jednym polu – pierwszy u góry, drugi na dole, każde zdjęcie przycięte do połowy pola; żółta linia podziału."""
    w, h = W * k, PH * k // 2; out = Image.new('RGB', (w, 2 * h))
    for i, n in enumerate((a, b)):
        im = FOTO[n]; sk = max(w / im.width, h / im.height); im = im.resize((round(im.width * sk) + 1, round(im.height * sk) + 1), Image.LANCZOS)
        out.paste(im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width + w) // 2, (im.height + h) // 2)), (0, i * h))
    d = ImageDraw.Draw(out); d.rectangle((0, h - 7 * k, w, h + 6 * k), fill=g.BLACK); d.rectangle((0, h - 4 * k, w, h + 3 * k), fill=ZOLTY); return out
for n in [n for sr in SERIE for n in sr[1:4]] + [u[0] for sr in S4 for u in sr[2]] + (list(OTWF[:3]) if WAR >= 6 else []):
    if n.endswith('N'): FOTO[n] = wieczor(FOTO[n[:-1]])
    if n.endswith('F'): FOTO[n] = wpasuj(FOTO[n[:-1]])
    if '+' in n: FOTO[n] = duo(*n.split('+'))
SCRIM = r.SCRIM.crop((0, 0, W, PH))

def pic(n, cx, z=1.0):
    """Kadr pola zdjęcia (W×PH): pełna wysokość zdjęcia / z, środek cx (ułamek szerokości)."""
    im = FOTO[n]; hh = im.height / z; ww = hh * W / PH; assert ww <= im.width
    x0 = min(max(cx * im.width - ww / 2, 0), im.width - ww); y0 = (im.height - hh) / 2
    out = im.transform((W, PH), Image.EXTENT, (x0, y0, x0 + ww, y0 + hh), Image.BICUBIC).convert('RGBA')
    out.alpha_composite(SCRIM); return out

def _aa(draw):
    m = Image.new('L', (W * 2, PH * 2), 0); draw(ImageDraw.Draw(m)); return m.resize((W, PH), Image.BILINEAR)

def _kolor(c): return Image.new('RGBA', (W, PH), tuple(c) + (255,))

def suwak(im, xs):
    """Pionowa żółta linia z uchwytem (‹ ›) – suwak przed/po."""
    d = ImageDraw.Draw(im); y = PH // 2
    d.rectangle((xs - 7, 0, xs + 6, PH), fill=g.BLACK); d.rectangle((xs - 4, 0, xs + 3, PH), fill=ZOLTY)
    d.ellipse((xs - 54, y - 54, xs + 54, y + 54), fill=ZOLTY, outline=g.BLACK, width=4)
    for s in (-1, 1): d.polygon([(xs + s * 40, y), (xs + s * 16, y - 20), (xs + s * 16, y + 20)], fill=g.BLACK)

def _persp(dst, src):
    """Współczynniki PIL PERSPECTIVE: czworokąt dst (wyjście) <- prostokąt src."""
    m = [row for (x, y), (X, Y) in zip(dst, src) for row in ([x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y])]
    return np.linalg.solve(np.array(m, float), np.array([c for p in src for c in p], float)).tolist()

# ---------- przejścia: A, B = funkcje kadru (mnożnik zoomu), u 0..1 ----------
# --- wariant 1 ---
def t_suwak(A, B, u):
    xs = round(W * (1 - ease(u))); out = B()
    if xs > 0: out.paste(A().crop((0, 0, xs, PH)), (0, 0))
    suwak(out, xs); return out

def t_blysk(A, B, u):
    """Biały błysk + „zoom punch”: szybki najazd na PRZED, PO wraca z najazdu."""
    v = (2 * u) ** 2 if u < 0.5 else (2 - 2 * u) ** 2
    return Image.blend((A if u < 0.5 else B)(1 + 0.35 * v), _kolor((255, 255, 255)), v)

def t_kostka(A, B, u):
    """Obrót kostki 3D w lewo: wspólna krawędź pełnej wysokości, zewnętrzne krawędzie ścian uciekają w głąb i ciemnieją."""
    e = ease(u); xb = W * (1 - e); k = 0.11 * PH; out = _kolor(g.BLACK); pr = [(0, 0), (W, 0), (W, PH), (0, PH)]
    for im, quad, cien in ((A(), [(0, k * e), (xb, 0), (xb, PH), (0, PH - k * e)], e),
                           (B(), [(xb, 0), (W, k * (1 - e)), (W, PH - k * (1 - e)), (xb, PH)], 1 - e)):
        if quad[1][0] - quad[0][0] < 2: continue
        im = Image.blend(im, _kolor(g.BLACK), 0.55 * cien)
        out.alpha_composite(im.transform((W, PH), Image.PERSPECTIVE, _persp(quad, pr), Image.BICUBIC))
    ImageDraw.Draw(out).rectangle((xb - 3, 0, xb + 3, PH), fill=ZOLTY); return out

def t_kolo(A, B, u):
    """Odsłanianie kołem ze środka kadru, żółty pierścień na krawędzi."""
    rr = 2 * ease(u) * 1.03 * math.hypot(W / 2, PH / 2); box = (W - rr, PH - rr, W + rr, PH + rr)
    out = Image.composite(B(), A(), _aa(lambda d: d.ellipse(box, fill=255)))
    out.paste(_kolor(ZOLTY), (0, 0), _aa(lambda d: d.ellipse(box, outline=255, width=16))); return out

def t_zaluzje(A, B, u, n=9):
    """Żaluzje: poziome paski odsłaniają PO kaskadą od góry, każdy z żółtą krawędzią."""
    out = A(); b = B(); d = ImageDraw.Draw(out); h = PH / n
    for i in range(n):
        v = ease((u * 1.6 - 0.6 * i / (n - 1)))
        if v <= 0: continue
        y0, y1 = round(i * h), round(i * h + h * v)
        out.paste(b.crop((0, y0, W, y1)), (0, y0))
        if v < 1: d.rectangle((0, y1 - 3, W, y1 + 3), fill=ZOLTY)
    return out

def t_swiatlo(A, B, u):
    """„Zapalenie światła”: PRZED gaśnie do ciemności, pauza, PO zapala się ciepłym światłem z mrugnięciem świetlówki."""
    if u < 0.5: return Image.blend(A(), _kolor(g.BLACK), 0.96 * ease(u / 0.35))
    v = (u - 0.5) / 0.5
    b = np.interp(v, [0, 0.14, 0.24, 0.34, 1], [0.04, 0.7, 0.15, 0.8, 1])           # mrugnięcie
    out = Image.blend(_kolor(g.BLACK), B(), float(b))
    return Image.blend(out, _kolor((255, 196, 110)), float(0.3 * b * (1 - v)))      # ciepła poświata gaśnie

# --- wariant 2 ---
def t_zmierzch(A, B, u, soft=420):
    """Zmierzch: miękka zasłona schodzi z góry na dół, na jej krawędzi granatowy pas – dzień przechodzi w wieczór."""
    a = np.clip(((PH + soft) * ease(u) - np.arange(PH)) / soft, 0, 1)
    kol = lambda v: Image.fromarray(np.repeat(np.round(v).astype(np.uint8)[:, None], W, 1))
    out = Image.composite(B(), A(), kol(a * 255))
    out.paste(_kolor((16, 22, 64)), (0, 0), kol((1 - np.abs(2 * a - 1)) * 150)); return out

def t_drzwi(A, B, u):
    """Drzwi: PRZED rozsuwa się od środka na boki, za nim PO lekko odjeżdża z najazdu."""
    e = ease(u); d = round(W / 2 * e); a = A(); out = B(1.08 - 0.08 * e); dr = ImageDraw.Draw(out)
    if d < W // 2:
        out.paste(a.crop((d, 0, W // 2, PH)), (0, 0)); out.paste(a.crop((W // 2, 0, W - d, PH)), (W // 2 + d, 0))
    for x in (W // 2 - d, W // 2 + d): dr.rectangle((x - 4, 0, x + 3, PH), fill=ZOLTY)
    return out

def _odbicie(u):
    """easeOutBounce – dojazd ze sprężystym odbiciem."""
    for a, b, c in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, 0.75), (2.5 / 2.75, 2.25 / 2.75, 0.9375), (1.01, 2.625 / 2.75, 0.984375)):
        if u < a: return 7.5625 * (u - b) ** 2 + c
    return 1.0

def t_wjazd(A, B, u):
    """Wjazd od dołu: PO nasuwa się na przyciemniane PRZED i odbija się sprężyście u góry."""
    b = _odbicie(u); y = round(PH * (1 - b)); out = Image.blend(A(), _kolor(g.BLACK), 0.5 * min(1, b))
    if y < PH: out.paste(B().crop((0, 0, W, PH - y)), (0, y))
    if y > 0: ImageDraw.Draw(out).rectangle((0, y - 4, W, y + 3), fill=ZOLTY)
    return out

def t_zegar(A, B, u):
    """Zegar: PO odsłania się ruchem wskazówki dookoła środka kadru."""
    kat = 360 * ease(u); R = 2 * math.hypot(W, PH); rad = math.radians(kat - 90)
    out = Image.composite(B(), A(), _aa(lambda d: d.pieslice((W - R, PH - R, W + R, PH + R), -90, kat - 90, fill=255)))
    if 0 < u < 1:
        d = ImageDraw.Draw(out)
        d.line((W / 2, PH / 2, W / 2 + R * math.cos(rad), PH / 2 + R * math.sin(rad)), fill=ZOLTY, width=10)
        d.ellipse((W / 2 - 22, PH / 2 - 22, W / 2 + 22, PH / 2 + 22), fill=ZOLTY, outline=g.BLACK, width=4)
    return out

def t_szachownica(A, B, u, nx=6, ny=8):
    """Szachownica: kafle obracają się kaskadą po przekątnej – z PRZED na PO."""
    a, b = A(), B(); out = _kolor(g.BLACK); d = ImageDraw.Draw(out)
    for j in range(ny):
        for i in range(nx):
            v = min(1, max(0, u * 2.2 - 1.2 * (i + j) / (nx + ny - 2))); s = abs(1 - 2 * v)
            x0, x1, y0, y1 = round(i * W / nx), round((i + 1) * W / nx), round(j * PH / ny), round((j + 1) * PH / ny)
            w = max(1, round((x1 - x0) * s)); xx = x0 + (x1 - x0 - w) // 2
            out.paste((a if v < 0.5 else b).crop((x0, y0, x1, y1)).resize((w, y1 - y0)), (xx, y0))
            if 0 < v < 1: d.rectangle((xx, y0, xx + w - 1, y1 - 1), outline=ZOLTY, width=4)
    return out

def t_ostrosc(A, B, u):
    """Przeostrzenie: PRZED rozmywa się, w rozmyciu przenika w PO, PO łapie ostrość."""
    w = ease((u - 0.35) / 0.3); im = A() if w <= 0 else B() if w >= 1 else Image.blend(A(), B(), w)
    rr = 44 * (1 - abs(1 - 2 * u))
    maly = im.resize((W // 4, PH // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(rr / 4)).resize((W, PH), Image.BICUBIC)
    return Image.blend(im, maly, min(1, rr / 8))
# --- wariant 3: dzień -> wieczór ---
GRANAT = (10, 14, 44)
def t_gwiazdy(A, B, u):
    """Gwiazdy: dzień gaśnie w granat nocnego nieba (gwiazdy rysuje hook), z granatu wyłania się wieczór."""
    return Image.blend(A(), _kolor(GRANAT), 0.94 * ease(u / 0.45)) if u < 0.45 else Image.blend(_kolor(GRANAT), B(), ease((u - 0.45) / 0.55) * 0.94 + 0.06)

def _sierp(d, x, y, rr, tlo):
    d.ellipse((x - rr - 5, y - rr - 5, x + rr + 5, y + rr + 5), fill=g.BLACK); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ZOLTY)
    d.ellipse((x - rr * 0.35, y - rr * 1.25, x + rr * 1.35, y + rr * 0.45), fill=tlo)

def t_ksiezyc(A, B, u, soft=260):
    """Księżyc: wieczór nasuwa się miękką krawędzią z lewej na prawą, a po łuku nad krawędzią płynie księżyc w ciemnej plakietce."""
    e = ease(u); a = np.clip(((W + soft) * e - np.arange(W)) / soft, 0, 1)
    out = Image.composite(B(), A(), Image.fromarray(np.repeat(np.round(a * 255).astype(np.uint8)[None, :], PH, 0)))
    x, y = (W + soft) * e - soft / 2, PH * 0.34 - PH * 0.14 * math.sin(math.pi * e); d = ImageDraw.Draw(out)
    d.ellipse((x - 96, y - 96, x + 96, y + 96), fill=GRANAT, outline=ZOLTY, width=6); _sierp(d, x, y, 50, GRANAT); return out

def t_roleta(A, B, u):
    """Roleta: ciemna roleta zjeżdża na dzień, a gdy się podnosi, za oknem jest już wieczór."""
    out = A() if u < 0.5 else B(); h = round(PH * (ease(2 * u) if u < 0.5 else 1 - ease(2 * u - 1))); d = ImageDraw.Draw(out)
    d.rectangle((0, 0, W, h), fill=(28, 24, 22))
    for y in range(h - 60, 0, -60): d.line((0, y, W, y), fill=(52, 46, 42), width=3)
    d.rectangle((0, h - 16, W, h), fill=ZOLTY); d.ellipse((W / 2 - 18, h - 4, W / 2 + 18, h + 32), fill=ZOLTY, outline=g.BLACK, width=4); return out
# --- wariant 4: zmiana stylu i wanna -> prysznic ---
def _walek(d, y):
    """Wałek malarski: żółty walec na szerokość kadru, pod nim pałąk i rączka."""
    pts = [(W - 44, y), (W - 16, y), (W - 16, y + 104), (W / 2, y + 104), (W / 2, y + 170)]
    d.line(pts, fill=g.BLACK + (255,), width=22, joint='curve'); d.line(pts, fill=(200, 200, 200, 255), width=10, joint='curve')
    d.rounded_rectangle((W / 2 - 24, y + 160, W / 2 + 24, y + 330), 22, fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=5)
    d.rounded_rectangle((40, y - 46, W - 40, y + 46), 46, fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=6)

def t_walek(A, B, u):
    """Wałek malarski zjeżdża z góry na dół i „maluje” nowy styl – nad wałkiem jest już następne ujęcie."""
    y = round(50 + (PH + 10) * ease(u)); out = A(); out.paste(B().crop((0, 0, W, max(1, min(PH, y)))), (0, 0))
    _walek(ImageDraw.Draw(out), y); return out

WODA = (120, 205, 240)
def t_fala(A, B, u):
    """Fala: woda podnosi się od dołu falującą krawędzią i zostawia za sobą następne ujęcie."""
    return _zalew(A, B, (PH + 200) * (1 - ease(u)) - 120 + 26 * np.sin(np.arange(W) / 57 + 12 * u), WODA)

def _zalew(A, B, yl, kol):
    """Następne ujęcie zalewa kadr od dołu; yl = wysokość krawędzi w każdej kolumnie, pod krawędzią pas koloru."""
    dd = np.arange(PH)[:, None] - yl[None, :]            # > 0 = pod krawędzią
    out = Image.composite(B(), A(), Image.fromarray((np.clip(dd / 6, 0, 1) * 255).astype(np.uint8)))
    out.paste(_kolor(kol), (0, 0), Image.fromarray((np.clip(1 - np.abs(dd - 30) / 34, 0, 1) * 200).astype(np.uint8))); return out
# --- wariant 5: próbnik kolorów, lampa, odsłonięcie ---
PAL = [(238, 228, 208), (214, 196, 168), (160, 140, 120), (110, 104, 100), (58, 58, 62)]      # od kremu do grafitu
def t_paleta(A, B, u):
    """Próbnik kolorów: pięć pionowych pasów zjeżdża kaskadą, każdy prowadzony próbką koloru – od kremu do grafitu."""
    out = A(); b = B(); d = ImageDraw.Draw(out); w = W / 5
    for i, kol in enumerate(PAL):
        y = round((PH + 120) * ease(u * 1.5 - 0.5 * i / 4)); x0, x1 = round(i * w), round((i + 1) * w)
        if y <= 0: continue
        out.paste(b.crop((x0, 0, x1, min(PH, y))), (x0, 0))
        if y < PH + 120: d.rounded_rectangle((x0 + 8, y - 120, x1 - 8, y), 18, fill=kol, outline=ZOLTY, width=5)
    return out

def t_lampa(A, B, u):
    """Lampa: plama ciepłego światła rozchodzi się spod górnej krawędzi kadru i odsłania następne ujęcie."""
    e = ease(u); rr = 2 * e * 1.1 * math.hypot(W / 2, PH)
    m = _aa(lambda d: d.ellipse((W - rr, -rr, W + rr, rr), fill=255)).filter(ImageFilter.GaussianBlur(24))
    out = Image.composite(B(), A(), m)
    return Image.blend(out, Image.composite(_kolor((255, 196, 110)), out, m), 0.35 * (1 - e))

def t_odslona(A, B, u, fx=0.38, fy=0.39, k0=2.4):
    """Odsłonięcie: poprzednie ujęcie przenika w zbliżenie kominka w następnym, po czym kamera odjeżdża do pełnego widoku pokoju.
    shortcut: punkt startu (fx, fy) to kominek w kadrze „fit” salonu; dla innego ujęcia podać własny."""
    b = B(); k = k0 + (1 - k0) * ease((u - 0.15) / 0.85); cw, ch = W / k, PH / k; t = (k - 1) / (k0 - 1)
    cx, cy = W / 2 + (fx * W - W / 2) * t, PH / 2 + (fy * PH - PH / 2) * t
    x0, y0 = min(max(cx - cw / 2, 0), W - cw), min(max(cy - ch / 2, 0), PH - ch)
    return Image.blend(A(), b.transform((W, PH), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC), ease(u / 0.3))
# --- warianty 6–8: motywy natury i lat 20.–30. (cegła, płomień kominka, liść, art déco) ---
def t_cegly(A, B, u, ny=12, nx=4):
    """Murowanie: następne ujęcie układa się cegłami od dołu, rząd po rzędzie, co drugi rząd przesunięty o pół cegły."""
    out = A(); b = B(); d = ImageDraw.Draw(out); h = PH / ny; w = W / nx
    for j in range(ny):
        for i in range(-1, nx):
            v = (u * 1.4 - (j + (i + 1) / (nx + 1)) / ny) / 0.4
            x0 = max(0, round((i + j % 2 / 2) * w)); x1 = min(W, round((i + 1 + j % 2 / 2) * w)); y1 = round(PH - j * h); y0 = round(y1 - h)
            if v <= 0 or x1 <= x0: continue
            out.paste(b.crop((x0, y0, x1, y1)), (x0, y0))
            if v < 1: d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=ZOLTY, width=5)
    return out

def t_plomien(A, B, u):
    """Płomień: języki ognia podnoszą się od dołu kadru i zostawiają za sobą następne ujęcie."""
    x = np.arange(W)
    return _zalew(A, B, (PH + 320) * (1 - ease(u)) - 120 - 90 * np.abs(np.sin(x / 41 + 9 * u)) - 50 * np.abs(np.sin(x / 17 - 14 * u)), (255, 140, 40))

ZIELEN = (96, 140, 84)
def _lisc(cx, cy, L, w, kat=-30.0):
    """Obrys liścia (dwa łuki paraboli) o długości 2L i szerokości 2w, obrócony o kat stopni."""
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    return [(cx + sg * w * (1 - t * t) * c - t * L * s, cy + sg * w * (1 - t * t) * s + t * L * c) for sg in (1, -1) for t in np.linspace(-1, 1, 40)[::sg]]

def t_lisc(A, B, u):
    """Liść: następne ujęcie odsłania się w rosnącym kształcie liścia ze środka kadru, z zielonym konturem."""
    e = ease(u); pts = [(2 * x, 2 * y) for x, y in _lisc(W / 2, PH / 2, 30 + 3.2 * PH * e, 14 + 3.2 * W * e)]
    out = Image.composite(B(), A(), _aa(lambda d: d.polygon(pts, fill=255)))
    out.paste(_kolor(ZIELEN), (0, 0), _aa(lambda d: d.line(pts + pts[:1], fill=255, width=24))); return out

def t_deco(A, B, u, n=9):
    """Art déco: wachlarz promieni rozkłada się od dołu kadru – środkowy pierwszy, boczne po kolei – i odsłania następne ujęcie."""
    R = 1.05 * math.hypot(W / 2, PH)
    def maska(d):
        for i in range(n):
            rr = 2 * R * ease(u * 1.6 - 0.6 * abs(i - n // 2) / (n // 2))
            if rr > 0: d.pieslice((W - rr, 2 * PH - rr, W + rr, 2 * PH + rr), 180 + i * 180 / n, 180 + (i + 1) * 180 / n, fill=255)
    out = Image.composite(B(), A(), _aa(maska)); d = ImageDraw.Draw(out)
    for i in range(1, n):
        a = math.radians(180 + i * 180 / n); d.line((W / 2, PH, W / 2 + R * math.cos(a), PH + R * math.sin(a)), fill=ZOLTY, width=5)
    return out
# --- rolka 9: przejścia kierunkowe; żółta krawędź na czole ruchu ---
def _kraw(out, x0, y0, x1, y1): ImageDraw.Draw(out).rectangle((x0, y0, x1, y1), fill=ZOLTY)
def t_zgory(A, B, u):
    """Od góry: PO zjeżdża z góry i przykrywa PRZED."""
    y = round(PH * ease(u)); out = A()
    if y > 0: out.paste(B().crop((0, PH - y, W, PH)), (0, 0)); _kraw(out, 0, y - 4, W, y + 3)
    return out
def t_zdolu(A, B, u):
    """Od dołu: nowe ujęcie wypycha poprzednie w górę (push)."""
    y = round(PH * ease(u)); out = B(); out.paste(A(), (0, -y)); out.paste(B(), (0, PH - y)); _kraw(out, 0, PH - y - 4, W, PH - y + 3); return out
def t_zlewej(A, B, u):
    """Od lewej: PO wjeżdża z lewej i przykrywa PRZED."""
    x = round(W * ease(u)); out = A()
    if x > 0: out.paste(B().crop((W - x, 0, W, PH)), (0, 0)); _kraw(out, x - 4, 0, x + 3, PH)
    return out
def t_zprawej(A, B, u):
    """Od prawej: nowe ujęcie wypycha poprzednie w lewo (push)."""
    x = round(W * ease(u)); out = B(); out.paste(A(), (-x, 0)); out.paste(B(), (W - x, 0)); _kraw(out, W - x - 4, 0, W - x + 3, PH); return out
def _kafel(out, im, k, cx, cy):
    """Wkleja `im` zmniejszone do ułamka k, ze środkiem dążącym od (cx, cy) do środka kadru, w żółtej ramce."""
    w, h = max(2, round(W * k)), max(2, round(PH * k)); x = round((cx - w / 2) * (1 - k)); y = round((cy - h / 2) * (1 - k))
    out.paste(im.resize((w, h), Image.BILINEAR), (x, y)); ImageDraw.Draw(out).rectangle((x - 4, y - 4, x + w + 3, y + h + 3), outline=ZOLTY, width=8)
def t_wyjscie(A, B, u):
    """Wychodzenie: nowe ujęcie wyłania się z małego kafla na środku i rośnie do pełnego kadru."""
    out = Image.blend(A(), _kolor(g.BLACK), 0.5 * ease(u)); _kafel(out, B(), 0.12 + 0.88 * ease(u), W / 2, PH * 0.42); return out
def t_chowanie(A, B, u):
    """Chowanie: poprzednie ujęcie kurczy się i chowa w prawym dolnym rogu, odsłaniając nowe."""
    k = 1 - ease(u); out = B()
    if k > 0.01: _kafel(out, A(), k, W - 60, PH - 60)
    return out
def t_goradol(A, B, u):
    """Rozsunięcie w pionie: poprzednie ujęcie pęka w połowie wysokości, połówki odjeżdżają w górę i w dół."""
    d = round(PH / 2 * ease(u)); a = A(); out = B(); h = PH // 2
    out.paste(a.crop((0, d, W, h)), (0, 0)); out.paste(a.crop((0, h, W, PH - d)), (0, h + d))
    for y in (h - d, h + d): _kraw(out, 0, y - 4, W, y + 3)
    return out
def t_ukos(A, B, u):
    """Po skosie: nowe ujęcie wjeżdża z prawego górnego rogu."""
    e = ease(u); x, y = round(W * (1 - e)), round(-PH * (1 - e)); out = A(); out.paste(B(), (x, y))
    if e < 1: _kraw(out, x - 4, 0, x + 3, y + PH + 3); _kraw(out, x - 4, y + PH - 4, W, y + PH + 3)
    return out

# --- rolka 10: inne warianty ruchu kierunkowego ---
def _jazda(A, B, u, a, b, gora):
    """A odjeżdża o ułamek kadru a=(dx, dy), B przyjeżdża z b=(dx, dy); `gora` – który obraz leży na wierzchu (jego obrys jest żółty)."""
    e = ease(u); pa = (round(W * a[0] * e), round(PH * a[1] * e)); pb = (round(W * b[0] * (1 - e)), round(PH * b[1] * (1 - e)))
    out = _kolor(g.BLACK)
    for im, pos in ((B(), pb), (A(), pa)) if gora == 'A' else ((A(), pa), (B(), pb)): out.paste(im, pos)
    x, y = pa if gora == 'A' else pb
    if 0 < e < 1: ImageDraw.Draw(out).rectangle((x - 4, y - 4, x + W + 3, y + PH + 3), outline=ZOLTY, width=8)
    return out
def t_nprawa(A, B, u): return _jazda(A, B, u, (0, 0), (1, 0), 'B')       # przykrycie od prawej
def t_pgora(A, B, u): return _jazda(A, B, u, (0, 1), (0, -1), 'B')       # nowe ujęcie spycha poprzednie z góry w dół
def t_plewa(A, B, u): return _jazda(A, B, u, (1, 0), (-1, 0), 'B')       # nowe ujęcie wypycha poprzednie z lewej w prawo
def t_wdol(A, B, u): return _jazda(A, B, u, (0, 1), (0, 0), 'A')         # poprzednie ujęcie wyjeżdża w dół
def t_wlewa(A, B, u): return _jazda(A, B, u, (-1, 0), (0, 0), 'A')       # poprzednie ujęcie wyjeżdża w lewo
def t_ukosld(A, B, u): return _jazda(A, B, u, (0, 0), (-1, 1), 'B')      # po skosie z lewego dolnego rogu
def t_chowlg(A, B, u):
    """Chowanie w lewym górnym rogu."""
    k = 1 - ease(u); out = B()
    if k > 0.01: _kafel(out, A(), k, 60, 60)
    return out
def t_wyjrog(A, B, u):
    """Wychodzenie z lewego dolnego rogu: nowe ujęcie rośnie od rogu do pełnego kadru."""
    out = Image.blend(A(), _kolor(g.BLACK), 0.5 * ease(u)); _kafel(out, B(), 0.1 + 0.9 * ease(u), 110, PH - 150); return out
def t_zaslony(A, B, u):
    """Zasłony: nowe ujęcie zasuwa się dwiema połówkami od lewej i od prawej do środka."""
    d = round(W / 2 * ease(u)); out = A(); b = B(); out.paste(b.crop((W // 2 - d, 0, W // 2, PH)), (0, 0)); out.paste(b.crop((W // 2, 0, W // 2 + d, PH)), (W - d, 0))
    for x in (d, W - d): _kraw(out, x - 4, 0, x + 3, PH)
    return out

# --- rolka 11: porównanie – linia podziału dojeżdża do połowy, stoi (lekko się kołysze) i dopiero potem odsłania całe PO ---
YP = 512   # pozioma linia podziału: połowa widocznej części pola (między etykietą kategorii a hasłem)
def _por(u): return 0.5 * ease(u / 0.18) if u < 0.18 else 0.5 + 0.02 * math.sin((u - 0.18) / 0.62 * 2 * math.pi) if u < 0.8 else 0.5 + 0.5 * ease((u - 0.8) / 0.2)
def _pory(f): return round(2 * f * YP if f < 0.5 else YP + (2 * f - 1) * (PH - YP))
def _wklej(out, im, box):
    if box[2] > box[0] and box[3] > box[1]: out.paste(im.crop(box), box[:2])
def t_porp(A, B, u):
    """PO wchodzi od prawej, PRZED zostaje po lewej."""
    xs = round(W * (1 - _por(u))); out = B(); _wklej(out, A(), (0, 0, xs, PH)); suwak(out, xs); return out
def t_porl(A, B, u):
    """PO wchodzi od lewej, PRZED zostaje po prawej."""
    xs = round(W * _por(u)); out = A(); _wklej(out, B(), (0, 0, xs, PH)); suwak(out, xs); return out
def t_porg(A, B, u):
    """PO wchodzi od góry, PRZED zostaje na dole."""
    y = _pory(_por(u)); out = A(); _wklej(out, B(), (0, 0, W, y)); _kraw(out, 0, y - 4, W, y + 3); return out
def t_pord(A, B, u):
    """PO wchodzi od dołu, PRZED zostaje u góry."""
    y = _pory(1 - _por(u)); out = B(); _wklej(out, A(), (0, 0, W, y)); _kraw(out, 0, y - 4, W, y + 3); return out
def t_pors(A, B, u):
    """PO otwiera się pasem od środka, PRZED zostaje po obu bokach."""
    d = round(W / 2 * _por(u)); out = A(); _wklej(out, B(), (W // 2 - d, 0, W // 2 + d, PH))
    for x in (W // 2 - d, W // 2 + d): _kraw(out, x - 4, 0, x + 3, PH)
    return out
# --- rolka 12: wejścia podwójnego kadru (B = pole z dwoma stylami); połówki wchodzą osobno ---
def _duo(A, B, u, gt, dt):
    """Górna połowa B przyjeżdża z kierunku gt=(dx, dy), dolna z dt (ułamki szerokości pola i wysokości połowy)."""
    e = 1 - ease(u); out = A(); b = B(); h = PH // 2
    for box, (dx, dy) in (((0, 0, W, h), gt), ((0, h, W, PH), dt)): out.paste(b.crop(box), (round(W * dx * e), box[1] + round(h * dy * e)))
    return out
def t_duolp(A, B, u): return _duo(A, B, u, (-1, 0), (1, 0))         # góra z lewej, dół z prawej
def t_duopl(A, B, u): return _duo(A, B, u, (1, 0), (-1, 0))         # góra z prawej, dół z lewej
def t_duoszczeki(A, B, u): return _duo(A, B, u, (0, -1), (0, 1))    # szczęki: góra z góry, dół z dołu
def t_duosrodek(A, B, u):
    """Oba style rozrastają się od linii podziału w górę i w dół."""
    d = round(PH / 2 * ease(u)); h = PH // 2; out = A(); _wklej(out, B(), (0, h - d, W, h + d))
    for y in (h - d, h + d): _kraw(out, 0, y - 4, W, y + 3)
    return out
def t_wgore(A, B, u): return _jazda(A, B, u, (0, -1), (0, 0), 'A')    # poprzednie ujęcie wyjeżdża w górę
def t_wprawo(A, B, u): return _jazda(A, B, u, (1, 0), (0, 0), 'A')    # poprzednie ujęcie wyjeżdża w prawo

TR = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_')}

# ---------- hooki wzrokowe (na klatce, współrzędne kadru 1080×1920; lt = czas w parze, u = postęp przejścia, lp = czas od początku PO) ----------
def _warstwa(img, draw):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(ov))
    ov.paste((0, 0, 0, 0), (0, 0, W, Y0)); ov.paste((0, 0, 0, 0), (0, Y0 + PH, W, H)); img.alpha_composite(ov)

def _pill_w(s, f): return round(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f) + f.size * 1.4)

def kaps_przed(img, xc, f, y=460):
    """Jedna kapsuła z dwoma wierszami: PRZED / stan bieżący (otwarcia i okładki wariantów 3–5)."""
    f2 = g.SANSB(26); w = max(_pill_w(PRZED, f), _pill_w(STAN, f2))
    g.panel(img, (xc - w // 2, y, xc + w // 2, y + 106), 0.86, 32, g.LIGHT + (255,))
    g.text(img, (xc, y + 34), PRZED, f, g.WHITE, 'mm'); g.text(img, (xc, y + 78), STAN, f2, g.LIGHT, 'mm')

def etykiety_suwaka(img, xs, y=460):
    """PRZED po lewej stronie linii, PO po prawej – jadą razem z suwakiem (tylko gdy mieszczą się w kadrze)."""
    f = r.CIEZKI(40); wa, wb = _pill_w(PRZED, f), _pill_w(PO, f)
    if WAR >= 3: wa = max(wa, _pill_w(STAN, g.SANSB(26)))
    if xs - 80 - wa >= 20: kaps_przed(img, xs - 80 - wa // 2, f, y) if WAR >= 3 else g.pill(img, xs - 80 - wa, y, PRZED, f, 'real')
    if xs + 80 + wb <= W - 20: g.pill(img, xs + 80, y, PO, f, 'ai')

# --- wariant 1 ---
def h_suwak(img, lt, u, lp):
    """Uchwyt suwaka czeka przy prawej krawędzi; w przejściu etykiety PRZED/PO jadą z linią."""
    if u <= 0:
        reg = img.crop((0, Y0, W, Y0 + PH)); suwak(reg, W); img.paste(reg, (0, Y0))
    elif u < 1: etykiety_suwaka(img, round(W * (1 - ease(u))))

STEMPEL = Image.new('RGBA', (460, 300), (0, 0, 0, 0))
ImageDraw.Draw(STEMPEL).rounded_rectangle((0, 0, 459, 299), 40, fill=ZOLTY, outline=g.BLACK, width=6)
ImageDraw.Draw(STEMPEL).text((230, 150), PO, font=r.WASKI(250), fill=g.BLACK, anchor='mm')   # czerń na żółtym: 14:1
def h_blysk(img, lt, u, lp):
    """Po błysku stempel „PO” uderza w kadr (z dużego do właściwego rozmiaru), chwilę zostaje i gaśnie."""
    s = lt - T_PRZED - 0.25                       # od szczytu błysku
    if not 0 <= s < 1.3: return
    k = 1 + 1.6 * (1 - ease(s / 0.22)); a = min(1, s / 0.08) * (1 - ease((s - 1.0) / 0.3))
    st = STEMPEL.resize((round(460 * k), round(300 * k)), Image.BICUBIC).rotate(-6, Image.BICUBIC, expand=True)
    st.putalpha(st.getchannel('A').point(lambda v: round(v * a)))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ov.paste(st, (W // 2 - st.width // 2, 760 - st.height // 2)); img.alpha_composite(ov)

def h_kostka(img, lt, u, lp):
    """Biegnące żółte strzałki ››› przy prawej krawędzi – zapowiedź obrotu."""
    if u > 0: return
    def dr(d):
        d.rounded_rectangle((650, CY - 70, 960, CY + 70), 70, fill=g.BLACK + (200,))
        for i in range(3):
            a = 70 + round(185 * max(0, math.sin(math.pi * ((lt * 2.5 - i * 0.22) % 1))))
            x = 700 + 80 * i + round(24 * ease(lt / T_PRZED))
            d.line([(x, CY - 38), (x + 38, CY), (x, CY + 38)], fill=ZOLTY + (a,), width=16, joint='curve')
    _warstwa(img, dr)

def h_kolo(img, lt, u, lp):
    """Pulsujące pierścienie w środku kadru – z tego punktu otwiera się koło (napis „PO” pulsuje potem w podpisie)."""
    if u > 0: return
    def dr(d):
        for ph in (0, 0.5):
            p = (lt * 2 + ph) % 1; rr = 30 + 130 * p; a = round(255 * (1 - p))
            d.ellipse((W / 2 - rr - 4, CY - rr - 4, W / 2 + rr + 4, CY + rr + 4), outline=g.BLACK + (a // 2,), width=18)
            d.ellipse((W / 2 - rr, CY - rr, W / 2 + rr, CY + rr), outline=ZOLTY + (a,), width=10)
        d.ellipse((W / 2 - 22, CY - 22, W / 2 + 22, CY + 22), fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=4)
    _warstwa(img, dr)

def h_zaluzje(img, lt, u, lp):
    """Szybki przelot żółtego błysku po kafelkach (skośna smuga światła) tuż przed żaluzjami."""
    p = (lt - 0.25) / 0.6
    if not 0 < p < 1: return
    x = -500 + (W + 900) * p; a = round(190 * math.sin(math.pi * p))
    def dr(d):
        d.polygon([(x, Y0), (x + 190, Y0), (x - 260, Y0 + PH), (x - 450, Y0 + PH)], fill=ZOLTY + (a // 2,))
        d.polygon([(x + 60, Y0), (x + 110, Y0), (x - 340, Y0 + PH), (x - 390, Y0 + PH)], fill=(255, 255, 255, a))
    _warstwa(img, dr)

def h_swiatlo(img, lt, u, lp):
    """Żarówka w środku kadru – zgaszona na PRZED, zapala się z promieniami razem ze światłem i gaśnie."""
    on = u >= 0.5; a = round(255 * (1 - ease(lp / 0.6)))
    if a <= 0: return
    x, y = W // 2, CY - 120; kol = (ZOLTY if on else (150, 150, 150)) + (a,); cz = g.BLACK + (a,)
    def dr(d):
        d.ellipse((x - 120, y - 120, x + 120, y + 120), fill=g.BLACK + (round(a * 0.8),), outline=kol, width=6)
        d.ellipse((x - 46, y - 66, x + 46, y + 26), fill=kol if on else None, outline=kol, width=8)        # bańka
        d.rounded_rectangle((x - 24, y + 30, x + 24, y + 62), 8, fill=kol)                                 # gwint
        d.line((x - 14, y - 4, x, y - 24, x + 14, y - 4), fill=cz if on else kol, width=6)                 # żarnik
        if on:
            k = 1 + 0.5 * max(0, 1 - (lp + 0.45) / 0.5)                                                    # promienie strzelają przy zapaleniu
            for i in range(8):
                c, s = math.cos(i * math.pi / 4 - math.pi / 2), math.sin(i * math.pi / 4 - math.pi / 2)
                if s < 0.9: d.line((x + 66 * c, y - 20 + 66 * s, x + 96 * k * c, y - 20 + 96 * k * s), fill=kol, width=8)
    _warstwa(img, dr)

# --- wariant 2 ---
def h_zmierzch(img, lt, u, lp):
    """Słońce w plakietce zachodzi na PRZED, z przejściem zamienia się w księżyc i gaśnie."""
    a = round(255 * (1 - ease((lp - 0.5) / 0.5)))
    if a <= 0: return
    x, y = 840, Y0 + 330; tlo = g.BLACK + (round(a * 0.85),); kol = ZOLTY + (a,)
    def dr(d):
        d.ellipse((x - 100, y - 100, x + 100, y + 100), fill=tlo, outline=kol, width=6)
        if u < 0.5:
            yy = y + round(26 * ease(lt / (T_PRZED + 0.4)))
            d.ellipse((x - 30, yy - 30, x + 30, yy + 30), fill=kol)
            for i in range(8):
                c, s = math.cos(i * math.pi / 4 + lt), math.sin(i * math.pi / 4 + lt)
                d.line((x + 42 * c, yy + 42 * s, x + 62 * c, yy + 62 * s), fill=kol, width=8)
        else:
            d.ellipse((x - 44, y - 44, x + 44, y + 44), fill=kol); d.ellipse((x - 16, y - 58, x + 62, y + 20), fill=g.BLACK + (a,))   # sierp
            for sx, sy in ((x - 58, y - 52), (x + 50, y + 48)): d.regular_polygon((sx, sy, 9), 4, fill=kol)                        # gwiazdki
    _warstwa(img, dr)

def h_drzwi(img, lt, u, lp):
    """Przerywana linia przez środek kadru i rozchodzące się na boki strzałki « » – tu kadr się rozsunie."""
    if u > 0: return
    off = 40 + round(26 * abs(math.sin(math.pi * lt * 2.5)))
    def dr(d):
        for y in range(Y0 - 60 + round(lt * 120) % 60, Y0 + PH, 60): d.rectangle((W // 2 - 4, y, W // 2 + 3, y + 32), fill=ZOLTY + (255,))
        for s in (-1, 1):
            for k in (0, 46):
                x = W // 2 + s * (off + k); pts = [(x, CY - 44), (x + s * 40, CY), (x, CY + 44)]
                d.line(pts, fill=g.BLACK + (255,), width=24, joint='curve'); d.line(pts, fill=ZOLTY + (255,), width=14, joint='curve')
    _warstwa(img, dr)

def h_wjazd(img, lt, u, lp):
    """Żółta zakładka „PO ▲” podskakuje przy dolnej krawędzi kadru – za nią wjedzie ujęcie PO."""
    if u > 0: return
    y = Y0 + PH - 96 - round(30 * abs(math.sin(math.pi * lt * 3)))
    def dr(d):
        d.rounded_rectangle((390, y, 690, y + 200), 30, fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=5)
        d.text((500, y + 48), PO, font=r.CIEZKI(54), fill=g.BLACK + (255,), anchor='mm')        # czerń na żółtym: 14:1
        d.polygon([(590, y + 68), (620, y + 26), (650, y + 68)], fill=g.BLACK + (255,))
    _warstwa(img, dr)

def h_zegar(img, lt, u, lp):
    """Tarcza zegara w środku kadru z pędzącymi wskazówkami – czas biegnie do wieczora."""
    if u > 0: return
    def dr(d):
        d.ellipse((W / 2 - 110, CY - 110, W / 2 + 110, CY + 110), fill=g.BLACK + (215,), outline=ZOLTY + (255,), width=8)
        for i in range(12):
            c, s = math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)
            d.line((W / 2 + 84 * c, CY + 84 * s, W / 2 + 98 * c, CY + 98 * s), fill=ZOLTY + (255,), width=6)
        for dl, kat, w, kol in ((52, lt * 120, 12, g.WHITE), (82, lt * 1440, 8, ZOLTY)):
            rad = math.radians(kat - 90); d.line((W / 2, CY, W / 2 + dl * math.cos(rad), CY + dl * math.sin(rad)), fill=kol + (255,), width=w)
        d.ellipse((W / 2 - 10, CY - 10, W / 2 + 10, CY + 10), fill=ZOLTY + (255,))
    _warstwa(img, dr)

def h_szachownica(img, lt, u, lp, nx=6, ny=8):
    """Żółte obrysy kafli przebiegają falą po przekątnej – zapowiedź obrotu kafli."""
    if u > 0: return
    def dr(d):
        for j in range(ny):
            for i in range(nx):
                a = round(255 * max(0, 1 - abs((i + j) / (nx + ny - 2) - (lt * 1.5) % 1.25) * 6))
                if a > 0: d.rectangle((round(i * W / nx) + 6, Y0 + round(j * PH / ny) + 6, round((i + 1) * W / nx) - 6, Y0 + round((j + 1) * PH / ny) - 6),
                                      outline=ZOLTY + (a,), width=10)
    _warstwa(img, dr)

def h_ostrosc(img, lt, u, lp):
    """Ramka ostrości jak w wizjerze aparatu: zaciska się na PRZED, po złapaniu ostrości na PO mruga i gaśnie."""
    a = round(255 * (1 - ease((lp - 0.3) / 0.4)))
    if a <= 0: return
    s = 330 - 130 * ease(lt / T_PRZED); y = CY - 120; n = 70
    if lp > 0 and int(lp * 10) % 2: return                                         # mruganie po złapaniu ostrości
    def dr(d):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = W / 2 + sx * s, y + sy * s; pts = [(x0 - sx * n, y0), (x0, y0), (x0, y0 - sy * n)]
                d.line(pts, fill=g.BLACK + (a,), width=20, joint='curve'); d.line(pts, fill=ZOLTY + (a,), width=10, joint='curve')
        d.line((W / 2 - 24, y, W / 2 + 24, y), fill=ZOLTY + (a,), width=6); d.line((W / 2, y - 24, W / 2, y + 24), fill=ZOLTY + (a,), width=6)
    _warstwa(img, dr)
# --- wariant 3: dzień -> wieczór ---
GW = np.random.default_rng(11).random((46, 3))      # gwiazda: x, y (górne 60 % kadru), faza migotania
def h_gwiazdy(img, lt, u, lp):
    """Gwiazdy zapalają się jedna po drugiej jeszcze na ujęciu dziennym, migoczą na granacie i gasną na wieczornym."""
    wid = (lt - 0.2) / (T_PRZED - 0.2) * 0.35 + u; a0 = 1 - ease(lp / 0.5)
    if wid <= 0 or a0 <= 0: return
    def dr(d):
        for i, (x, y, f) in enumerate(GW):
            if i / len(GW) > wid: break
            xx, yy = 40 + x * (W - 80), Y0 + 60 + y * PH * 0.6; rr = 9 + 14 * ((i * 7) % 5) / 4
            a = round(255 * a0 * (0.55 + 0.45 * math.sin(lt * 9 + f * 6.28)))
            for k, kol in ((rr + 5, g.BLACK + (a // 2,)), (rr, ZOLTY + (a,))):
                d.polygon([(xx, yy - k), (xx + k * 0.28, yy - k * 0.28), (xx + k, yy), (xx + k * 0.28, yy + k * 0.28),
                           (xx, yy + k), (xx - k * 0.28, yy + k * 0.28), (xx - k, yy), (xx - k * 0.28, yy - k * 0.28)], fill=kol)
    _warstwa(img, dr)

def h_ksiezyc(img, lt, u, lp):
    """Księżyc w plakietce wygląda zza lewej krawędzi kadru i kołysze się – zaraz ruszy przez kadr."""
    if u > 0: return
    x = -40 + 70 * ease((lt - 0.2) / 0.4) + 12 * math.sin(lt * 9); y = Y0 + PH * 0.34
    def dr(d):
        d.ellipse((x - 96, y - 96, x + 96, y + 96), fill=GRANAT + (255,), outline=ZOLTY + (255,), width=6); _sierp(d, x, y, 50, GRANAT + (255,))
    _warstwa(img, dr)

def h_roleta(img, lt, u, lp):
    """Sznurek rolety z żółtym koralikiem zwisa u góry kadru i jest pociągany w dół."""
    if u > 0: return
    dl = 150 + 90 * ease((lt - 0.2) / 0.5) + 40 * abs(math.sin(math.pi * lt * 3)); x = W / 2 + 10 * math.sin(lt * 7)
    def dr(d):
        d.line((W / 2, Y0, x, Y0 + dl), fill=g.BLACK + (255,), width=12); d.line((W / 2, Y0, x, Y0 + dl), fill=ZOLTY + (255,), width=6)
        d.ellipse((x - 26, Y0 + dl - 6, x + 26, Y0 + dl + 46), fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=5)
    _warstwa(img, dr)
# --- wariant 4 ---
def h_walek(img, lt, u, lp):
    """Wałek malarski czeka u góry kadru i podskakuje – zaraz przemaluje wnętrze."""
    if u <= 0: _warstwa(img, lambda d: _walek(d, Y0 + 50 - round(22 * abs(math.sin(math.pi * lt * 3)))))

def h_fala(img, lt, u, lp):
    """Krople wody spadają przez kadr – zaraz podniesie się fala."""
    if u > 0: return
    def dr(d):
        for i, x in enumerate((W / 2 - 230, W / 2, W / 2 + 230)):
            p = (lt * 1.6 + i * 0.37) % 1; y = Y0 + 90 + PH * 0.6 * p * p; a = round(255 * min(1, 4 * (1 - p)))
            for k, kol in ((1.18, g.BLACK + (a // 2,)), (1, WODA + (a,))):
                d.polygon([(x, y - 62 * k), (x + 30 * k, y), (x - 30 * k, y)], fill=kol); d.ellipse((x - 32 * k, y - 22 * k, x + 32 * k, y + 42 * k), fill=kol)
    _warstwa(img, dr)
# --- wariant 5 ---
def h_paleta(img, lt, u, lp):
    """Pięć próbek koloru w ciemnej plakietce – pulsują po kolei, od kremu do grafitu."""
    if u > 0: return
    def dr(d):
        d.rounded_rectangle((W / 2 - 330, CY - 190, W / 2 + 330, CY - 50), 70, fill=g.BLACK + (210,), outline=ZOLTY + (255,), width=5)
        for i, kol in enumerate(PAL):
            x = W / 2 - 240 + 120 * i; rr = 40 + 12 * max(0, math.sin(math.pi * ((lt * 2 - i * 0.18) % 1)))
            d.ellipse((x - rr, CY - 120 - rr, x + rr, CY - 120 + rr), fill=kol + (255,), outline=ZOLTY + (255,), width=4)
    _warstwa(img, dr)

def h_lampa(img, lt, u, lp):
    """Lampa wisząca u góry kadru: zgaszona kołysze się, zapala się razem z przejściem i gaśnie."""
    a = round(255 * (1 - ease(lp / 0.5)))
    if a <= 0: return
    x = W / 2 + (14 * math.sin(lt * 6) if u <= 0 else 0); y = Y0 + 150; kol = (ZOLTY if u > 0 else (170, 170, 170)) + (a,)
    def dr(d):
        d.line((W / 2, Y0, x, y), fill=g.BLACK + (a,), width=10); d.line((W / 2, Y0, x, y), fill=kol, width=4)
        d.polygon([(x - 34, y), (x + 34, y), (x + 84, y + 80), (x - 84, y + 80)], fill=g.BLACK + (a,), outline=kol, width=6)
        d.pieslice((x - 30, y + 54, x + 30, y + 110), 0, 180, fill=kol)
    _warstwa(img, dr)

def h_odslona(img, lt, u, lp):
    """Cztery żółte strzałki rozchodzą się ukośnie od środka kadru – zaraz kadr się „otworzy” na cały pokój."""
    if u > 0: return
    r0 = 70 + 50 * abs(math.sin(math.pi * lt * 2.5))
    def dr(d):
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = (W / 2 + sx * r0, CY - 120 + sy * r0), (W / 2 + sx * (r0 + 90), CY - 120 + sy * (r0 + 90))
                pts = [a, b, (b[0] - sx * 56, b[1]), b, (b[0], b[1] - sy * 56)]
                d.line(pts, fill=g.BLACK + (255,), width=24, joint='curve'); d.line(pts, fill=ZOLTY + (255,), width=12, joint='curve')
    _warstwa(img, dr)
# --- warianty 6–8 ---
def h_cegly(img, lt, u, lp):
    """Mały murek w plakietce: cegły dokładają się jedna po drugiej – zaraz kadr „wymuruje się” od nowa."""
    if u > 0: return
    n = int(lt * 6) % 6
    def dr(d):
        d.rounded_rectangle((W / 2 - 190, CY - 260, W / 2 + 190, CY - 50), 30, fill=g.BLACK + (210,), outline=ZOLTY + (255,), width=5)
        for k, (x, rz) in enumerate([(-155, 2), (5, 2), (-75, 1), (-155, 0), (5, 0)][:n + 1]):
            d.rounded_rectangle((W / 2 + x, CY - 240 + rz * 60, W / 2 + x + 150, CY - 240 + rz * 60 + 50), 8, fill=(176, 84, 52, 255), outline=ZOLTY + (255,), width=4)
    _warstwa(img, dr)

def h_plomien(img, lt, u, lp):
    """Migoczący płomień w plakietce – zaraz ogień przejdzie przez cały kadr."""
    if u > 0: return
    x, y = W / 2 + 6 * math.sin(lt * 23), CY - 90
    def dr(d):
        d.ellipse((W / 2 - 115, y - 155, W / 2 + 115, y + 75), fill=g.BLACK + (210,), outline=ZOLTY + (255,), width=5)
        for k, kol in ((1.6 + 0.2 * math.sin(lt * 17), (255, 120, 30, 255)), (0.9 + 0.15 * math.sin(lt * 29), ZOLTY + (255,))):
            d.polygon([(x, y + 42 - 104 * k), (x + 30 * k, y + 42 - 42 * k), (x - 30 * k, y + 42 - 42 * k)], fill=kol); d.ellipse((x - 32 * k, y + 42 - 64 * k, x + 32 * k, y + 42), fill=kol)
    _warstwa(img, dr)

def h_lisc(img, lt, u, lp):
    """Zielony liść kołysze się i pulsuje w środku kadru – z tego miejsca rozwinie się następne ujęcie."""
    if u > 0: return
    k = 1 + 0.15 * math.sin(lt * 8); pts = _lisc(W / 2, CY - 120, 130 * k, 60 * k, -30 + 10 * math.sin(lt * 5))
    def dr(d):
        d.polygon(pts, fill=ZIELEN + (255,)); d.line(pts + pts[:1], fill=g.BLACK + (255,), width=7); d.line((pts[0], pts[39]), fill=ZOLTY + (255,), width=6)
    _warstwa(img, dr)

def h_deco(img, lt, u, lp):
    """Wachlarz art déco w środku kadru: złote promienie migają na przemian – zaraz rozłożą się na cały kadr."""
    if u > 0: return
    x, y = W / 2, CY - 60; rr = 130 + 14 * abs(math.sin(math.pi * lt * 2.5))
    def dr(d):
        d.pieslice((x - rr - 10, y - rr - 10, x + rr + 10, y + rr + 10), 180, 360, fill=g.BLACK + (225,))
        for i in range(8):
            if (i + int(lt * 6)) % 2: d.pieslice((x - rr, y - rr, x + rr, y + rr), 180 + i * 22.5, 202.5 + i * 22.5, fill=ZOLTY + (255,))
        d.line((x - rr - 10, y, x + rr + 10, y), fill=ZOLTY + (255,), width=8)
    _warstwa(img, dr)
def _strzalka(img, lt, u, x, y, kat):
    """Hook rolki 9: żółte kółko ze strzałką w kierunku ruchu nadchodzącego przejścia; pulsuje wzdłuż tego kierunku."""
    if u > 0: return
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat)); o = 26 * abs(math.sin(math.pi * lt * 3)); x += c * o; y += s * o
    def dr(d):
        d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=5)
        P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)      # układ strzałki: a wzdłuż kierunku, b w poprzek
        d.line([P(-34, 0), P(20, 0)], fill=g.BLACK + (255,), width=14); d.polygon([P(38, 0), P(6, -28), P(6, 28)], fill=g.BLACK + (255,))
    _warstwa(img, dr)
def h_zgory(img, lt, u, lp): _strzalka(img, lt, u, W // 2, Y0 + 150, 90)
def h_zdolu(img, lt, u, lp): _strzalka(img, lt, u, W // 2, Y0 + PH - 520, -90)
def h_zlewej(img, lt, u, lp): _strzalka(img, lt, u, 110, CY, 0)
def h_zprawej(img, lt, u, lp): _strzalka(img, lt, u, W - 110, CY, 180)
def h_goradol(img, lt, u, lp): _strzalka(img, lt, u, W // 2 - 80, CY - 70, -90); _strzalka(img, lt, u, W // 2 + 80, CY + 70, 90)
def h_ukos(img, lt, u, lp): _strzalka(img, lt, u, W - 150, Y0 + 170, 135)
def h_chowanie(img, lt, u, lp): _strzalka(img, lt, u, W - 210, Y0 + PH - 560, 45)
def h_wyjscie(img, lt, u, lp):
    """Mała pulsująca żółta ramka na środku – z niej wyjdzie nowe ujęcie."""
    if u > 0: return
    k = 0.12 + 0.02 * math.sin(2 * math.pi * lt * 2); w, h = W * k, PH * k; cy = Y0 + PH * 0.42
    _warstwa(img, lambda d: d.rectangle((W / 2 - w / 2, cy - h / 2, W / 2 + w / 2, cy + h / 2), outline=ZOLTY + (255,), width=8))
def h_nprawa(img, lt, u, lp): _strzalka(img, lt, u, W - 110, CY - 120, 180)
def h_pgora(img, lt, u, lp): _strzalka(img, lt, u, W // 2, Y0 + 150, 90)
def h_plewa(img, lt, u, lp): _strzalka(img, lt, u, 110, CY, 0)
def h_wdol(img, lt, u, lp): _strzalka(img, lt, u, W // 2, CY - 60, 90)
def h_wlewa(img, lt, u, lp): _strzalka(img, lt, u, 150, CY - 60, 180)
def h_ukosld(img, lt, u, lp): _strzalka(img, lt, u, 150, Y0 + PH - 560, -45)
def h_chowlg(img, lt, u, lp): _strzalka(img, lt, u, 190, Y0 + 230, -135)
def h_wyjrog(img, lt, u, lp): _strzalka(img, lt, u, 150, Y0 + PH - 560, -45)
def h_zaslony(img, lt, u, lp): _strzalka(img, lt, u, 110, CY, 0); _strzalka(img, lt, u, W - 110, CY, 180)
def _hpor(img, lt, u, przed, po, strz):
    """Rolka 11: przed porównaniem strzałki w kierunku ruchu; w trakcie – kapsuła PRZED / stan bieżący i etykieta PO po swoich stronach linii."""
    for s in strz: _strzalka(img, lt, u, *s)
    def dr(tg, ck):
        f = r.CIEZKI(40)
        for x, y in przed: kaps_przed(tg, x, f, y)
        g.pill(tg, po[0] - _pill_w(PO, f) // 2, po[1], PO, f, 'ai')
    g.faded(img, min(1, (u - 0.1) / 0.06, (0.84 - u) / 0.06), dr)
def h_porp(img, lt, u, lp): _hpor(img, lt, u, [(W // 4, 460)], (3 * W // 4, 460), [(W - 110, CY, 180)])
def h_porl(img, lt, u, lp): _hpor(img, lt, u, [(3 * W // 4, 460)], (W // 4, 460), [(110, CY, 0)])
def h_porg(img, lt, u, lp): _hpor(img, lt, u, [(W // 2, Y0 + YP + 40)], (W // 2, Y0 + 110), [(W // 2, Y0 + 150, 90)])
def h_pord(img, lt, u, lp): _hpor(img, lt, u, [(W // 2, Y0 + 110)], (W // 2, Y0 + YP + 40), [(W // 2, 1060, -90)])
def h_pors(img, lt, u, lp): _hpor(img, lt, u, [(135, 460), (W - 135, 460)], (W // 2, 460), [(W // 2 - 90, CY - 200, 180), (W // 2 + 90, CY - 200, 0)])
def h_duolp(img, lt, u, lp): _strzalka(img, lt, u, 110, 600, 0); _strzalka(img, lt, u, W - 110, 1000, 180)
def h_duopl(img, lt, u, lp): _strzalka(img, lt, u, W - 110, 600, 180); _strzalka(img, lt, u, 110, 1000, 0)
def h_duoszczeki(img, lt, u, lp): _strzalka(img, lt, u, W // 2, Y0 + 150, 90); _strzalka(img, lt, u, W // 2, 1060, -90)
def h_duosrodek(img, lt, u, lp): _strzalka(img, lt, u, W // 2 - 80, 640, -90); _strzalka(img, lt, u, W // 2 + 80, 780, 90)
def h_wgore(img, lt, u, lp): _strzalka(img, lt, u, W // 2, 600, -90)
def h_wprawo(img, lt, u, lp): _strzalka(img, lt, u, W - 150, 600, 0)

HOOK = {k[2:]: v for k, v in list(globals().items()) if k.startswith('h_')}
assert set(TR) == set(HOOK) and all(x in TR for p in PARY for x in p[6:7]) and all(x in TR for sr in SERIE for x in (sr[7], sr[9])) and all(x[0] in TR for sr in S4 for x in sr[3])

# ---------- podpisy: nazwa pomieszczenia, duże PRZED / PO, pod PO „propozycja aranżacji · wizualizacja”, nad panelem hasło ----------
PANEL = (60, 1250, 960, 1510)
TLO_SR = [99, '']     # najniższy kontrast napisu do ŚREDNIEGO tła panelu pod napisem (bez obrysu) – informacyjnie dla wyboru tabletki
def tekst(img, xy, s, f, fill, anchor, ck):
    """Napis na panelu. Przy jaśniejszej tabletce (krycie < 80 %): miękki czarny cień + czarny obrys liter;
    asercja kontrastu ≥ 4,5:1 liczona do najjaśniejszego piksela obrysu, który bezpośrednio otacza litery."""
    if ALFA >= 0.8: return g.text(img, xy, s, f, fill, anchor, ck)
    sw = 3 if f.size >= 50 else 2; d = ImageDraw.Draw(img); box = d.textbbox(xy, s, font=f, anchor=anchor, stroke_width=sw); g.BOXES.append(box)
    pad = 26; x0, y0 = round(box[0]) - pad, round(box[1]) - pad; size = (round(box[2] - box[0]) + 2 * pad, round(box[3] - box[1]) + 2 * pad); o = (xy[0] - x0, xy[1] - y0)
    m = Image.new('L', size, 0); ImageDraw.Draw(m).text(o, s, font=f, fill=255, anchor=anchor, stroke_width=sw)
    lt_ = g._L(np.array([fill[:3]]))[0]; kontr = lambda L: (max(lt_, L) + 0.05) / (min(lt_, L) + 0.05)
    if ck:
        sr = kontr(g._L(img.convert('RGB').crop(box)).mean())
        if sr < TLO_SR[0]: TLO_SR[:] = [sr, s]
    cien = Image.new('RGBA', size, g.BLACK + (0,)); cien.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, round(v * 1.5))))
    img.alpha_composite(cien, (x0, y0))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=g.BLACK + (255,))
    if ck:
        lit = Image.new('L', size, 0); ImageDraw.Draw(lit).text(o, s, font=f, fill=255, anchor=anchor)
        ring = (np.asarray(m) > 215) & (np.asarray(lit) == 0)
        c = kontr(g._L(np.asarray(img.convert('RGB').crop((x0, y0, x0 + size[0], y0 + size[1])))[ring]).max())
        assert c >= 4.5, f'za niski kontrast {c:.2f}:1 dla {s!r}'
        if c < g.WORST[0]: g.WORST[:] = [c, s]
KAPS = set()          # pomieszczenia, których PRZED dostało w pełnym kryciu wiersz „stan bieżący” – kontrola po renderze
def podpis(img, nad, tyt, kol, linia, a=1.0, skala=1.0):
    def dr(tg, ck):
        if nad: tekst(tg, (510, 1296), nad, r.CIEZKI(34), g.WHITE + (255,), 'mm', ck)
        tekst(tg, (510, 1390), tyt, g.fit(tyt, lambda s: r.WASKI(round(s * skala)), 130, 820), kol + (255,), 'mm', ck)
        if linia: tekst(tg, (510, 1472), linia, g.fit(linia, g.SANSB, 38, 820), g.LIGHT + (255,), 'mm', ck)
        if ck and linia == STAN: KAPS.add(nad)
    g.faded(img, a, dr)

def haslo(img, s, a, y=1188):
    """Hasło korzyści: żółta plakietka z czarnym napisem tuż nad panelem – nie zasłania etykiety PO."""
    def dr(tg, ck):
        f = g.fit(s, r.CIEZKI, 44, 820); w = ImageDraw.Draw(tg).textlength(s, font=f) + 64
        ImageDraw.Draw(tg).rounded_rectangle((510 - w / 2, y - 42, 510 + w / 2, y + 42), 42, fill=ZOLTY + (255,), outline=g.BLACK + (255,), width=3)
        g.text(tg, (510, y), s, f, g.BLACK + (255,), 'mm', ck)
    g.faded(img, a, dr)

def duo_opis(img, nazwa, has, a):
    """Rolka 12, dwa style naraz (bez dużego panelu): etykieta każdej połowy, hasło na linii podziału, na dole wąska kapsuła z pomieszczeniem i podpisem wizualizacji."""
    def dr(tg, ck):
        f = r.CIEZKI(40); s = f'{nazwa} · {WIZ}'; f2 = g.fit(s, g.SANSB, 34, 900)
        for e, y in zip(V['pasy'], (Y0 + 100, Y0 + PH // 2 + 64)): g.pill(tg, 40, y, e, f, 'ai')
        g.pill(tg, (W - _pill_w(s, f2)) // 2, Y0 + PH - 96, s, f2, 'real')
    g.faded(img, a, dr); haslo(img, has, a, Y0 + PH // 2)

def klatka(reg):
    img = Image.new('RGBA', (W, H), g.BLACK + (255,)); img.paste(reg, (0, Y0)); return img

def para(k):
    przed, po, nazwa, ca, cb0, cb1, kind, T, has = PARY[k]
    def at(lt, dur):
        z = 1 + 0.05 * lt / dur; lp = lt - T_PRZED - T; u = min(1, max(0, (lt - T_PRZED) / T))
        A = lambda m=1: pic(przed, ca, z * m)
        B = lambda m=1: pic(po, cb0 + (cb1 - cb0) * ease(lp / T_PO), z * m)
        img = klatka(A() if u <= 0 else B() if u >= 1 else TR[kind](A, B, u))
        HOOK[kind](img, lt, u, lp)
        g.panel(img, PANEL, ALFA, 24, ZOLTY + (255,))
        c = min(1, u * 2.2) if kind == 'wjazd' else u          # wjazd zasłania PRZED już w pierwszej połowie przejścia
        if c < 0.5: podpis(img, nazwa, PRZED, g.WHITE, '', 1 - 2 * c)
        else:
            puls = 1 + 0.14 * abs(math.sin(2 * math.pi * lp)) if kind == 'kolo' and 0 < lp < 1 else 1   # sypialnia 1: napis PO pulsuje
            podpis(img, nazwa, PO, ZOLTY, WIZ, 2 * c - 1, puls); haslo(img, has, ease(2 * c - 1))
        return img
    return at, T_PRZED + T + T_PO

def podzial(xs):
    """Kuchnia w podzielonym kadrze (lewa część PRZED, prawa PO) z suwakiem i hasłem otwarcia – otwarcie wariantu 1 i obie okładki."""
    ca = OTWF[3] if WAR >= 6 else 0.42; reg = pic('57' if WAR == 2 else OTWF[1], ca); reg.paste(pic(OTWF[0] if WAR >= 6 else '43', ca).crop((0, 0, xs, PH)), (0, 0)); suwak(reg, xs)
    img = klatka(reg); etykiety_suwaka(img, xs)
    g.panel(img, PANEL, ALFA, 24, ZOLTY + (255,)); podpis(img, NAD, OTW[0], ZOLTY, OTW[1]); return img

def otw_suwak(lt, dur):
    """Otwarcie 1: suwak kołysze się na podzielonym kadrze i odjeżdża w prawo – zostaje samo PRZED."""
    e = ease((lt - (dur - 0.35)) / 0.35)
    x0 = V.get('otwx'); return podzial(round(((x0 or W / 2) + (20 if x0 else 80) * math.sin(2 * math.pi * lt / 1.25)) * (1 - e) + W * e))

def otw_migawki(lt, dur):
    """Otwarcie 2: sześć migawek ujęć PO (zapowiedź wieczornej aranżacji), każda z krótkim błyskiem i najazdem."""
    k = min(5, int(lt / (dur / 6))); p = lt / (dur / 6) - k; reg = pic(PARY[k][1], PARY[k][4], 1.1 - 0.06 * p)
    img = klatka(Image.blend(reg, _kolor((255, 255, 255)), 0.55 * max(0, 1 - p * 3)))
    g.panel(img, PANEL, ALFA, 24, ZOLTY + (255,)); podpis(img, NAD, OTW[0], ZOLTY, OTW[1]); return img

def seria(k):
    """Wariant 3: PRZED -> (przejście 1) -> PO · DZIEŃ -> (przejście 2) -> PO · WIECZÓR; hasło wchodzi z dniem i zostaje do końca serii."""
    nazwa, fp, fd, fn, cp, cd, cn, tr1, T1, tr2, T2, has = SERIE[k]; dur = T_PRZED + T1 + T_DZIEN + T2 + T_NOC
    def at(lt, _):
        z = 1 + 0.05 * lt / dur; kl = lambda v: min(1, max(0, v))
        u1 = kl((lt - T_PRZED) / T1); lp1 = lt - T_PRZED - T1          # lp1: czas od początku DNIA
        u2 = kl((lp1 - T_DZIEN) / T2); lp2 = lp1 - T_DZIEN - T2        # lp2: czas od początku WIECZORU
        P, D, N = (lambda m=1, f=f, c=c: pic(f, c, z * m) for f, c in ((fp, cp), (fd, cd), (fn, cn)))
        img = klatka(P() if u1 <= 0 else TR[tr1](P, D, u1) if u1 < 1 else D() if u2 <= 0 else TR[tr2](D, N, u2) if u2 < 1 else N())
        if u2 <= 0: HOOK[tr1](img, lt, u1, lp1)
        lt2 = lp1 - T_DZIEN + T_PRZED                                   # czas hooka 2 liczony tak, by przejście zaczynało się w T_PRZED
        if lt2 >= 0.2: HOOK[tr2](img, lt2, u2, lp2)
        g.panel(img, PANEL, ALFA, 24, ZOLTY + (255,))
        if u1 < 0.5: podpis(img, nazwa, PRZED, g.WHITE, STAN, 1 - 2 * u1)
        elif u2 < 0.5: podpis(img, nazwa, E_DZIEN, ZOLTY, WIZ, 2 * u1 - 1 if u1 < 1 else 1 - 2 * u2)
        else: podpis(img, nazwa, E_NOC, ZOLTY, WIZ, 2 * u2 - 1)
        haslo(img, has, ease(2 * u1 - 1)); return img
    return at, dur

def seria_n(k):
    """Wariant 4: PRZED 1 s -> PO -> PO … (każde PO 1,5 s i własna etykieta); hasło wchodzi z pierwszym PO i zostaje do końca serii."""
    nazwa, has, uj, prz, *cz = S4[k]; st = []                         # st: początki przejść
    cz = cz[0] if cz else (T_PRZED,) + ((T_PO,) if len(prz) == 1 else (V.get('tpo', T_DZIEN),) * len(prz)); t0 = cz[0]; assert len(cz) == len(uj)
    for (_, T), hold in zip(prz, cz[1:]): st.append(t0); t0 += T + hold      # jedno PO trwa 3 s, kilka PO po 1,5 s
    dur = t0
    def at(lt, _):
        z = 1 + 0.05 * lt / dur
        F = [lambda m=1, f=f, c=c: pic(f, c, z * m) for f, c, _ in uj]
        U = [min(1, max(0, (lt - s) / T)) for s, (_, T) in zip(st, prz)]
        j = max([i for i, u in enumerate(U) if u > 0], default=0)      # ostatnie rozpoczęte przejście
        img = klatka(F[j]() if U[j] <= 0 else F[j + 1]() if U[j] >= 1 else TR[prz[j][0]](F[j], F[j + 1], U[j]))
        for i, (s, (kind, T)) in enumerate(zip(st, prz)):               # hook: od 0,8 s przed swoim przejściem do początku następnego
            if (i == 0 or (lt - s + T_PRZED >= 0.2 and U[i - 1] >= 1)) and (i + 1 == len(prz) or U[i + 1] <= 0): HOOK[kind](img, lt - s + T_PRZED, U[i], lt - s - T)
        c = min(1, U[j] * 2.2) if prz[j][0] == 'wjazd' else U[j]          # wjazd zasłania poprzednie ujęcie już w pierwszej połowie przejścia
        i = j + (c >= 0.5); a = abs(2 * c - 1); u = U[j]
        if '+' in uj[i][0]: duo_opis(img, nazwa, has, a); return img
        g.faded(img, a if '+' in uj[j + (c < 0.5)][0] else 1, lambda tg, ck: g.panel(tg, PANEL, ALFA, 24, ZOLTY + (255,)))   # panel znika i wraca tylko przy kadrze z dwoma stylami
        if prz[j][0].startswith('por') and 0 < u < 1:      # rolka 11: w trakcie porównania panel opisuje obie strony
            if u < 0.06: podpis(img, nazwa, PRZED, g.WHITE, STAN, 1 - u / 0.06)
            else: podpis(img, nazwa, *((PRZED + ' · ' + PO, ZOLTY, PO + ': ' + WIZ) if u < 0.88 else (PO, ZOLTY, WIZ)), min(1, abs(u - 0.06) / 0.06, abs(u - 0.88) / 0.06))
        elif i == 0: podpis(img, nazwa, PRZED, g.WHITE, STAN, a)
        else: podpis(img, nazwa, uj[i][2], ZOLTY, WIZ, a)
        haslo(img, has, ease(2 * U[0] - 1)); return img
    return at, dur

def otw_pasy(lt, dur):
    """Otwarcie 3 i okładka: kuchnia w trzech pasach – PRZED | DZIEŃ | WIECZÓR – z kołyszącymi się żółtymi liniami podziału."""
    x1, x2 = (round(W * k / 3 + 26 * math.sin(2 * math.pi * lt / 1.2 + k)) for k in (1, 2))
    fp, fd, fn, c = OTWF; reg = pic(fn, c); reg.paste(pic(fd, c).crop((0, 0, x2, PH)), (0, 0)); reg.paste(pic(fp, c).crop((0, 0, x1, PH)), (0, 0))
    d = ImageDraw.Draw(reg)
    for x in (x1, x2): d.rectangle((x - 7, 0, x + 6, PH), fill=g.BLACK); d.rectangle((x - 4, 0, x + 3, PH), fill=ZOLTY)
    img = klatka(reg); f = r.CIEZKI(36)
    for s, xa, xb, kind in zip(V.get('pasy', ('DZIEŃ', 'WIECZÓR')), (x1, x2), (x2, W), ('ai', 'ai')): g.pill(img, (xa + xb - _pill_w(s, f)) // 2, 460, s, f, kind)
    kaps_przed(img, x1 // 2, f)
    g.panel(img, PANEL, ALFA, 24, ZOLTY + (255,)); podpis(img, NAD, OTW[0], ZOLTY, OTW[1]); return img

SCN, t = [], 0; TO = V.get('totw', T_OTW); TPL = V.get('tpl', (3.2, 2.8, 3.2))
# flagi: nowa z każdym nowym zdjęciem. Wariant 1: otwarcie pokazuje dwa (kuchnia przed i po), potem salon i pokój; wariant 2: sześć migawek otwarcia
FLAGI_T = [0, 0.4] if WAR in (1, 5, 6, 7) else [i * T_OTW / 6 for i in range(6)] if WAR == 2 else [0, 0.3, 0.6, TO, TO + 1.0, TO + 3.0]   # 3: trzy pasy otwarcia + salon przed/dzień/wieczór
for k, (fn, dur) in enumerate([({1: otw_suwak, 2: otw_migawki, 3: otw_pasy, 4: otw_pasy, 5: otw_suwak, 6: otw_suwak, 7: otw_suwak, 8: otw_pasy, 9: otw_pasy, 10: otw_pasy, 11: otw_suwak, 12: otw_pasy}[WAR], TO)] + [para(k) for k in range(len(PARY))] + [seria(k) for k in range(len(SERIE))] + [seria_n(k) for k in range(len(S4))] + list(zip((r.sc_dane, r.sc_cta, r.sc_end), TPL))):
    SCN.append((t, dur, fn))
    if WAR in (1, 5, 6, 7) and k in (2, 3): FLAGI_T += [t, t + T_PRZED]   # salon przed/po, pokój przed/po; potem komplet do końca
    t += dur
TOTAL = r.TOTAL = t
r.MUZYKA, r.MUZ_START = f'{g.REPO}/muzyka/biblioteka/{V["muz"][0]}', float(os.environ.get('MUZ_START', V['muz'][1]))
assert len(FLAGI_T) == 6

# ---------- hook dźwiękowy: dzwoneczek na pierwszej klatce każdej serii (nie na przejściach wewnątrz serii ani na planszach) ----------
SR = 48000
DZWONKI_T = [x[0] for x in SCN[1:1 + len(NAZWY)]] if V.get('dzwonki') else []      # czasy z tej samej osi czasu co obraz
assert len(DZWONKI_T) == (len(NAZWY) if V.get('dzwonki') else 0)

def dzwonek(f0, dl=1.6):
    """Miękki dzwoneczek stereo (szczyt = 1): podstawa + nieharmoniczne alikwoty dzwonka, atak 5 ms, wykładnicze wybrzmienie ok. 1 s,
    kanały lekko rozstrojone, kilka cichych odbić na krzyż jako pogłos."""
    t = np.arange(int(dl * SR)) / SR; atak = np.minimum(1, t / 0.005); atak = 0.5 - 0.5 * np.cos(np.pi * atak)
    kan = [sum(a * np.exp(-t / tau) * np.sin(2 * np.pi * f0 * k * (1 + roz) * t) for k, a, tau in ((1, 1, 0.34), (2.76, 0.4, 0.2), (5.4, 0.16, 0.11), (8.93, 0.06, 0.07))) * atak
           for roz in (-0.0012, 0.0012)]
    x = np.stack(kan, 1); y = x.copy()
    for op, w in ((0.053, 0.24), (0.097, 0.15), (0.151, 0.09)):
        n = int(op * SR); y[n:] += w * x[:-n, ::-1]
    y *= np.minimum(1, (dl - t) / 0.2)[:, None]; return y / np.abs(y).max()

def miks_dzwonki(wideo, mp4):
    """Muzyka jak w r.miks (ten sam fragment, fade-in 0,5 s, fade-out 1,5 s, −16 LUFS) + dzwonki `pod` dB pod szczytem muzyki
    w sekundzie po starcie dzwonka (nie ciszej niż podłoga; domyślnie 14 dB i −26 dBFS, rolki 6–8: 20 dB i −32 dBFS), bez duckingu; całość z powrotem do −16 LUFS; obraz kopiowany."""
    pod, podl = V.get('dzw', (14.0, -26.0)); fady = f'afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.5:.3f}:d=1.5'; surowe = ['-f', 'f32le', '-ar', str(SR), '-ac', '2']
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(r.MUZ_START), '-t', f'{TOTAL:.3f}', '-i', r.MUZYKA, '-af', fady, *surowe, '-'],
                         capture_output=True, check=True).stdout
    m = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float); tmp = mp4 + '.f32'
    def glosnosc(x):
        x.astype(np.float32).tofile(tmp); return r.lufs([*surowe, '-i', tmp, '-af', 'ebur128=peak=true'])
    m *= 10 ** ((-16 - glosnosc(m)[0]) / 20); vo = None; mg = m   # mg: muzyka przed ściszeniem pod lektora – do niej odnosi się poziom dzwonka
    if 'glos' in V:   # lektor: katalog LEKTOR (poza repo) ze zdaniami lNN.wav ze skrypty/lektor_google.py; głos −16 LUFS; muzyka 13 dB (rolka 11: 14 dB, rolka 12: 14,5 dB) ciszej tam, gdzie słychać głos, pełna w pauzach powyżej ok. 0,7 s i po ostatnim zdaniu
        def zdanie(i):   # bez ciszy na brzegach (zostaje 20 ms zapasu)
            x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', '%s/l%02d.wav' % (os.environ['LEKTOR'], i), '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
            j = np.flatnonzero(np.abs(x) > 10 ** (-45 / 20)); return x[max(0, j[0] - SR // 50):j[-1] + SR // 50]
        zd = [zdanie(i) for i in range(len(V['glos']))]; vo = np.zeros_like(m); kon = 0
        wzm = 10 ** ((-16 - glosnosc(np.repeat(np.concatenate(zd)[:, None], 2, 1))[0]) / 20)
        for x, (sc, od) in zip(zd, V['glos']):
            a = int((SCN[sc][0] + od) * SR); assert kon <= a and a + len(x) <= len(m), 'zdania lektora nachodzą na siebie albo wychodzą poza rolkę'; kon = a + len(x)
            vo[a:kon] += (x * wzm)[:, None]; print('lektor: %6.2f – %6.2f s' % (a / SR, kon / SR))
        k = SR // 20; akt = (np.abs(vo).max(1)[:len(vo) // k * k].reshape(-1, k).max(1) > 10 ** (-40 / 20)).astype(float)       # ramki 50 ms z głosem
        akt = np.convolve(akt, np.ones(15), 'same') > 0                                                                        # mostkuje przerwy do ok. 0,7 s
        okno = np.hanning(int(0.3 * SR)); n = len(akt) * k + len(okno) - 1    # splot 'same' przez FFT (bezpośredni np.convolve liczył się minutami)
        env = np.fft.irfft(np.fft.rfft(np.repeat(akt.astype(float), k), n) * np.fft.rfft(okno / okno.sum(), n), n)[(len(okno) - 1) // 2:][:len(akt) * k]   # miękkie zejście i powrót 0,3 s
        env = np.pad(env, (0, len(m) - len(env))); mg = m.copy(); m = m * (1 - (1 - 10 ** (-V.get('duck', 13) / 20)) * env)[:, None]
        gl = np.repeat(akt, k); gl = np.pad(gl, (0, len(m) - len(gl))); rms = lambda x: 20 * math.log10(np.sqrt((x[gl] ** 2).mean()))
        print('lektor: %d zdań, %.1f s; RMS we fragmentach z głosem: lektor %.1f dBFS, muzyka %.1f dBFS (różnica %.1f dB); muzyka bez ściszenia %.1f dBFS' % (len(zd), sum(map(len, zd)) / SR, rms(vo), rms(m), rms(vo) - rms(m), rms(mg)))
    mix = m.copy() if vo is None else m + vo; rap = []
    for i, t0 in enumerate(DZWONKI_T):
        a = max(0, int((t0 - 0.05) * SR)); dz = dzwonek(1568 * (1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2)[i % 6])[:len(m) - a]   # pentatonika od G6 w górę
        sm = np.abs(mg[a:a + SR]).max(); dz *= max(sm * 10 ** (-pod / 20), 10 ** (podl / 20)); mix[a:a + len(dz)] += dz   # podłoga: dzwonek słyszalny także na cichym fragmencie muzyki
        db = lambda v: 20 * math.log10(max(v, 1e-9)); rms = lambda x: np.sqrt((x ** 2).mean())
        rap.append((t0, a / SR, db(np.abs(dz).max()), db(sm), db(rms(m[a:a + SR // 2])), db(rms(mix[a:a + SR // 2])), db(np.abs(mix[a:a + SR]).max())))
    mix *= 10 ** ((-16 - glosnosc(mix)[0]) / 20); mix.astype(np.float32).tofile(tmp)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wideo, *surowe, '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    *(['-af', 'alimiter=limit=0.8:level=0:attack=2:release=40'] if 'glos' in V else []),   # szczyty głosu lektora: ogranicznik, żeby true peak został pod −1 dBTP
                    '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-shortest', '-movflags', '+faststart', mp4], check=True); os.remove(tmp)
    i, tp = r.lufs(['-i', mp4, '-map', '0:a', '-af', 'ebur128=peak=true']); assert abs(i + 16) < 0.7 and tp <= -1, (i, tp)
    print('dzwonki (start serii s | start dźwięku s | szczyt dzwonka dBFS | szczyt muzyki 1 s dBFS | RMS 0,5 s muzyka -> miks dBFS | szczyt miksu dBFS):')
    for x in rap: print('  %5.2f | %5.2f | %6.1f | %6.1f | %6.1f -> %6.1f | %6.1f' % x)
    return i, tp

def frame_at(t, flagi=None):
    g.BOXES.clear()
    s, dur, fn = next((x for x in SCN if t < x[0] + x[1]), SCN[-1])
    return r.styl1(fn(t - s, dur), t, flagi or sum(t >= x for x in FLAGI_T))

if __name__ == '__main__':
    os.makedirs(g.OUT, exist_ok=True); n = round(TOTAL * FPS); plik = V['plik']
    r.styl1(otw_pasy(0, 1) if WAR in (3, 4, 8, 9, 10, 12) else podzial(V.get('otwx', W // 2 + 60)), 0, 6).save(f'{g.OUT}/okladka-ostroda-{plik}.jpg', quality=92)   # okładka: podzielony kadr kuchni, komplet flag
    if sys.argv[3:]:   # czasy klatek kontrolnych (JPG do OUT) zamiast pełnego renderu
        for s in sys.argv[3:]: frame_at(float(s)).save(f'{g.OUT}/klatka-{float(s):05.2f}.jpg', quality=90)
    else:
        if os.environ.get('REMIKS'): os.replace(f'{g.OUT}/rolka-ostroda-{plik}.mp4', f'{g.OUT}/_niemy.mp4')   # tylko nowy miks audio, obraz bez zmian
        else:
            g.encode(f'{g.OUT}/_niemy.mp4', frame_at, n); assert KAPS == set(NAZWY), f'„{STAN}” nie na każdym PRZED: {KAPS}'
        print('muzyka: %.1f LUFS, true peak %.1f dBTP' % (miks_dzwonki if DZWONKI_T else r.miks)(f'{g.OUT}/_niemy.mp4', f'{g.OUT}/rolka-ostroda-{plik}.mp4')); os.remove(f'{g.OUT}/_niemy.mp4')
    print(f'wariant {WAR}: {TOTAL:.1f} s, {n} klatek; początki scen: {[round(x[0], 2) for x in SCN]}; flagi: {[round(x, 2) for x in FLAGI_T]}; '
          f'najniższy kontrast {g.WORST[0]:.2f}:1 ({g.WORST[1]!r})' + (f'; tabletka {TAB} ({ALFA:.0%}): do średniego tła bez obrysu {TLO_SR[0]:.2f}:1 ({TLO_SR[1]!r})' if TLO_SR[0] < 99 else ''))
