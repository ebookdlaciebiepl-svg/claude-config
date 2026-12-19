# Rolka przed/po + dzień/wieczór – notatki

## Pochodzenie
Schemat wzorowany na cudzej rolce ofertowej (inna marka, inne biuro). Z wzoru wzięty tylko układ scen
i rytm; wszystkie elementy obcej marki (belki, logo, zdjęcie i dane agenta, plakietka „NA SPRZEDAŻ”,
plansze z danymi oferty i kontaktem) usunięto. Danych tamtej oferty i agenta tu nie przechowujemy.

Sceny wzoru: hook-tryptyk (PRZED / DZIEŃ / WIECZÓR) → pokoje (PRZED → PO · DZIEŃ → PO · WIECZÓR,
hasło pokoju tylko w fazach PO) → plansza końcowa.

## Użycie
node build.js przyklad_rolka_dziennoc.json                    # pełny render (~2,5 min)
node build.js przyklad_rolka_dziennoc.json --preview=1.5,10,30  # podgląd klatek w work/<nazwa_json>/
Nowa rolka: skopiuj JSON, podmień hook/rooms/teksty; pokój z "noc": null dostaje syntetyczny wieczór.

## v3 (RBS)
Kadr pełny 1080×1920, bez elementów Metrohouse.
Logo: JSON "logo" (róg) i "logoEnd" (plansza końcowa). QR: JSON "qr" + "qrExpect" (build sprawdza jsQR).
Plansza końcowa: JSON "end". Złoto: gradient #FFE9A0 → #F2C94C → #E9B93A → #C9971F; czerń #140C0C, tło planszy #16181C.
Dźwięk: zero whoosh; rooms[].accent (chime2|drop|glass|ding|pluck|marimba|kalimba|vibes) i rooms[].pitch – w każdej rolce ustaw inny zestaw.
