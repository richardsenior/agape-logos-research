# MRK-RIL - język relacji i kompilator adapterów

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

MRK-RIL bada, czy różne modele można opisywać wspólnym językiem działań, zachowując jasno określone znaczenie wykonywanych operacji. Projekt obejmuje składnię, interpreter oraz kompilator adapterów, które łączą ten język z konkretnymi układami. Podstawowe działania dotyczą kierowania przepływem, zapisywania zmian i przechodzenia między reprezentacjami. Typowanie pozwala sprawdzić, czy dana operacja pasuje do wybranego obiektu i jego dostępnych połączeń. Dzięki temu podobieństwo dwóch opisów można analizować poprzez ich wykonanie i obserwowalne skutki.

W teście kontrolnym pięciostanowego automatu poprawnie wykonano wszystkie 63 badane sekwencje działań. Kontrole sprawdzały również błędne porty, ukryte przemianowanie stanów, uszkodzenie połączeń i zachowanie odczytu po zmianie reprezentacji. Wynik pokazuje, że wspólny interpreter potrafi obsłużyć przygotowany przykład i ujawnić określone naruszenia jego struktury. Obecny test równoważności wymaga jednak identycznej liczby stanów, przez co odrzuca także niektóre automaty dające ten sam obserwowalny wynik.

Naukowa wartość projektu polega na precyzyjnym badaniu przenośności reguł między modelami. Dotychczasowe próby transferu do EEG, białek i modelu wody nie wykazały przewagi nad przyjętym prostym punktem odniesienia. Dlatego dalsze prace koncentrują się na rozdzieleniu wspólnego języka od wspólnego mechanizmu, porównywaniu uproszczonych reprezentacji automatów oraz sprawdzeniu nowego adaptera na niezależnych danych. Pakiet stanowi wykonywalne laboratorium takich porównań, z zachowanymi wynikami dodatnimi i ujemnymi.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Cel i zachowany rdzeń

Wspólny interpreter dla typowanych działań ROUTE, WRITE i RECHART. Snapshot v0.24B zawiera składnię, kompilator adapterów, runtime, klasyfikację zgodności i eksperyment transferu. Specyfikację wcześniejszej 24A zachowano w `history/v024a/`; nie powielano jej kodu i danych.

Wartość projektu polega na wykonywalnej semantyce oraz oddzieleniu wspólnego schematu od wspólnego mechanizmu. Cztery porty adaptera strumieniowego są narzucone przez jego konstrukcję, a nie odkryte jako uniwersalne prawo.

## Co działa i co sprawdzono

Nowy automat pięciostanowy: 63/63 słowa wykonane poprawnie. Kontrole obejmują odrzucenie złego portu, zachowanie odczytu po zmianie reprezentacji, ukryte przemianowanie, uszkodzenie krawędzi, izolację kalibracji od holdoutu i zakazaną kolumnę celu. Wyniki są w `results/release_validation.json` i `results/release_quick_check.json`.

Oryginalne wyniki fizycznego transferu pozostają ujemne na częściach docelowych: EEG holdout, białka i woda z wcześniejszego modelu nie wykazały dodatniego zysku nad nullem bezwładności. Ten pełny transfer nie był ponownie liczony podczas pakowania.

## Znana granica ewaluatora

`exact_blind_bisimulation` wymaga bijekcji i takiej samej liczby stanów. Jest silniejszym testem izomorfizmu, a nie ogólną bisymulacją. Dwa obserwacyjnie równoważne automaty o jednym i dwóch stanach są odrzucane; kontrola jawnie potwierdza ten limit.

## Uruchomienie

W tym katalogu, w Pythonie 3.11 lub nowszym:

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

Nowe wyniki są zapisywane w `runs/`. Katalog `source/` zachowuje bajty wybranych oryginalnych plików. Oryginalne raporty są historycznymi rezultatami; `results/release_validation.json` opisuje kontrolę tej paczki. `PROVENANCE.json` wymienia skopiowane pliki i pominięcia.

To publiczny zestaw źródeł, a nie oryginalny ZIP bit w bit. Dlatego źródłowe weryfikatory całego dawnego wydania mogą zgłaszać brak usuniętego rodzica, korpusu lub artefaktu dystrybucji. Integralność tej publikacji kontroluje manifest głównego repozytorium. Zmiany pakowania nie podnoszą statusu naukowego pierwotnych twierdzeń.

## Pełna kampania

```bash
python reproduce.py --full
```

Tworzy roboczą kopię w `runs/full_v024b/` i wykonuje oryginalne RECOMPUTE_ALL. Ten tryb może trwać dłużej i wymaga pełnych zależności, w tym pytest i Biopython. Źródłowe wyniki nie są nadpisywane.

## Dane i prawa

Publiczny EEG Eye State, pliki struktur PDB/mmCIF oraz projektowy model wody zachowano jako wejścia. Pochodzenie i licencje danych: `THIRD_PARTY_DATA.md`. Oryginalna deklaracja kodu: MIT; dokumentacja: CC BY-SA 4.0. Zachowano oryginalne pliki licencji; nie rozszerzono ich automatycznie na dane zewnętrzne.

## Najbliższy krok

Porównać minimalne ilorazy automatów zamiast wymuszać bijekcję wszystkich stanów; zaprojektować zewnętrzny test przenośności na nowym adapterze z ustalonymi obserwablami i mocnym baseline.
