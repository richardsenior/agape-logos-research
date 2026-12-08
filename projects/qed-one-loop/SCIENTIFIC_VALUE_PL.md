# QED One-Loop - kontrola obliczeń elektrodynamiki kwantowej

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Rzetelny benchmark obliczeniowy i kontrola negatywna; nowego wyniku fizycznego ani przewagi metodologicznej dotąd nie wykazano.

## Wartość naukowa

Wartość jest przede wszystkim weryfikacyjna: jawna kwadratura, kontrola relacji Warda i możliwość oddzielenia utraty informacji przez projekcję od własności pełnego tensora. Jest to przydatna baza do porównywania reprezentacji i sprawdzania przyszłych hipotez. Bez porównania z niezależnym kodem i analityką nie ma podstaw do przedstawiania pakietu jako nowej teorii QED. Negatywny wynik przypisania zer zeta jest wartościowym ograniczeniem hipotezy, choć w tym wydaniu nie powtórzono całej tej kampanii.

## Podstawa oceny

Ponownie wykonano 38 016 punktów kwadratury i cztery zmiany bazy. Residual pełnej tożsamości Warda wyniósł około 2,86e-16, poprzeczności 3,93e-11, a względny błąd rekonstrukcji 2,07e-7. Pełna ranga 8 spada do 7 po projekcji i wraca do 8 po przywróceniu kanału.

## Ograniczenia

Teoria QED, algebra Diraca, baza i regulatory są założeniami. Mały residual w jednym ustawieniu nie dowodzi zbieżności ani poprawności usuwania regulatorów. Ranga 8→7 jest skutkiem odrzucenia informacji. Kanoniczna warstwa zeta nie ma potwierdzonej przewagi.

## Następny test

Zamrozić kinematykę oraz metryki, a następnie porównać wyniki z niezależną implementacją i analitycznym przypadkiem kontrolnym w serii gęstości kwadratury oraz regulatorów.

## Ponownie wykonane kontrole

- `python run_checks.py` — PASS: 38 016 punktów, rangi 8/7/8, cztery zmiany bazy; zakres nie obejmuje pełnej kampanii zeta ani regulatorów.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Zachowana źródłowa kampania przypisania zer zeta ma wynik negatywny. Nie została ponownie wykonana 08.12.2026.

## Materiały źródłowe

- [projects/qed-one-loop/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/qed-one-loop/run_checks.py](run_checks.py)
- [projects/qed-one-loop/source/v06/src/full_one_loop_transverse_vertex.py](source/v06/src/full_one_loop_transverse_vertex.py)
- [projects/qed-one-loop/verification/one_loop_recompute.json](verification/one_loop_recompute.json)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
