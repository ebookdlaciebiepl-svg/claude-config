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
- `muzyka/` – lista utworów: `LISTA-UTWOROW.md` (jest).
- `muzyka/biblioteka/` – biblioteka muzyki marki, pliki MP3 (jest).
- `scenariusze/` – scenariusze rolek.
- `zdjecia/` – zdjęcia referencyjne i wzorcowe ujęcia.
- `analizy/` – analizy rynku i konkurencji (jest): `2026-11-analiza-konkurencji-wroclaw.md`.

## Identyfikacja wizualna

### Kolory

- Paleta czarno-żółta: ciemne tło, żółte akcenty.
- Czerń (tło): `#140C0C` (ciepła, lekko brązowa czerń); tło plików logo i pasków: `#0A0A0C`.
- Żółty (akcent marki): `#FFCD00` – napisy, wyróżnienia, linie, ramki, logo z domkiem.
- Złoto `#CEA852` (oraz gradient `#AE8936`–`#F6DB8D`) to dawny kolor akcentu – nie stosuj go w nowych materiałach.
- Wzory koloru: `assets/wzory/post-wzor-styl-1.jpg` i `assets/wzory/rolka-okladka-wzor-styl-1.jpg`.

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
- Logo i plakietki Metrohouse (żółty `#FFCC00`) zostają bez zmian; marka „Nieruchomości bez stresu” używa żółtego `#FFCD00` jako własnego akcentu.
- Logo Metrohouse nie modyfikuj (kolory, proporcje, układ bez zmian).

### Czcionki

Pliki w `assets/fonty/` (licencja OFL):

- Nagłówki, ceny, telefon: Montserrat ExtraBold/Black – `montserrat-800.ttf`, `montserrat-900.ttf`.
- Hasła, tytuły i dolny pasek: Barlow Condensed Black Italic (wąski, gruby, pochylony) – `barlow-condensed-900-italic.ttf`.
- Tekst i napisy: Montserrat – `montserrat-500.ttf`, `montserrat-700.ttf`.
- Używaj tych krojów zawsze, bez wyjątków.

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
- Napisy zawsze, w spójnym stylu: kolory marki (jasny tekst na ciemnym tle, żółte wyróżnienia), czcionka marki.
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
- **Dolny pasek:** żółta linia, „Maciej Styczek · METROHOUSE Wrocław”, „572 518 617” – **bez logo**.
- **Plansza końcowa:** logo poziome, portret (`assets/portret/maciej-styczek.jpg`), kod QR do WhatsApp, telefon, plakietka Metrohouse z gwiazdkami, adres www.
- **Etykieta kategorii** (np. „RYNEK WTÓRNY”) wysoko, tuż przy górnym pasku.
- **Kod QR do WhatsApp** na planszy końcowej każdej rolki: `assets/qr/whatsapp-572518617.png` (link https://wa.me/48572518617), z podpisem „Napisz na WhatsApp”.
- Wyjątek: rolki, w których użytkownik wprost prosi o brak imienia i nazwiska (np. oferta własnego mieszkania), mają dolny pasek bez imienia i nazwiska.

## Muzyka

- Każda rolka ma muzykę (standard); nie publikujemy rolek bez muzyki.
- Styl: elegancki, pianino / chill.
- Źródło: biblioteka marki `muzyka/biblioteka/` (lista: `muzyka/LISTA-UTWOROW.md`) lub Epidemic Sound.
- Utwory instrumentalne – do rolek ofertowych z napisami; wokalne – tylko do rolek wizerunkowych z małą ilością tekstu.
- Miks: fade-in 0,5 s, fade-out na końcu; ok. −16 LUFS bez lektora, z lektorem wyraźnie pod głosem.
- Każde użycie utworu wpisuj do `muzyka/LISTA-UTWOROW.md` (rolka, fragment).

## Lektor

- Domyślny lektor rolek: Google Cloud Text-to-Speech, głos `pl-PL-Chirp3-HD-Algieba` (męski, spokojny), wybrany przez użytkownika 21.12.2026. Używaj go we wszystkich nowych rolkach z lektorem, chyba że użytkownik poprosi o inny. Głosy lektora: Algieba (męski) i Aoede (kobiecy, `pl-PL-Chirp3-HD-Aoede`) – na zmianę, jeden głos na całą rolkę.
- Klucz: w ustawieniach środowiska (network secret dla `texttospeech.googleapis.com`, nagłówek `X-Goog-Api-Key`), dodawany automatycznie. Nigdy nie wpisuj klucza do repo, skryptów ani na czat.
- Tekst lektora: liczby, metraż i adresy zapisuj słownie (np. „siedemdziesiąt przecinek dwa metra kwadratowego”); ton formalny, „Państwo”; przy wizualizacjach zawsze zdanie, że to propozycje aranżacji.
- Miks: muzyka ok. 12–13 dB pod głosem i wraca w pauzach; całość ok. −16 LUFS, true peak ≤ −1 dBTP.
- W opisach rolek z lektorem dopisuj „Głos lektora jest syntetyczny.”
- Pliki audio lektora trzymaj poza repo (scratchpad), commituj tylko gotowe rolki.
- Rolki Ostródy 10–12 nagrano ponownie 21.12.2026: nr 10 i 12 – Algieba, nr 11 – Aoede (kobiecy); kolejne rolki z lektorem na zmianę: jedna z głosem męskim (Algieba), następna z kobiecym (Aoede).
- Wersje językowe rolek (zgoda użytkownika 21.12.2026): polski, angielski, koreański, ukraiński – te same głosy Algieba/Aoede w danym języku. Wyjątek od czcionek: ukraiński – hasła Montserratem (Barlow nie ma cyrylicy); koreański – Noto Sans KR (OFL).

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
- [x] Czcionka nagłówków: Montserrat ExtraBold/Black; hasła: Barlow Condensed Black Italic.
- [x] Czcionka tekstu i napisów: Montserrat (500/700).
- [x] Pliki logo w `assets/logo/` i baner kontaktowy w `assets/baner/`.
- [ ] Katalogi z sekcji „Struktura katalogów” (`assets/fonty/`, `assets/szablony-canva/`, `muzyka/`, `scenariusze/`, `zdjecia/`).
