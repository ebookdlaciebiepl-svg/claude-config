# CLAUDE.md

Przewodnik marki Nieruchomości bez stresu dla Claude Code: zasady tworzenia rolek, muzyki, zdjęć i grafik w spójnym stylu.

## Opis projektu

- Nieruchomości bez stresu to marka w mediach społecznościowych z branży nieruchomości (Wrocław, województwo dolnośląskie).
- Segment: rynek średni, czyli mieszkania i domy dla rodzin.
- Odbiorcy: rodziny szukające mieszkania lub domu; zwracamy się do nich per „Państwo”.
- To repozytorium nie zawiera kodu. Przechowuje konfigurację i zasoby marki.
- Cel repo: spójność wszystkich treści (rolki, muzyka, zdjęcia, logo), niezależnie od tego, kto i kiedy je przygotowuje.

## Stos technologiczny (narzędzia)

- **Canva** – grafiki, okładki rolek, szablony (plansza końcowa, karty z danymi oferty).
- **CapCut** – montaż rolek, napisy, filtr/preset kolorystyczny, miks muzyki z lektorem.
- **Epidemic Sound** – jedyne źródło muzyki (licencjonowanej).
- **Telefon** – zdjęcia i nagrania nieruchomości.
- Platformy publikacji: Instagram, TikTok, Facebook (rolki pionowe 9:16).

## Struktura katalogów

Układ planowany; katalogi będą tworzone w miarę dodawania zasobów.

- `assets/logo/` – pliki logo (jest): `logo-jasne-tlo.webp`, `logo-ciemne-tlo.webp`, `logo-domek-ikona.png` (ikona z domkiem i gwiazdkami), `logo-domek-poziome.png` (logo poziome z domkiem).
- `assets/baner/` – baner kontaktowy (jest): `baner-kontakt.webp`, `baner-kontakt-maly.png`, `baner-profil-wycena.jpg` (baner profilowy – źródło plakietki), `metrohouse-gwiazdki.png` (plakietka Metrohouse z gwiazdkami).
- `assets/portret/` – portret (jest): `maciej-styczek.jpg` (w okrągłej złotej ramce).
- `assets/qr/` – kody QR (jest): `whatsapp-572518617.png` (WhatsApp, https://wa.me/48572518617).
- `assets/wzory/` – wzory stylu (jest): `rolka-wzor-styl-1.mp4` (standard rolek – styl 1), `rolka-okladka-wzor-styl-1.jpg` (okładka rolki – wzór pasków), `post-wzor-styl-1.jpg` (post – wzór górnego paska).
- `assets/flagi/` – flagi górnego paska (jest): `pl.png`, `uk.png`, `ua.png`, `kr.png`, `it.png`, `cn.png`.
- `assets/fonty/` – czcionki marki.
- `assets/szablony-canva/` – linki do szablonów w Canva.
- `muzyka/` – lista wybranych utworów z Epidemic Sound.
- `scenariusze/` – scenariusze rolek.
- `zdjecia/` – zdjęcia referencyjne i wzorcowe ujęcia.
- `analizy/` – analizy rynku i konkurencji (jest): `2026-11-analiza-konkurencji-wroclaw.md`.

## Identyfikacja wizualna

### Kolory

- Paleta czarno-złota: ciemne tło, złote akcenty.
- Czerń (tło): `#140C0C` (ciepła, lekko brązowa czerń pierścienia logo).
- Złoto (akcenty, wyróżnienia): `#CEA852` (napisy i obwódka „sznur” w logo).
- Złoto jasne / gradient (napisy na banerze): średnio `#DEB654`, gradient od `#AE8936` (ciemny) do `#F6DB8D` (jasny).
- Uwaga: kody HEX zostały odczytane programowo z plików logo i banera (`assets/`). Mogą zostać doprecyzowane na podstawie oryginałów z Canva; w razie rozbieżności pierwszeństwo mają wartości z Canva.

### Logo

- Nowe logo marki:
  - `assets/logo/logo-domek-ikona.png` – ikona: domek w kwadracie z podwójną ramką i 5 gwiazdkami.
  - `assets/logo/logo-domek-poziome.png` – logo poziome: ikona + NIERUCHOMOŚCI / BEZ STRESU / MACIEJ STYCZEK · METROHOUSE WROCŁAW.
- Ikona zawsze w lewym rogu górnego paska rolki i posta; logo poziome na planszy końcowej.
- Okrągłe logo z wazonem (`logo-jasne-tlo.webp`, `logo-ciemne-tlo.webp`) to stare logo – nie używaj go w nowych materiałach.
- Nie rozciągaj i nie zniekształcaj logo (zachowuj proporcje).
- Nie zmieniaj kolorów logo i nie nakładaj na nie efektów.

### Baner kontaktowy i współpraca z Metrohouse

- Pliki w `assets/baner/`: `baner-kontakt.webp` (wersja duża), `baner-kontakt-maly.png` (wersja mała).
- Dane kontaktowe (zawsze dokładnie w tej formie):
  - Maciej Styczek, METROHOUSE Wrocław
  - tel. 572 518 617
  - mstyczek@metrohouse.pl
- Baner nie jest już planszą końcową rolek: planszę końcową tworzą logo poziome, portret, kod QR do WhatsApp i kontakt (patrz „Standard rolek – styl 1”). Dane kontaktowe z banera obowiązują nadal.
- Żółty `#FFCC00` to kolor marki Metrohouse – używaj go tylko w obrębie logo/bloku Metrohouse, nie jako koloru marki „Nieruchomości bez stresu”.
- Logo Metrohouse nie modyfikuj (kolory, proporcje, układ bez zmian).

### Czcionki

- Nagłówki: szeryfowa, wersaliki jak w logo – nazwa do potwierdzenia.
- Tekst i napisy: bezszeryfowa geometryczna jak na banerze (wygląda na Montserrat – do potwierdzenia).
- Zalecenie: wybierz jedną elegancką czcionkę szeryfową (nagłówki) i jedną czystą bezszeryfową (tekst, napisy), a następnie używaj ich zawsze, bez wyjątków.

## Strona internetowa

- Adres główny: https://nieruchomosci-bez-stresu.org (hosting Netlify). Zawiera kalkulator (https://nieruchomosci-bez-stresu.org/kalkulator/) i poradnik.
- https://nieruchomoscibezstresu.netlify.app to ta sama strona (domyślna subdomena Netlify serwisu .org), a nie osobna wizytówka.
- Zawartość: informacje o marce, sekcje „O nas” i „Co zyskują Państwo”, kontakt z przyciskami telefonu i e-maila (dane z sekcji „Baner kontaktowy”).
- Polityka prywatności: https://nieruchomosci-bez-stresu.org/polityka-prywatnosci/ (administrator danych: Quality&Print sp. z o.o.).
- W materiałach (opisy profili na Instagramie, TikToku i Facebooku, CTA rolek, grafiki) używaj wyłącznie adresu https://www.nieruchomosci-bez-stresu.org.
- Do czasu przeniesienia domeny (styczeń 2027) w materiałach używaj adresu z www: https://www.nieruchomosci-bez-stresu.org – adres bez www pokazuje jeszcze starą wersję strony.
- Facebook marki (link do udostępniania): https://www.facebook.com/share/19zJCiRUDr/

## Rolki

- Format: pionowy 9:16.
- Bez twarzy: narracja lektora lub same napisy.
- Napisy zawsze, w spójnym stylu: kolory marki (jasny tekst na ciemnym tle, złote wyróżnienia), czcionka marki.
- Ton: formalny i profesjonalny, zwracamy się do widzów per „Państwo”.
- Stała struktura rolki:
  1. Hook w pierwszych sekundach.
  2. Prezentacja nieruchomości.
  3. Kluczowe dane: metraż, liczba pokoi, lokalizacja, cena.
  4. CTA (wezwanie do działania, np. kontakt lub wiadomość).
  5. Plansza końcowa: logo poziome + portret + kod QR do WhatsApp + kontakt.
- Scenariusze rolek zapisuj w katalogu `scenariusze/` według tej struktury.

### Standard rolek – styl 1 (obowiązkowy, ujednolicony)

Wzór: `assets/wzory/rolka-wzor-styl-1.mp4` (rolka „Black Friday – świadectwo GRATIS”). Wszystkie rolki mają te elementy tak samo jak we wzorze:

- **Górny pasek** jak we wzorach `assets/wzory/rolka-okladka-wzor-styl-1.jpg` i `assets/wzory/post-wzor-styl-1.jpg` (ok. 0–210 px): czarny, po lewej ikona domku (`assets/logo/logo-domek-ikona.png`), 6 flag (`assets/flagi/`), po prawej plakietka Metrohouse z 5 gwiazdkami (`assets/baner/metrohouse-gwiazdki.png`). Ten sam pasek obowiązuje w postach.
- **Pojawiające się flagi:** z każdym nowym zdjęciem / ujęciem dochodzi jedna flaga, w kolejności 🇵🇱 PL → 🇬🇧 UK → 🇺🇦 UA → 🇰🇷 KR → 🇮🇹 IT → 🇨🇳 CN; po pokazaniu wszystkich zostają do końca rolki. Na okładce – pełny zestaw.
- **Gwiazdki / śnieg:** drobne białe punkty spadające powoli na całym kadrze (pod napisami, żeby nie pogarszały czytelności).
- **Dolny pasek:** złota linia, „Maciej Styczek · METROHOUSE Wrocław”, „572 518 617” – **bez logo**.
- **Plansza końcowa:** logo poziome, portret (`assets/portret/maciej-styczek.jpg`), kod QR do WhatsApp, telefon, plakietka Metrohouse z gwiazdkami, adres www.
- **Etykieta kategorii** (np. „RYNEK WTÓRNY”) wysoko, tuż przy górnym pasku.
- **Kod QR do WhatsApp** na planszy końcowej każdej rolki: `assets/qr/whatsapp-572518617.png` (link https://wa.me/48572518617), z podpisem „Napisz na WhatsApp”.
- Wyjątek: rolki, w których użytkownik wprost prosi o brak imienia i nazwiska (np. oferta własnego mieszkania), mają dolny pasek bez imienia i nazwiska.

## Muzyka

- Styl: elegancki, pianino / chill.
- Źródło: wyłącznie Epidemic Sound (muzyka licencjonowana). Żadnych innych źródeł.
- Głośność: spokojna, wyraźnie pod lektorem; głos musi być dobrze słyszalny.
- Prowadź listę używanych utworów w `muzyka/` (tytuł, wykonawca, w której rolce użyty), aby zachować spójne brzmienie.

## Zdjęcia i nagrania

- Sprzęt: telefon.
- Kadr wypoziomowany (proste linie ścian, drzwi, okien).
- Naturalne światło; nagrywaj w dzień, z odsłoniętymi oknami.
- Porządek we wnętrzach przed nagraniem (usuń zbędne przedmioty).
- Ten sam filtr/preset w CapCut i Canva dla wszystkich materiałów.
- Spójna kolorystyka: ciepła, nieprzesycona.
- Do rolek nagrywaj ujęcia pionowe.

## Zasady i konwencje

- Wszystkie treści i komentarze pisz po polsku.
- Każdą treść przed publikacją sprawdzaj z tym przewodnikiem.
- Dane ofert (cena, metraż i inne parametry) zawsze zgodne z ofertą; nie zaokrąglaj i nie zgaduj.
- Nie commituj sekretów (haseł, kluczy API).

## Praca z subagentami

- Nigdy nie wykonuj pracy samodzielnie – każde zadanie zlecaj subagentom (narzędzie Agent).
- Nie używaj domyślnie modelu Fable; wybieraj model odpowiedni do zadania.
- Do powtarzalnych, rutynowych zadań używaj modelu Opus 5.5 (`model: "opus"`).

## Do uzupełnienia

- [x] Nazwa marki: Nieruchomości bez stresu.
- [x] Miasto: Wrocław, województwo dolnośląskie.
- [x] Kod koloru czerni: `#140C0C` (odczytany z logo; ewentualnie doprecyzować z Canva).
- [x] Kod koloru złota: `#CEA852` (odczytany z logo; ewentualnie doprecyzować z Canva).
- [ ] Potwierdzić czcionkę nagłówków (szeryfowa, wersaliki jak w logo).
- [ ] Potwierdzić czcionkę tekstu i napisów (bezszeryfowa geometryczna, prawdopodobnie Montserrat).
- [x] Pliki logo w `assets/logo/` i baner kontaktowy w `assets/baner/`.
- [ ] Katalogi z sekcji „Struktura katalogów” (`assets/fonty/`, `assets/szablony-canva/`, `muzyka/`, `scenariusze/`, `zdjecia/`).
