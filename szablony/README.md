# Szablony rolek i karuzel – Maciej Styczek, METROHOUSE Wrocław

Wzór, według którego powstały rolki i karuzele ofert (Kościuszki 53 m², Struga 42 m²).
Gdy Maciej pisze „zrób rolkę / karuzelę jak zwykle”, użyj tych plików.

## Pliki
| Plik | Co robi |
|---|---|
| `common.py` | Wspólny wygląd rolki 9:16 (1080×1920): rozmyte tło ze zdjęcia, domek-logo w lewym górnym rogu, napis NIERUCHOMOŚCI / BEZ STRESU, blok Metrohouse w prawym górnym rogu, złota linia i stopka „Maciej Styczek \| METROHOUSE Wrocław \| 572 518 617”. Funkcje: `photo_slide`, `list_slide`, `badge`, `end_card`. |
| `build.py` | Skleja slajdy w MP4 z przenikaniem 0,6 s: `python3 build.py <folder_slajdów> <wyjście.mp4> 3.5,3,3,...` (czas każdego slajdu w sekundach). |
| `przyklad_rolka_struga.py` | Przykład rolki: hook z ceną → zdjęcia pomieszczeń → „Najważniejsze dane” → „Co zyskują Państwo” → plansza końcowa. |
| `przyklad_rolka_kosciuszki.py` | Przykład rolki z plakietkami ZDJĘCIE OBECNE / WIZUALIZACJA (wirtualne umeblowanie), podpisem „Propozycja aranżacji · wizualizacja” na PO i rzutami. |
| `przyklad_karuzela_kosciuszki.py` | Przykład karuzeli 4:5 (1080×1350) na Instagram/Facebook. |

**Remont bez stresu Wrocław (RBS):** rolka przed/po + dzień/wieczór (Node + Playwright + ffmpeg) – zobacz [`remont-bez-stresu/rolka-przed-po/README.md`](remont-bez-stresu/rolka-przed-po/README.md).

## Użycie
```bash
cd szablony
ZDJECIA=/ścieżka/do/zdjęć/oferty python3 przyklad_rolka_struga.py /folder/na/slajdy ../assets/maciej/zdjecie-maciej.png
python3 build.py /folder/na/slajdy rolka.mp4 3.5,3,3,3,3,3,3,6,8,6
```
Nową ofertę rób jako kopię przykładu: podmień nazwy zdjęć, teksty i dane.

## Zasady (od Macieja)
- **Herbu NIE wstawiamy** – tylko domek-logo (`assets/logo/logo-maciej-styczek.png`) i blok Metrohouse (bez modyfikacji).
- **Plansza końcowa:** logo na górze, „Zapraszam na prezentację”, zdjęcie Macieja w złotym kole (`assets/maciej/zdjecie-maciej.png`), flagi języków (`assets/maciej/flagi-jezyki.png`), baner kontaktowy.
- Domyślnie **rolka 9:16**; gdy Maciej prosi o **karuzelę** – format 4:5.
- **Dane oferty tylko z opisu** – nie zgaduj ceny ani metrażu; brak ceny = nie wpisuj.
- Zdjęcia wirtualnie umeblowane oznaczaj plakietką **WIZUALIZACJA**.
- Podpis zdjęcia: stan obecny (pusty pokój, bez mebli, scena PRZED) zawsze „zdjęcie obecne”; „propozycja aranżacji · wizualizacja” tylko na wizualizacjach urządzonego wnętrza (scena PO) – podpis zmienia się razem z etykietą.
- Korzyści dla klienta zawsze jako osobny slajd „Co zyskują Państwo”.
- Kolory: czarny #140C0C, złoty #CEA852, jasnozłoty #F6DB8D, biały #F5F0E8; czcionki DejaVu Serif Bold / DejaVu Sans.
