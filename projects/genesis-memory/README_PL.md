# Genesis — jak kolejność działań staje się pamięcią

[Agape Logos](https://www.agapelogos.pl) · [English](README_EN.md) · Wydanie 2026-12-08

Genesis bada, jak najprostszy układ może zachować informację o kolejności zdarzeń. Punktem wyjścia są dwie współrzędne binarne oraz dodatkowy bit pamięci. Projekt sprawdza, kiedy wykonanie tych samych działań w różnym porządku prowadzi do odmiennego wyniku i jaki koszt zapisu wiąże się z taką zdolnością. Dzięki niewielkiej liczbie możliwości można przeanalizować całą przyjętą klasę reguł, zamiast opierać wnioski wyłącznie na wybranych przykładach.

Pełna enumeracja objęła 512 reguł. Sześć najtańszych reguł spełniających założone warunki i zachowujących znaczenie kolejności należy do znanej grupy symetrii kwadratu, oznaczanej D4. Druga część projektu bada dwa sprzężone rejestry i ich wspólną pamięć. Kontrolowane odcięcie połączenia, przeniesienie stanu oraz sprawdzenie kierunku oddziaływania pozwalają ustalić, przez jaki element rzeczywiście przechodzi obserwowany efekt. Wynikom towarzyszą obliczenia symboliczne i dokładne kontrole stanów.

Wartość projektu leży w połączeniu wyczerpującej klasyfikacji z eksperymentami, które rozdzielają samo podobieństwo zachowania od wpływu wspólnej pamięci. Wyniki dotyczą jasno określonej architektury: binarnego opisu, centralnego bitu i wybranego sposobu liczenia kosztu. Stanowią podstawę do badania minimalnych mechanizmów pamięci w modelach obliczeniowych. Dalszy rozwój obejmuje większe alfabety stanów, inne koszty zapisu oraz zaburzenia sprzężenia. Pozwoli sprawdzić, które zależności przetrwają zmianę konstrukcji, a które wynikają z jej szczególnych założeń matematycznych i konstrukcyjnych.

## Ocena wydania 2026-12-08

[Osobna ocena naukowa](SCIENTIFIC_VALUE_PL.md) · [Rejestr ponownych kontroli](verification/release-2026-12-08/INDEX.json).


## Status naukowy

- Pełna enumeracja 512 reguł; sześć minimalnych reguł nieprzemiennych należy do D4.
- Jawne eksperymenty cięcia, transplantacji i mediacji; zachowane dokładne certyfikaty.

### Granice

- Binarność, centralna pamięć, koszt zapisu i sposób sprzężenia są założeniami.
- Brak dowodu fizycznej genezy cząstek, uniwersalności lub samoczynnego dostrajania stabilności.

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

Nowe alfabety i niezależne zaburzenia bez wyboru portów pod oczekiwany okres.

## Licencje

Autorski kod i nowe materiały wydania: **AGPL-3.0-or-later**. Zachowano wcześniejsze MIT oraz odrębne licencje danych i dokumentacji. Pełny zakres: [LICENSE_SCOPE.md](LICENSE_SCOPE.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), [LICENSE](LICENSE).

## Źródła

- [shared](https://drive.google.com/file/d/1zJLW9zWl95G0CR_UrnMXA9EH8_CXSopY/view)

## Szczegółowa ocena

[Ocena naukowa i zakres odtworzenia](audit/ASSESSMENT_PL.md). `passed` w raporcie oznacza odtworzenie określonej kontroli, także gdy potwierdza ona negatywny wynik modelu.
