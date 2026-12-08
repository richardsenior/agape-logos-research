# Dimension Birth Atlas — kiedy sygnał potrzebuje nowego wymiaru

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: A — Główny kandydat do dalszych badań.**

Dobrze postawiony problem doboru reprezentacji, kontrola harmonicznych i możliwość abstencji. Potencjał metodologiczny wymaga porównania z ustalonymi metodami oraz danych rzeczywistych.

## Wartość naukowa

Projekt odpowiada na sensowne pytanie identyfikacyjne: kiedy nowa składowa sygnału wymaga niezależnej współrzędnej fazowej, a kiedy jest harmoniczną znanego procesu. Wartość stanowi połączenie kontrolowanego residualu, transportu lokalnych opisów, oceny poza próbką i jawnej odmowy rozstrzygnięcia. To obiecujący prototyp algorytmu, lecz obecny materiał wykazuje poprawne zachowanie w przygotowanych przykładach, a nie ustaloną przewagę nad standardową analizą sygnału. Nazwa projektu nie jest twierdzeniem o powstawaniu fizycznych wymiarów przestrzeni.

## Podstawa oceny

Ponownie przeszło 15 testów jednostkowych oraz audyt matematyczny. Obliczone od nowa przykłady dały wymiar 1 dla wspólnych harmonicznych i wymiar 2 dla pary quasiokresowej, z zachowaną integralnością obliczeń.

## Ograniczenia

Brak świeżego niezależnego pomiaru i równego porównania z Fourierem, SSA lub metodami Koopmana. Cztery niezależne fazy w jednym kanale pozostają nierozstrzygnięte. Wyniki pozostałych światów i kampanii stress są historyczne; nie ponowiono ich wszystkich.

## Następny test

Zamrozić kryteria decyzji i porównać metody na nowych sygnałach z bliskimi częstościami, zmienną długością okna i kontrolowanym szumem, a następnie na pomiarze. Liczyć również fałszywe narodziny wymiaru i częstość uzasadnionej abstencji.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — 15 testów jednostkowych, niezależny audyt matematyczny i dwa świeżo obliczone światy: harmonics oraz quasi.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełny zestaw światów, stress, chirp i eksperymenty szumowe pozostają historycznymi artefaktami źródłowymi; nie stanowią nowych uruchomień tego przeglądu.

## Materiały źródłowe

- [projects/dimension-birth/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/dimension-birth/run_checks.py](run_checks.py)
- [projects/dimension-birth/source/v045/independent_audit.py](source/v045/independent_audit.py)
- [projects/dimension-birth/source/v045/synthetic_experiments.py](source/v045/synthetic_experiments.py)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
