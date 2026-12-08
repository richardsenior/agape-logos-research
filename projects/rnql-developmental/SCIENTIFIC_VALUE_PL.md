# RNQL Developmental - uczenie działania w kontekście

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Konkretne testy pamięci kontekstowej i braku wspólnego centrum; potrzebny niezależny generator i przewaga predykcyjna nad modelem stanowym.

## Wartość naukowa

Projekt formalizuje sensowny problem: ten sam skrót opisu działania może wymagać rozszczepienia, jeśli różne konteksty prowadzą do innych przyszłości. Wykonywalny świadek pozwala kontrolować tę interpretację i wskazać sytuacje, gdzie brak jednego centrum atlasu. Obecna wartość jest konceptualna i metodologiczna; zakres rodziny jest wąski i nie ma jeszcze dowodu, że dodatkowa struktura poprawia przewidywanie w niezależnej domenie.

## Podstawa oceny

Ponownie wykonano szybki świadek algebraiczny 625 stanów i okresy 3/12. Pełny bieg 0.9 ma PASS syntetyczny, BLOCK rzeczywistego sygnału oraz cały JSON identyczny z archiwum. Zachowuje 71/71 przejść, 142/142 końców i 6/6 przypadków braku wspólnego centrum.

## Ograniczenia

Pierwotne okresy 3,4,5, osiem kierunków i schemat rozszczepienia są zadane. Gałęzie 0.8 i 0.9 wykonują różne zadania. Brak próbek MIT-BIH w 0.9; WAV jest sonifikacją modelu. Pełnego 0.8 nie powtórzono. Nie jest to dowód odkrywania dowolnej algebry ani naturalnej semantyki.

## Następny test

Zbudować niezależny generator o innych okresach, geometrii i liczbie rozszczepianych relacji; porównać jakość prognozy niewidzianych śladów z klasycznym modelem stanowym przy równym budżecie pamięci.

## Ponownie wykonane kontrole

- `python reproduce.py` — PASS szybkiej algebry: 625 stanów i okresy [3,12].
- `python reproduce.py --full --version 0.9` — PASS syntetyczny / BLOCK sygnału rzeczywistego; dodatkowe porównanie całego wynikowego JSON z archiwum daje równość.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Gałąź 0.8 ma zachowane pełne źródła i rezultaty, lecz jej pełnej indukcji nie odtwarzano. Brak zmierzonych danych potwierdzających transfer.

## Materiały źródłowe

- [projects/rnql-developmental/README.md](README.md)
- [projects/rnql-developmental/reproduce.py](reproduce.py)
- [projects/rnql-developmental/source/v009/src/rnql_developmental_local_zero_fiber_learner/contextual.py](source/v009/src/rnql_developmental_local_zero_fiber_learner/contextual.py)
- [projects/rnql-developmental/source/v009/reports/results.json](source/v009/reports/results.json)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
