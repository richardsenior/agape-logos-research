# Hysteretic Law Decoder — przewidywanie układów z pamięcią

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Hysteretic Law Decoder bada układy, których odpowiedź zależy od aktualnego wejścia oraz przebytej drogi. Przy tej samej wartości wymuszenia mogą one zachowywać się inaczej, ponieważ zachowują ślad wcześniejszych zmian. Celem projektu jest wykorzystanie tej historii do prognozowania dalszego przebiegu. Model rozdziela dyskretną trasę zmian, ciągły stan oraz wyuczone wagi. Poszczególne składniki można niezależnie wyłączać, aby sprawdzić ich rzeczywisty udział w trafności przewidywań.

Badania objęły pięć syntetycznych światów, z osobnym uczeniem dla każdego z nich i łącznie 60 prognozami. Powtórny audyt odtworzył wyniki oraz poprawił porównanie z wariantem pozbawionym historii. Po tej korekcie pełny model nadal uzyskiwał lepszy wynik w 52 przypadkach, choć jego przewaga była mniejsza niż w pierwotnym porównaniu. Eksperymenty pokazują użyteczność pamięci w tej klasie zadań i pozwalają oddzielić wpływ całego modelu od wkładu poszczególnych mechanizmów.

Prognozy zakładają znajomość przyszłego wymuszenia: model przewiduje odpowiedź układu na zadane działanie. Obecne wyniki dotyczą danych sztucznych oraz obiektów, na których model wcześniej się uczył. Projekt jest prototypem identyfikacji dynamiki, z możliwym kierunkiem zastosowań w analizie sygnałów i sterowaniu. Następny etap to test według wcześniej ustalonej procedury na nowym obiekcie pomiarowym oraz nowych wymuszeniach. Porównanie z silnymi metodami odniesienia przy jednakowym budżecie danych pozwoli określić, kiedy dodatkowa reprezentacja historii przynosi praktyczną korzyść.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Odtworzono 60 prognoz syntetycznych; pełny model nadal wygrywa po korekcie słabego baseline.
- Jawna separacja dyskretnej trasy od ciągłego stanu i wag.

### Granice

- Uczenie osobno na każdym z pięciu światów; nie transfer zero-shot.
- Źródłowy baseline bez historii pomija wyraz wolny. Audyt go koryguje bez zmiany wag.
- Wpływ samego DNA jest mały: około 0,35% względem ablacji.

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

Zamrożony test na nowym wymuszeniu i obiekcie, z poprawnym baseline i takim samym budżetem danych.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [v09b](https://drive.google.com/file/d/1Yytem41uMDNHrN7E6EvaN9KqLkHyYJvV/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
