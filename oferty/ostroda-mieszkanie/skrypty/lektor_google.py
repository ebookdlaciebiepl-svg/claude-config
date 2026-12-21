"""Lektor rolek: Google Cloud Text-to-Speech, głosy Chirp3-HD: A = Algieba (męski, domyślny), K = Aoede (kobiecy); jeden głos na całą rolkę.
Jedno zapytanie na wiersz „A tekst” albo „K tekst” -> KATALOG/lNN.wav (48 kHz, mono).
Użycie: python3 lektor_google.py KATALOG [JĘZYK, domyślnie pl-PL] < zdania.txt    Istniejących plików nie nadpisuje (każde zdanie generowane raz).
Klucza tu nie ma i nie może być: nagłówek X-Goog-Api-Key dodaje proxy środowiska. Nagrania zostają poza repo."""
import base64, json, os, sys, urllib.error, urllib.request

JEZ = sys.argv[2] if len(sys.argv) > 2 else 'pl-PL'   # wersje językowe: en-GB, ko-KR, uk-UA – te same głosy
GLOS = {'A': f'{JEZ}-Chirp3-HD-Algieba', 'K': f'{JEZ}-Chirp3-HD-Aoede'}
URL = 'https://texttospeech.googleapis.com/v1/text:synthesize'
kat = sys.argv[1]; os.makedirs(kat, exist_ok=True)
for i, (kto, tekst) in enumerate(x.strip().split(' ', 1) for x in sys.stdin if x.strip()):
    plik = f'{kat}/l{i:02d}.wav'
    if os.path.exists(plik): continue
    req = urllib.request.Request(URL, json.dumps({'input': {'text': tekst}, 'voice': {'languageCode': JEZ, 'name': GLOS[kto]},
                                                  'audioConfig': {'audioEncoding': 'LINEAR16', 'sampleRateHertz': 48000}}).encode(), {'Content-Type': 'application/json'})
    for proba in (1, 2):   # ponowienie tylko raz i tylko przy błędzie sieci albo 5xx; 4xx (klucz, płatności) przerywa
        try: odp = json.load(urllib.request.urlopen(req, timeout=60)); break
        except urllib.error.HTTPError as e:
            if e.code < 500 or proba == 2: sys.exit(f'STOP: HTTP {e.code} przy zdaniu {i}: {e.read()[:300]!r}')
        except urllib.error.URLError as e:
            if proba == 2: sys.exit(f'STOP: błąd sieci przy zdaniu {i}: {e}')
    open(plik, 'wb').write(base64.b64decode(odp['audioContent'])); print(plik, kto, len(tekst), 'znaków')
