# Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Atomic Multiview bada, czy ten sam obiekt można rozpoznać w różnych zestawach jego własności. Materiałem eksperymentalnym są dane dotyczące 93 pierwiastków, przedstawione poprzez odmienne opisy fizykochemiczne. Model otrzymuje anonimowe rekordy i próbuje ustalić, które z nich odnoszą się do tego samego pierwiastka. Pozwala to sprawdzić ideę tożsamości zachowanej pomimo zmiany sposobu opisu. Praktyczne pytanie brzmi: jak łączyć informacje z różnych źródeł, kiedy ich wspólna etykieta została usunięta?

Algorytm uczy się przekształceń między reprezentacjami i ocenia zgodność przejścia w obu kierunkach. Następnie dopasowuje rekordy jeden do jednego. W odtworzonym eksperymencie na końcowej próbie 20 pierwiastków uzyskano odpowiednio 65%, 70% i 55% poprawnych przypisań dla trzech par opisów. W dwóch przypadkach uwzględnienie wzajemności poprawiło wynik względem samego przejścia jednokierunkowego. Oddzielono dane służące rozwojowi, doborowi ustawień i końcowemu sprawdzianowi, co umożliwia kontrolę sposobu oceny.

Konfiguracja elektronowa oraz znane własności pierwiastków stanowią dane wejściowe. Wynik dotyczy więc jakości rozpoznawania i łączenia reprezentacji. Obiecującym kierunkiem zastosowania jest integracja zbiorów opisujących te same obiekty za pomocą różnych pomiarów. Obecna próba końcowa jest mała, a część opisów współdzieli cechy. Dalsza ocena powinna obejmować kolejne podziały danych, brakujące pomiary, szum oraz porównanie z dobrze dostrojonymi metodami referencyjnymi. Dopiero wtedy będzie można oszacować zakres przewagi tego podejścia.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- 93 rekordy fizykochemiczne i jawny podział 55/18/20.
- Odtworzone dopasowania holdout: 65%, 70%, 55% dla par widoków, średnio 63,33%.

### Granice

- Konfiguracja elektronowa jest wejściem; nie wyprowadzono atomu z abstrakcyjnej relacji.
- Tylko20 rekordów końcowego holdoutu; część widoków współdzieli cechy.
- Nowość względem istniejącego multi-view matching nie została ustalona.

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

Powtarzane zamrożone podziały i leave-period-out; szum/braki danych oraz CCA/PLS/Ridge jako porównania.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [v026d](https://drive.google.com/file/d/1uCLb_aBqc0pkEC9RNsMjnKs8oo4omkwN/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
