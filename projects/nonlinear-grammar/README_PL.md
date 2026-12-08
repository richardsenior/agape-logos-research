# Gramatyka nieliniowa - odkrywanie i składanie reguł

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Projekt bada, jak z przykładów zmian stanu odtworzyć prostą regułę matematyczną, a następnie włączyć ją do większej biblioteki przekształceń. Punktem wyjścia są niewielkie, rzadkie wielomiany o współczynnikach wymiernych. Reguła zmienia jedną współrzędną na podstawie pozostałych, dzięki czemu można analizować zarówno jej wykonanie, jak i odwrócenie. Rejestr przechowuje pochodzenie reguł oraz sposoby ich składania. Towarzyszący moduł sprawdza, czy lokalne opisy zgadzają się tam, gdzie obejmują te same zdarzenia.

W teście kontrolnym ze współczynnikiem 3/7 system odtworzył właściwy argument, stopień wielomianu i sposób działania reguły. Na 12 punktach niewykorzystanych przy wyborze rozwiązania uzyskał 12 poprawnych przewidywań oraz 12 poprawnych odwróceń. Dodatkowe przykłady pokazały, że złożenie lokalnych widoków wymaga kontroli ich zgodności, nakładania i brakujących informacji. Takie eksperymenty pozwalają badać, kiedy mała kolekcja zasad wystarcza do opisu bogatszej struktury.

Projekt pozostaje prototypem z jawnie opisanym błędem składania funkcji: kontrola podstawień ujawniła sześć niepowodzeń w 18 przypadkach. Ponadto uznanie reguły za nową oznacza jedynie, że nie znaleziono jej wyjaśnienia w dostępnej bibliotece i przy danym budżecie poszukiwań. Kolejne etapy obejmują naprawę składania, testy odporności na szum oraz sprawdzanie lokalnych modeli na nowych obszarach. Wartością naukową jest tu możliwość badania samego procesu budowania języka przekształceń, wraz z jego ograniczeniami.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Cel i wersje

Snapshot 25L zawiera syntezę reguł i wcześniejszy rdzeń 25K sklejenia lokalnych dekoderów. Wszystkie 26 plików mrk_core z 25K porównano z 25L: są bajtowo identyczne. Nie umieszczamy dwóch kopii tego samego kodu.

Reguła ma postać `x_t <- x_t + f(x_S)`, przy `t` poza zbiorem argumentów. Język jest ograniczony do małych, rzadkich wielomianów wymiernych. Rejestr przechowuje reguły, ich pochodzenie i złożenia.

## Wynik dodatni

Nowy współczynnik 3/7, nowa próbka, 8 par treningowych, 2 walidacyjne i 12 nietkniętych punktów testowych. Poprawnie rozpoznano oś, argument, stopień, współczynnik i slot. Wynik 12/12 predykcji i 12/12 odwróceń potwierdzono z tego katalogu.

## Znane błędy i ograniczenia

**Błąd składania pierwszego argumentu funkcji dwuargumentowej pozostawiono jawny.** Dla `f(x,y)=xy/3`, `f ∘_1 id` powinno równać się `f`, lecz kod daje `x²/3`. Nowe kontrole znajdują 6 błędów na 18 podstawień. Zakończenie audytu kodem 0 oznacza, że odtworzono oczekiwane wyniki i znany błąd; nie certyfikuje wszystkich aksjomatów operadu.

Poszukiwanie złożenia ma ograniczony budżet. `PRIMITIVE_BORN` oznacza brak znalezionego wyjaśnienia w tym budżecie, a nie dowód absolutnej niewyrażalności. Parametr `holdout_pairs` jest używany do wyboru kandydata i pełni rolę walidacji; 12 nowych punktów audytu pozostaje poza wyborem.

Lokalne/globalne: zobacz `LOCAL_GLOBAL_PL.md`. Świeża kontrola 25K obejmuje 13/13 bramek sklejenia i cztery przykłady pokazujące ograniczenia zwykłej sumy lokalnych widoków. To skończone pokrycie 20 zdarzeń, z celowo przygotowanymi nakładaniami, nie dowód dla dowolnej ciągłej dziedziny.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

```bash
python independent_local_global.py
python reproduce.py --full
```

Pierwsza komenda wykonuje kontrolę sklejenia; druga, opcjonalna, tworzy kopię źródeł i uruchamia oryginalne RUN_GATE oraz RUN_TESTS. Oryginalny pozytywny wynik testów nie usuwa nowego kontrprzykładu składania.

## Najbliższy krok

Naprawić indeksowanie wszystkich slotów złożenia w nowej wersji, oddzielić wybór od testu i zbadać szum oraz nakładania niewymuszone przez generator. Dokładne zgodności na kilku punktach nie ustanawiają zgodności na całym obszarze.

## Licencja

Zachowano oryginalny `source/v025l/LICENSE_CODE_MIT.txt`. Oryginalne źródła nie zostały zmodyfikowane.
