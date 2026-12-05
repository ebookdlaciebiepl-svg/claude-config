# Rolka MURARSKA v3 (kolejny wariant do testu): jak v2 – pełny ekran 9:16, każde ujęcie inne, oprawa „styl 1” –
# ale w każdej parze najpierw wizualizacja „PO ODŚWIEŻENIU” (zawsze z etykietą), potem zdjęcie „DZIŚ · stan obecny”.
# Kolejność: salon -> kuchnia -> łazienka -> korytarz; inne kadry i inny układ przejść niż w v2; podpisy pokoi się nie nakładają.
# Użycie: python3 -I generuj_rolke_v3.py ZRODLA_DIR OUT_DIR FOTO_DIR [czasy klatek kontrolnych…]   (silnik: generuj_rolke_v2.py)
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I nie dodaje katalogu skryptu do ścieżki
import generuj_rolke_v2 as r
g, clip, shot, foto, CAP = r.g, r.clip, r.shot, r.foto, r.CAP

# Hook tylko na wizualizacji (z etykietą „Wizualizacja – propozycja aranżacji”): „może wyglądać”, nie „wygląda”
HOOK = ('TAK MOŻE WYGLĄDAĆ 42 m²', [('2 osobne pokoje · Wrocław, ul. Murarska', g.SANSB, 44, g.WHITE),
                                     (g.CENA_S + ' · ' + g.CENA_M2_S, g.SANSB, 46, g.GOLD_L)])
SAL, KUC = CAP('SALON', 'Od zaraz – pełne umeblowanie i wyposażenie'), CAP('KUCHNIA', 'Oddzielna, z oknem')
LAZ, KOR = r.LAZ, CAP('KORYTARZ', 'Wysokość 2,42 m · piwnica 3 m²')

# Kontrola napisów z danymi oferty (1:1): tylko liczby z oferty, bez numeru budynku, bez sugestii remontu
TXT = ' | '.join([c[0] + ' | ' + ' | '.join(l[0] for l in c[1]) for c in (HOOK, SAL, KUC, LAZ, KOR)])
assert set(re.findall(r'\d+', TXT)) <= {'2', '42', '430', '000', '10', '238', '3'} and '430 000 zł · 10 238 zł/m²' in TXT
assert not re.search(r'Murarska \d|remon|odnowion', TXT)

r.PO_KOLEI = True
r.ustaw([   # (ujęcie, podpis, czas pełnej widoczności, przejście do następnego, czas przejścia)
    (clip(shot(g.src(20), False, (0.33, 0.5, 1.06), (0.37, 0.5, 1)), False), HOOK, 1.9, 'wipe-diag', 0.7),    # salon: jak może być
    (clip(shot(foto(8399), True, (0.5, 0.46, 1.32), (0.5, 0.48, 1.2)), True), SAL, 1.1, 'push-left', 0.5),    # salon: dziś
    (clip(shot(g.src(19), False, (0.40, 0.5, 1), (0.44, 0.5, 1.06)), False), KUC, 1.2, 'iris', 0.7),          # kuchnia
    (clip(shot(foto(8405), True, (0.47, 0.5, 1), (0.43, 0.5, 1.06)), True), KUC, 1.1, 'push-down', 0.5),
    (clip(shot(g.src(18), False, (0.38, 0.5, 1), (0.42, 0.5, 1.06)), False), LAZ, 1.2, 'wipe-right', 0.7),    # łazienka
    (clip(shot(foto(8409), True, (0.47, 0.57, 1.3), (0.47, 0.55, 1.18)), True), LAZ, 1.1, 'push-up', 0.5),
    (clip(shot(g.src(25), False, (0.50, 0.5, 1), (0.48, 0.5, 1.1)), False), KOR, 1.2, 'wipe-down', 0.7),      # korytarz
    (clip(shot(foto(8407), True, (0.37, 0.52, 1.25), (0.39, 0.52, 1.12)), True), KOR, 1.3, 'fade', 0.4),
] + r.SEQ[8:])   # plansze jak w v2: dane, CTA z Credipass, plansza końcowa

if __name__ == '__main__': r.main('v3', lambda: r.frame_at(0.6, 6))   # okładka: wizualizacja salonu z etykietą, komplet flag
