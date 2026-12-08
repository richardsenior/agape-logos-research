# Strumienie relacyjne - od zdarzeń do struktury

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Spójny prototyp rekonstrukcji z dobrze dobranymi interwencjami; generalizacja poza generator i gotowe identyfikatory pozostaje otwarta.

## Wartość naukowa

Najmocniejszy element to możliwość niezależnego naruszenia kolejności, tożsamości stanów i przypisania bitu. To rozdziela warunki rekonstrukcji grafu od warunków transportu informacji. Wartość ma tu projekt testu identyfikowalności i jawna odmowa przy zbyt słabej relacji. Wynik wszystkich 24 światów potwierdza odtwarzalność w jednej rodzinie, ale nie wystarcza do ustalenia nowatorstwa metody ani wyższości nad standardową rekonstrukcją przejść.

## Podstawa oceny

Po instalacji zadeklarowanego networkx ponownie wykonano pełne 24 światy; plik prognoz jest bajtowo identyczny z archiwum. Cztery interwencje na jednym świecie potwierdzają niezmienniczość na wspólne przemianowanie oraz utratę odpowiednich własności po tasowaniu kolejności, bitów i słowników między sesjami.

## Ograniczenia

Globalnie zgodne ID stanów, segmentacja sesji i obserwowane bity są wejściem. Wszystkie światy mają jeden generator. MEMORIZATION_REJECTED dotyczy zamrożonej ograniczonej klasy reguł orbity. Liczne źródłowe PASS obejmują też integralność plików, a nie niezależne doświadczenia.

## Następny test

Zamrozić model i porównać go z macierzą przejść na niezależnym generatorze; osobno usunąć globalne ID i zmierzyć koszt uczenia zgodności między sesjami.

## Ponownie wykonane kontrole

- `python reproduce.py --full` — PASS: kontrolny świat z czterema interwencjami; 24/24 światy i bajtowa zgodność prognoz z archiwum. W pierwszej próbie brakowało deklarowanej zależności networkx; po jej instalacji test przeszedł.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Pełnej kampanii 312 prób szumowych oraz wszystkich wcześniejszych gate nie odtwarzano w tym audycie.

## Materiały źródłowe

- [projects/relational-streams/README.md](README.md)
- [projects/relational-streams/audit/audit_controls.py](audit/audit_controls.py)
- [projects/relational-streams/source/v029e/src/core.py](source/v029e/src/core.py)
- [projects/relational-streams/reproduce.py](reproduce.py)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
