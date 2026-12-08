# Molecular Shape Transfer — przenoszenie kształtu oddziaływania między cząsteczkami

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Bardzo przejrzysty benchmark i hipoteza transferu w wąskiej rodzinie. Prosta normalizacja oraz podane kotwice ograniczają wagę twierdzenia o odkryciu; przydatny materiał pomocniczy.

## Wartość naukowa

Naukowa wartość polega na sprawdzalnym, prostym eksperymencie transferu znormalizowanego kształtu oraz uczciwym wskazaniu rodzin, w których transfer zawodzi. Mała liczba operacji ułatwia reprodukcję i użycie jako benchmarku. Sama normalizacja przez energię i odległość równowagi nie dowodzi nowości; obecny zestaw nie potwierdza ogólnej teorii wiązań ani modelu sił od podstaw. Najwłaściwsza publikacyjna rola to demonstrator ograniczonej hipotezy lub punkt odniesienia dla bardziej złożonych metod.

## Podstawa oceny

Ponowne pełne obliczenie małego modelu: kotwica wodna i 12 układów nowych/stress, w tym 5 wybranych wodorowych. Średni względny MAE dla tych pięciu wynosi 1,8929%, dla wszystkich dwunastu 14,2203%; występują błędy przekraczające 50%. Odwzorowanie samej kotwicy ma błąd numerycznie zerowy.

## Ograniczenia

Energia minimum i skala odległości celu są wejściem. S66x8 zawiera referencyjne obliczenia chemii kwantowej, nie bezpośrednie pomiary laboratoryjne. Próba jest wybrana i mała. Historyczne pole gate_result zawiera stały napis PASS; miarodajne są rzeczywiście policzone metryki, a nie ten napis.

## Następny test

Zamrozić transformację i ocenić pełny S66x8 w podziale leave-family-out. Każdej metodzie porównawczej udostępnić te same kotwice. Rozliczyć również siły, pochodne energii i błędy poza okolicą minimum, zamiast polegać wyłącznie na korelacji krzywych.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — Cały mały eksperyment C9 odtworzony z konfiguracji i źródłowego JSON, wraz z negatywnymi przypadkami; stały napis PASS nie służył jako kryterium.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Dane referencyjne i wybór układów pochodzą z archiwalnej konfiguracji; nie dodano nowych cząsteczek ani niezależnego pomiaru.

## Materiały źródłowe

- [projects/molecular-shape-transfer/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/molecular-shape-transfer/source/c9/src/agape_chemistry_c9/frozen_atlas.py](source/c9/src/agape_chemistry_c9/frozen_atlas.py)
- [projects/molecular-shape-transfer/source/c9/data/sources/s66x8_2022_selected_new_molecules.json](source/c9/data/sources/s66x8_2022_selected_new_molecules.json)
- [projects/molecular-shape-transfer/verification/holdout/k124_c9_new_molecule_holdout_summary.json](verification/holdout/k124_c9_new_molecule_holdout_summary.json)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
