# MRK-RIL - język relacji i kompilator adapterów

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Wartościowy prototyp wykonywalnych kontraktów i przenośności; potrzebne poprawne kryterium równoważności i nowy test zewnętrzny.

## Wartość naukowa

To jeden z użyteczniejszych projektów narzędziowych: deklaracje o wspólnej strukturze można przełożyć na typy, kompilację i obserwowalne działanie. Szczególnie cenne są kontrole izolacji kalibracji od holdoutu oraz odmowy dla zakazanej kolumny celu. Wartość naukowa pojawi się przy rygorystycznym porównaniu przenośności na nowych klasach modeli; obecnie dominują wartość inżynierska i metodologia testowania. Ujemny transfer fizyczny ogranicza tezę o wspólnym mechanizmie.

## Podstawa oceny

Ponownie odtworzono 63/63 słowa automatu pięciostanowego, odmowę dla złego portu, zgodność po zmianie reprezentacji, ukryte przemianowanie i wykrycie uszkodzonej krawędzi. Zmiana holdoutu nie zmienia kalibracji. Kontrprzykład potwierdza, że funkcja exact_blind_bisimulation odrzuca obserwacyjnie równoważne automaty o różnej liczbie stanów.

## Ograniczenia

Cztery porty adaptera są zadane. Test nazwany bisymulacją w praktyce wymaga izomorfizmu. Kontrola 63 słów dotyczy jednego automatu, a nie ogólnej poprawności języka. Historyczne transfery do EEG, białek i wody nie wykazały przewagi nad punktem odniesienia; nie przeliczano ich tutaj ponownie.

## Następny test

Porównywać minimalne ilorazy automatów, następnie zamrozić adapter oraz obserwable i przetestować działanie na nowej rodzinie z kontrolą przeciw prostemu modelowi stanowemu.

## Ponownie wykonane kontrole

- `python reproduce.py` — PASS: 63/63 słowa i wszystkie osiem kontroli audytu, łącznie z potwierdzeniem granicy obecnego kryterium równoważności.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Wyniki EEG, białek i wody zachowano z oryginalnej kampanii; pełnego RECOMPUTE_ALL.py nie wykonano w obecnym audycie.

## Materiały źródłowe

- [projects/ril-compiler/README.md](README.md)
- [projects/ril-compiler/audit/checks.py](audit/checks.py)
- [projects/ril-compiler/source/v024b/src/bisimulation.py](source/v024b/src/bisimulation.py)
- [projects/ril-compiler/results/release_quick_check.json](results/release_quick_check.json)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
