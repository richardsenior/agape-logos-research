# QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

QED One-Loop jest demonstratorem numerycznym jednopętlowej poprawki do oddziaływania elektronu z fotonem. Projekt wykorzystuje standardową elektrodynamikę kwantową i algebrę Diraca, aby sprawdzić, czy wynik obliczeń pozostaje zgodny z wymaganymi relacjami matematycznymi. Jego celem jest zbudowanie przejrzystego punktu odniesienia dla dalszych eksperymentów z reprezentacją informacji. Szczególne znaczenie ma pytanie, które własności wyniku zachowują się przy zmianie opisu, a które zależą od pominięcia części danych.

W odtworzonej kontroli całkę obliczono na 38 016 punktach. Sprawdzono zgodność z tożsamością Warda, poprzeczność oraz możliwość rekonstrukcji wyniku w bazie ośmiu tensorów. Otrzymane małe błędy zgodności wskazują na spójność implementacji w zastosowanych warunkach obliczeniowych. Osobny test pokazał, jak odrzucenie jednego rodzaju informacji zmniejsza rozpoznawaną rangę z ośmiu do siedmiu. Przywrócenie tego kanału odzyskuje pełną rangę. Pozwala to badać utratę informacji wynikającą z samego sposobu obserwacji znanej struktury.

Zachowano także negatywny wynik eksperymentu łączącego warstwy modelu z zerami funkcji zeta: ich kanoniczna kolejność nie uzyskała przewagi nad porównywanymi przypisaniami. Dzięki temu pakiet dokumentuje zarówno poprawnie odtwarzane obliczenia, jak i ograniczenie dodatkowej hipotezy. Status projektu to benchmark obliczeniowy oparty na zadanej teorii fizycznej. Dalsze prace powinny obejmować niezależną implementację, wyniki analityczne oraz systematyczne badanie zbieżności i wpływu regulatorów. Taka podstawa pozwala oceniać kolejne pomysły przy zachowaniu kontroli nad dokładnością i znaczeniem uzyskanych rezultatów.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Odtwarzalne residuale Warda i jawna baza ośmiu tensorów.
- Zachowany negatywny wynik mocnej hipotezy uprzywilejowania kanonicznej kolejności zer.

### Granice

- Algebra Diraca, QED i regulatory są zadane; nie wyłoniły się z MRK.
- Spadek rangi8→7 po usunięciu kanału diagonalnego jest skutkiem projekcji.
- Nowość odkrywcza nie jest potwierdzona; status benchmarku obliczeniowego.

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

Porównanie z niezależną implementacją/analityką i kontrola regulatorów.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [v06](https://drive.google.com/file/d/1hAAQ-DG8WKgXv_v7Z3_KKm_7YGVVlfL_/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
