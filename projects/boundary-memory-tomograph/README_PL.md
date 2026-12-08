# Tomograf pamięci — odkrywanie ukrytej struktury

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Tomograf pamięci bada, ile można dowiedzieć się o wnętrzu układu, obserwując jego odpowiedzi na zewnętrzne pobudzenia. Punktem wyjścia jest sytuacja, w której dostępne są wejścia i wyjścia, natomiast połączenia wewnętrzne pozostają ukryte. Projekt analizuje odpowiedzi pojawiające się z różnym opóźnieniem oraz wyniki kontrolowanego blokowania wybranych kanałów. Na tej podstawie próbuje rozpoznać, które elementy tworzą pary i większe grupy. Rozdziela przy tym zwykłą obserwację od interwencji, która zmienia warunki działania badanego układu.

W zaprojektowanej rodzinie eksperymentów poprawnie odtworzono wszystkie 27 sprawdzanych par i grup, także po zmianie nazw portów. Jednocześnie kontrola ujawniła słabość globalnego klasyfikatora: po zmianie numeracji tych samych portów skuteczność spadła z 31/31 do 10/31. Projekt zachowuje ten kontrprzykład: ujawnia on zależność globalnego klasyfikatora od numeracji portów, przy zachowanej poprawności parowania i grupowania.

Wartość badawcza polega na sprawdzaniu granic poznawania układu z jego zachowania. Zestaw pozwala porównywać skuteczność różnych pytań eksperymentalnych i oceniać, kiedy dostępne obserwacje wystarczają do rekonstrukcji. Obecne wyniki dotyczą syntetycznej, z góry określonej hierarchii. Dalsze prace obejmują odporność na szum, nowe struktury i usunięcie zależności od oznaczeń. Tak rozwijana metoda może stać się punktem wyjścia do identyfikacji układów dynamicznych oraz analizy sieci o częściowo niedostępnym wnętrzu.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Jawny kontrakt oracle oraz rozróżnienie obserwacji i interwencji.
- Pary i makrogrupy odtwarzane 27/27 także po zmianie nazw portów.

### Granice

- Globalna klasyfikacja29J spada 31/31→10/31 po samej permutacji portów.
- Rodzina8→4→2 i konwencja orientacji są silnie zadane.
- Nie naprawiono błędu gauge w tym wydaniu; dołączono kontrprzykład.

## Uruchomienie

Wymagany Python 3.11 lub nowszy. Z katalogu tego projektu:

```bash
python -m venv .venv
# Aktywuj środowisko .venv odpowiednio dla swojego systemu.
python -m pip install -r requirements.txt
python run_checks.py
```

`run_checks.py` uruchamia opisane kontrole odtwarzalności w tym wydaniu; nie utożsamia ich z pełną kampanią źródłową. Wynik jest w `verification/latest.json`. Szczegóły w `audit/`; niezmieniony kod badawczy w `source/`.

## Dane i oryginalne wyniki

Dołączono wymagane małe dane oraz zapisane wyniki. W podkatalogach `source/` pozostają oryginalne README z historycznymi komendami i werdyktami. Audyt może je zawężać. Historyczne manifesty dotyczą oryginalnych paczek; aktualne pliki i zmiany określają `PROVENANCE.json` oraz `CHECKSUMS.sha256`. Część zbędnych kopii rodziców i cache usunięto. Nie zmieniono naukowego rdzenia.

## Następny krok

Niezmiennicze podprzestrzenie lub orientacja z danych, potem niezależny generator i silny aktywny baseline.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [v029i](https://drive.google.com/file/d/12YcIf0HNx8-tMNxd2duVsXIb89Cj493Z/view)
- [v029j](https://drive.google.com/file/d/1Ff_jwlrrLmg4IhdWOQUKxnjSWtHB9mg1/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
