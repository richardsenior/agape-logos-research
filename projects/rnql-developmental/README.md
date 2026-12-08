# RNQL Developmental - uczenie działania w kontekście

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

RNQL Developmental bada, jak rozpoznawać działania na podstawie śladów ruchu i zmian stanu. Szczególne znaczenie ma kontekst: podobnie wyglądająca relacja może prowadzić do innych skutków zależnie od miejsca rozpoczęcia lub wcześniejszych działań. Projekt obejmuje dwie gałęzie eksperymentów: rozpoznawanie gestów w syntetycznym świecie o 625 stanach oraz budowanie częściowego atlasu, w którym nie zawsze istnieje jeden wspólny punkt odniesienia. Pozwala to pytać, kiedy potrzebna jest dodatkowa informacja o stanie.

Pełne powtórzenie zapisanego eksperymentu wersji 0.9 odtworzyło cały obiekt wynikowy: 71 przejść, 142 stany końcowe i sześć przypadków braku wspólnego centrum. To potwierdzenie odtwarzalności konkretnego świata i protokołu. Metoda pracuje jednak w ustalonej rodzinie konstrukcji: dopuszczalne pierwotne okresy ograniczono do 3, 4 i 5, a schemat rozdzielania relacji jest z góry określony. Wyniki dotyczą więc rozpoznawania struktury w przygotowanej klasie modeli.

Wartość projektu polega na sprawdzaniu, czy uwzględnienie kontekstu zmienia przewidywanie skutków działania i pozwala poprawnie rozdzielić pozornie identyczne przypadki. Transfer do rzeczywistych danych pomiarowych pozostaje otwarty. Przygotowany zapis dźwiękowy pochodzi z modelu; potwierdzenie metody na niezależnych pomiarach wymaga osobnego eksperymentu. Kolejne badania powinny wprowadzić generator o innych okresach i geometrii, porównanie z klasycznym modelem stanowym oraz testy nowych przyszłych przebiegów. Dzięki temu można ocenić, czy dodatkowa struktura służy przewidywaniu, czy przede wszystkim odtwarza założenia konstrukcji.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Dwie zachowane wersje

- 0.8 MOTOR TRACE: gesty wyprowadzane ze śladu ruchu, syntetyczny świat nieprzemienny o 625 stanach.
- 0.9 LOCAL ZERO FIBER: częściowy atlas, brak wspólnego punktu spoczynku i rozszczepienie tej samej relacji według skutku kontekstowego.

To oddzielna gałąź od językowego RNQL 0.3. Wyniki tych wersji nie są dowodem poprawy naturalnej semantyki zdań.

## Co odtworzono teraz

Pełny zamrożony witness 0.9 został ponownie wykonany podczas pakowania. Cały obiekt wynikowy JSON jest identyczny z `source/v009/reports/results.json`: 71/71 przejść, 142/142 stanów końcowych, 8/8 wariantów i 6/6 brakujących centrów. Status syntetyczny PASS, status rzeczywistego sygnału BLOCK.

To reprodukcja tego samego świata/protokołu, nie nowy zewnętrzny test. Domyślny krótki przebieg sprawdza importy, skończony algebraiczny świadek 625 stanów i rachunek okresów 3/12. Nie wykonuje pełnej indukcji; służy kontroli uruchamialności.

## Granica klasy modelu

W 0.9 wybór pierwotnych okresów jest ograniczony do (3,4,5), rozszczepiana jest dokładnie jedna relacja, a ślad ma osiem kierunków. W 0.8 rozpoznawana jest konkretna rodzina dwóch par odwrotnych generatorów rzędu 5 i relacji komutatorowych. To identyfikacja w ustalonej rodzinie, nie dowód samodzielnego odkrywania dowolnej algebry.

W 0.9 MIT-BIH ma zero próbek; wykonany WAV jest projektową sonifikacją, bez niezależnej prawdy o stanie i działaniu. Nie ma twierdzenia klinicznego ani potwierdzonego transferu na mierzony sygnał.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

## Pełne świadki syntetyczne

```bash
python reproduce.py --full --version 0.9
python reproduce.py --full --version 0.8
```

Pełna 0.9 może trwać kilka minut. Wyniki trafiają do `runs/witness_v009.json` lub `runs/witness_v008.json`. Bieg 0.9 porównano z archiwum; pełnej 0.8 nie powtarzano w tej kontroli wydania. Źródła i historyczne wyniki 0.8 są kompletne.

## Najbliższy krok

Nowy generator spoza wpisanego profilu rzędów i geometrii; porównanie z klasycznym modelem stanowym; kontrola, czy wymagany dodatkowy stan rzeczywiście poprawia przewidywanie niewidzianych przyszłości.

## Licencja

Zachowano oryginalne LICENSE (MIT) i THIRD_PARTY_NOTICES osobno dla obu wersji.
