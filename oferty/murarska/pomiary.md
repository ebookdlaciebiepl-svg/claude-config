# Pomiary mieszkania – ul. Murarska (podane przez Macieja, 02.12.2026)

**Powierzchnia wg księgi wieczystej: 42,00 m² (potwierdzone przez Macieja 02.12.2026) – ta wartość obowiązuje w ogłoszeniach i na planie.**

Wymiary wnętrz w metrach (pomiary taśmą, orientacyjne).

| Pomieszczenie | Wymiary | Powierzchnia (wyliczona) |
|---|---|---|
| Korytarz | dł. 4,25 (bez wnęki z szafą ok. 0,30 na końcu) × szer. 1,32; wysokość 2,42 | 5,61 m² |
| Łazienka (kształt L) | dł. całk. 2,33; od wejścia część wąska 1,11 × 1,04, potem szersza 1,20 × 1,47 (przy wannie); ściana od klatki prosta, zwężenie przez szacht (rury gazowe) między łazienką a kuchnią | ok. 2,92 m² |
| Kuchnia | od korytarza do okna 2,30 × szer. 2,94 | 6,76 m² |
| Pokój 1 (drugi po lewej od wejścia) | od korytarza do okna 3,52 × wzdłuż korytarza 3,51 (za salonem) | 12,36 m² |
| Pokój 2 (salon, pierwszy po lewej od wejścia, graniczy z klatką) | do okna 3,70 × ściana–ściana 4,23; wzdłuż ściany od korytarza/klatki (od ścianki działowej): węgarek 0,01, drzwi 0,70 (do 0,71), ściana do 1,13, wcięcie na szafę 1,79 (do 2,92), szacht ok. 1,33 × 0,67 wystający w pokój (ściana od klatki 3,03) | 15,65 − 0,89 = 14,76 m² |
| **Razem** | | **ok. 42,4 m²** (42,41 wg pomiarów; wg księgi wieczystej 42,00 m²) |

## Drzwi (szerokość)
Wejściowe 0,80 · kuchnia 0,80 · łazienka 0,60 · pokój 1 0,80 · salon (pokój 2) 0,70.

Położenie i otwieranie: drzwi salonu 0,10 od drzwi wejściowych, potem ścianka 0,20, potem drzwi pokoju 1 – oba skrzydła otwierają się do pokoi na ściankę działową między nimi. Łazienka – do środka, na ścianę od klatki schodowej. Kuchnia – na korytarz, przy końcu korytarza. Na końcu korytarza wnęka z szafą 0,80 × ok. 0,30 w ścianie końcowej (na szkicu wyśrodkowana) – poza 4,25 korytarza.

## Okna
| Gdzie | Szerokość | Wysokość okna | Parapet od podłogi | Uwagi |
|---|---|---|---|---|
| Pokój 1 | na całą szerokość ściany (3,52) | – | 0,91 | |
| Pokój 2 (salon) | na całą szerokość ściany (4,24) | – | 0,91 | |
| Kuchnia | 2,00 | 1,15 (prawdopodobnie) | 0,93 | patrząc z kuchni: 0,50 od lewej ściany, 0,36 od prawej (od łazienki); 0,08 różnicy to ościeża |
| Łazienka | ok. 0,80 (zdjęcie; podano 1,90; 0,10 + 0,80 + 0,57 = 1,47) | 1,15 | ok. 0,90 (wanna) | od lewej ściany 0,10, od prawej 0,57 |

## Ustalone (02.12.2026)
- Układ od wejścia: po lewej salon, potem pokój 1; po prawej łazienka, potem kuchnia.
- Łazienka rozszerza się w stronę kuchni/okna; zwężenie przy drzwiach to szacht.
- Szafa w salonie przy ścianie od klatki; za nią prawdopodobnie szacht (do sprawdzenia na miejscu).
- Okno w łazience ok. 0,80.

## Uzupełnienia (02.12.2026)
- Ściany działowe ok. 0,10 m.
- Wysokość mieszkania 2,42 m, przy samym oknie 2,16 m (podane ogólnie dla mieszkania).
- Salon zaczyna się 3,42 m przed licem drzwi wejściowych (wyliczone z odcinków ściany salonu: drzwi salonu 0,10 od wejścia, ściana z drzwiami kończy się 1,13 od ścianki działowej → ściana wejściowa ok. 0,32; wcześniej podawano ok. 3,30).
- Ściany okienne lewej i prawej elewacji są w jednej linii; salon (3,70) jest o 0,18 m głębszy od pokoju 1 (3,52) – uskok po stronie klatki (orientacyjnie).
- Szkic planu: `plan/plan-mieszkania-szkic.jpg` (generator `plan/generuj_plan.py`).

## Wymiary skorygowane do 42,00 m² (k = 0,99521)
Pomiary taśmą (wyżej, bez zmian) dają 42,41 m². Aby plan zgadzał się z 42,00 m² z ogłoszenia:
wszystkie wymiary wnętrz × k = √(42,00 / 42,4055) = 0,99521, zaokrąglenie do 0,01 m, potem ręcznie:
długość salonu (cofnięcie) +0,01 i szacht w salonie −0,01 (wymiary najmniej pewne). Drzwi, okna, parapety i odcinek
ściany z drzwiami salonu (1,13) bez zmian. Generator planu sprawdza to wyliczenie asercjami (`plan/generuj_plan.py`).

| Wymiar | Pomiar | Po korekcie | Zmiana |
|---|---|---|---|
| Korytarz szer. × dł. | 1,32 × 4,25 | 1,31 × 4,23 | −1 / −2 cm |
| Salon do okna × wzdłuż korytarza | 3,70 × 4,23 | 3,68 × 4,22 | −2 / −1 cm (k: 4,21, +0,01) |
| Szacht w salonie | 1,33 × 0,67 | 1,31 × 0,67 | −2 / 0 cm (k: 1,32, −0,01) |
| Szafa w salonie (wcięcie) | 1,79 | 1,78 | −1 cm |
| Ściana salonu od klatki | 3,03 | 3,01 | −2 cm |
| Pokój 1 do okna × wzdłuż korytarza | 3,52 × 3,51 | 3,50 × 3,49 | −2 / −2 cm |
| Łazienka część wąska | 1,11 × 1,04 | 1,10 × 1,04 | −1 / 0 cm |
| Łazienka część szeroka | 1,20 × 1,47 | 1,19 × 1,46 | −1 / −1 cm |
| Kuchnia do okna × szer. | 2,30 × 2,94 | 2,29 × 2,93 | −1 / −1 cm |
| Cofnięcie salonu od lica drzwi wejściowych | 3,42 | 3,41 | −1 cm |

| Pomieszczenie | Wyliczenie po korekcie | m² |
|---|---|---|
| Korytarz | 1,31 × 4,23 | 5,54 |
| Salon | 3,68 × 4,22 − 1,31 × 0,67 | 14,65 |
| Pokój 1 | 3,50 × 3,49 | 12,22 |
| Łazienka | 1,10 × 1,04 + 1,19 × 1,46 | 2,88 |
| Kuchnia | 2,29 × 2,93 | 6,71 |
| **Razem** | (dokładnie 41,9993) | **42,00** |
