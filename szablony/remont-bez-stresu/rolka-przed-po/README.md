# Rolka RBS: przed/po + dzień/wieczór (Remont bez stresu Wrocław)

Generator rolek 9:16 (1080×1920, 30 fps): HTML + Playwright (klatki) + ffmpeg (muzyka, SFX, MP4).

## Uruchomienie
Potrzebne: Node 18+, `npm i playwright jsqr pngjs`, `npx playwright install chromium`, ffmpeg w PATH.
```bash
node build.js moja_rolka.json                       # pełny render (~2,5 min): MP4, okładka, arkusz klatek kontrolnych
node build.js moja_rolka.json --preview=1.5,10,30   # tylko podgląd wybranych sekund (PNG w work/<nazwa_json>/)
```
Nową rolkę rób jako kopię `przyklad_rolka_dziennoc.json`. Ścieżki względne liczone są względem pliku JSON.
Zdjęcia klienta wrzuć do `zdjecia/`, muzykę do `muzyka/` (oba katalogi oraz `work/`, `sfx/` i `*.mp4` są w `.gitignore` – zdjęć klientów i muzyki nie commitujemy).
`make_sfx.sh` sam odtwarza tonalne efekty w `sfx/` przy każdym renderze.

## Schemat sceny
1. Hook: tryptyk PRZED / DZIEŃ / WIECZÓR + kicker, tytuł, podpis.
2. Każdy pokój: PRZED → PO · DZIEŃ → przygaszenie i klik → PO · WIECZÓR (hasło pokoju tylko w fazach PO).
   Przejście PRZED→PO z `rooms[].fx`: `wipeX`, `wipeXr`, `wipeY` (kurtyna), `circle` (koło, środek `circleAt`), `flash` (błysk-zoom).
3. Plansza końcowa: logo poziome, BEZPŁATNA WYCENA, CTA, telefon, e-mail, QR WhatsApp.

## Klucze JSON
- `logo` – logo w rogu (`rbs-logo-okragle.png`), `logoEnd` – logo na planszy końcowej (`rbs-logo-poziome.png`).
- `imgDir` – katalog zdjęć; `hook.panels[]` – 3 kadry hooka (`img`, `label`, `pos` = kadrowanie CSS).
- `rooms[]`: `name`, `tagline`, `przed`, `po`, `noc` (**`null` = sztuczny wieczór** wygenerowany z `po`), `pos`, `fx`, `tool` (piktogram: hammer|brush|ruler|tiles), `glow` (punkty świateł wieczorem), `accent` (akcent dźwiękowy przejścia: chime2|drop|glass|ding|pluck|marimba|kalimba|vibes), `pitch` (wysokość klik/pop, np. 0.9–1.1).
- `subPrzed` – podpis na PRZED, domyślnie „zdjęcie obecne”; `sub` – podpis na PO, domyślnie „propozycja aranżacji · wizualizacja”.
- `music` (`file`, `start`, `volume`, `fadeIn`, `fadeOut`), `roomDur`, `end`, `qr`, `qrExpect`, `out`, `cover`, `coverAt`, `sheet`.

## Zasady stylu
- Złoto z logo: gradient #FFE9A0 → #F2C94C → #E9B93A → #C9971F; czerń #140C0C; tło planszy końcowej #16181C. Fonty: Montserrat + Anton (OFL, `fonts/`).
- Logo w rogu 195 px; piktogramy 195 px.
- Bezpieczna strefa Reels: x 90–990, y 290–1650 – żadnego tekstu poza nią.
- QR do https://wa.me/48724996576 (`qr-whatsapp.png`); build sprawdza go jsQR na ostatniej klatce („OK”).
- Muzyka 25% (`volume: 0.25`, ok. −28 LUFS) z Mixkit (dla RBS). Bez dźwięków typu whoosh/szuranie – tylko tonalne SFX. W każdej rolce inny zestaw `accent` i `pitch`.
- Nigdy nie pokazujemy toalety, ludzi ani cudzych logo.
- Podpisy: PRZED = „zdjęcie obecne”, PO = „propozycja aranżacji · wizualizacja”.
- Plansza końcowa: BEZPŁATNA WYCENA, NAPISZ „WYCENA”, tel. 724 996 576, e-mail remont.bez.stresu.wroclaw@gmail.com, QR „Zeskanuj – WhatsApp”.
