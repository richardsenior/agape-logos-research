# Dynamika na pomiarach — sprawdzian modeli poza symulacją

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Projekt przenosi badanie pamięci i reprezentacji dynamiki na publiczne dane pomiarowe Silverbox i Cascaded Tanks. Sprawdza, jak wybór modelu wpływa na przewidywanie odpowiedzi rzeczywistego układu oraz kiedy pozostający błąd uzasadnia dodanie nowej zmiennej opisowej. Syntetyczny model Bouc–Wena służy jako dodatkowa kontrola. Takie zestawienie pozwala porównywać zachowanie metod w warunkach kontrolowanych i w danych, których szczegółów nie ustala autor generatora.

W zbiorze Silverbox dobre rezultaty osiągnął wielomianowy model NARX, wykorzystujący wcześniejsze wartości sygnałów. W Cascaded Tanks pełny wariant wypadł gorzej od wariantu uproszczonego. Oba wyniki pozostają częścią oceny, dzięki czemu zakres skuteczności metody jest widoczny. Osobna procedura bada, czy błąd przewidywania zawiera informację wymagającą dodatkowej osi. W niezmodyfikowanych pomiarach odmówiła jej utworzenia; kontrolowane dodawanie sygnałów pozwalało sprawdzać zdolność wykrywania nowych wymiarów. Audyt ponownie zasymulował 15 zapisanych modeli, bez powtarzania całego procesu ich wyboru i uczenia.

Wartość projektu wynika z zestawienia trafnych prognoz, nieudanego przeniesienia metody i procedury ograniczającej niepotrzebną rozbudowę opisu. Jest to narzędzie do oceny modeli na konkretnych danych, z jawnymi warunkami porównania. Dalsze prace powinny objąć niezależny obiekt pomiarowy, długie przebiegi symulacji oraz koszt obliczeniowy. Szczególnie istotne będzie ustalenie, czy zwiększenie złożoności daje powtarzalną poprawę poza danymi użytymi do wyboru modelu i czy utrzymuje się ona przy zmianie wymuszenia. Do odtworzenia części Silverbox trzeba osobno pobrać oryginalny zbiór danych.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).

Przed odtworzeniem pomiarów zaimportuj oryginalny Silverbox: [EXTERNAL_DATA_PL.md](EXTERNAL_DATA_PL.md). Paczka nie zawiera 17 plików z surowymi lub przekształconymi pomiarami Silverbox. Zachowuje kod, modele, historyczne ogony prognoz i wyniki zbiorcze.


## Status naukowy

- Rzeczywiste benchmarki Silverbox i Cascaded Tanks oraz jawna syntetyczna kontrola Bouc–Wena.
- Sukces Silverbox i negatywny test zbiorników zachowano razem.
- 0.8A odmawia narodzin nowej osi w niezmodyfikowanych pomiarach, przy dodatnich kontrolach.

### Granice

- Wybrany Silverbox jest wielomianowym NARX; brak dowodu nowego prawa fizycznego.
- Cascaded Tanks wypada gorzej niż ablacja; wynik częściowy.
- 0.8A jest retrospektywny, a część runnerów korzysta z zapisanych wyników discovery.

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

Niezależny protokół porównawczy i własny obiekt pomiarowy; błąd długiej symulacji i koszt modelu.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [benchmark04](https://drive.google.com/file/d/1TTcgQxB19j3rR7QIFBQiPTswmr5n2-Ve/view)
- [floor08a](https://drive.google.com/file/d/13wDoyRvvFu8Buy6yOuVxkyFr9FxpMXXl/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
