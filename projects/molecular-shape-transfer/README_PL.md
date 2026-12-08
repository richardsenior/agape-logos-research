# Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Molecular Shape Transfer sprawdza, czy kształt krzywej energii oddziaływania można przenieść między parami cząsteczek po odpowiednim przeskalowaniu. Punktem odniesienia jest para cząsteczek wody. Jej krzywa zostaje znormalizowana, a następnie wykorzystana do odtworzenia przebiegu energii w innych układach. Projekt bada w ten sposób zakres wspólnej struktury różnych oddziaływań. Jest to prosty, przejrzysty eksperyment: niewielka liczba założeń pozwala dokładnie zobaczyć zarówno działanie metody, jak i przyczyny jej ograniczeń.

Model korzysta z podanej energii minimum oraz odpowiadającej mu odległości badanego układu. Na tej podstawie przewiduje pozostały kształt krzywej. Porównanie wykonano z referencyjnymi obliczeniami chemii kwantowej S66x8. Dla pięciu wybranych układów z wiązaniem wodorowym średni względny błąd bezwzględny wyniósł około 1,9%. W całej próbie 12 nowych układów wzrósł do około 14,2%, a niektóre przypadki oddziaływań dyspersyjnych dały znacznie większe odchylenia. Wyniki wskazują więc na wyraźną zależność jakości transferu od rodziny oddziaływania.

Projekt może służyć jako niewielki wzorzec porównawczy dla metod przenoszenia informacji między podobnymi układami molekularnymi. Jego zakres obejmuje przewidywanie kształtu przy znanych punktach odniesienia, co pozwala oddzielić to zadanie od obliczania całej energii od podstaw. Następnym krokiem jest badanie pełnego zestawu referencyjnego, sprawdzanie nowych rodzin cząsteczek oraz ocena pochodnych energii, związanych z siłami. Szczególnie istotne będzie porównanie metod korzystających z dokładnie takiej samej informacji wejściowej.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Mały, w pełni przejrzysty algorytm i zewnętrzne referencyjne obliczenia S66x8.
- Dobry wynik na pięciu wybranych układach wodorowych i jawne porażki dla innych rodzin.

### Granice

- E(re) i re celu są podane; nie jest to ab initio force field.
- Źródłowy status PASS jest stałym napisem, dlatego używać metryk liczbowych.
- Mały wybrany podzbiór benchmarku; brak dowodu szerokiej nowości.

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

Pełny S66x8, leave-family-out, identyczna liczba kotwic dla baseline; również siły/pochodne.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [c9](https://drive.google.com/file/d/1rbra74CvpMZTzIf63E2fHHDu2YelLXjV/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
