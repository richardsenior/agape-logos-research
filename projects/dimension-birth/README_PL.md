# Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Dimension Birth Atlas bada, ile niezależnych rytmów naprawdę kryje się w obserwowanym sygnale. Wiele widocznych częstotliwości może pochodzić z jednego procesu: być jego harmonicznymi, czyli wielokrotnościami podstawowego rytmu. Projekt szuka sposobu odróżnienia takiej sytuacji od obecności dodatkowej, niezależnej fazy. Nazwa „narodziny wymiaru” oznacza tutaj rozszerzenie opisu potrzebnego do wyjaśnienia danych. Jest to pytanie o budowę modelu, istotne wszędzie tam, gdzie z jednego przebiegu trzeba odtworzyć ukryte składowe.

Metoda analizuje to, czego dotychczasowy opis nie potrafi wyjaśnić, sprawdza zgodność lokalnych reprezentacji oraz ocenia wynik na odłożonej części sygnału. Uwzględnia też zależności między częstotliwościami. W ponownie wykonanych eksperymentach syntetycznych poprawnie zachowała jeden wymiar dla wspólnych harmonicznych i rozpoznała dwa wymiary dla pary niezależnych rytmów quasiokresowych. Pakiet zawiera również kontrole matematyczne i testy programu. W sytuacjach niejednoznacznych algorytm może pozostawić wynik nierozstrzygnięty.

Wartością projektu jest jawne kryterium, kiedy dodawać modelowi nową składową, a kiedy wystarcza lepszy opis istniejącej. Dotychczasowe wyniki dotyczą ograniczonej rodziny sztucznie generowanych sygnałów. Cztery niezależne fazy zmieszane w jednym kanale pozostają trudnym przypadkiem. Kolejnym etapem są sygnały rzeczywiste, bliskie częstotliwości, szum oraz porównania ze standardowymi metodami analizy przy jednakowej długości obserwacji. Takie sprawdzenie pozwoli ocenić przydatność podejścia w praktycznych zadaniach rozpoznawania dynamiki.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Jawne kontrole kolejności, energii i transportu; abstencja dla szumu/chirpu.
- Dwa kluczowe świadki quasiokresowy i harmoniczny odtworzono w audycie.

### Granice

- Brak ustalonej przewagi nad Fourier/SSA/Koopman.
- Ograniczone światy syntetyczne; realny sygnał nie był badany.
- Cztery fazy w jednym kanale pozostają nierozstrzygnięte.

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

Bliskie częstości i zaszumione nowe sygnały, porównanie przy tym samym budżecie obserwacji.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [v045](https://drive.google.com/file/d/1JEOFZeyMUSZEDMx3U23mmPV5vNm0VyLw/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
