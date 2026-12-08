# Atomic Multiview — rozpoznawanie tego samego pierwiastka z różnych perspektyw

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: B — Wartościowy prototyp wymagający dalszych testów.**

Mierzalne zadanie wieloperspektywowego dopasowania i wynik na oddzielonym holdoucie, ale tylko 20 elementów oraz niewystarczająca kontrola wspólnych cech i siły porównań.

## Wartość naukowa

Projekt ma wartość jako eksperyment integracji danych i odtwarzania tożsamości między reprezentacjami. Wzajemne dekodowanie można oceniać konkretnym zadaniem przypisania, co pozwala zaprojektować silne kontrole. W dwóch z trzech par wzajemność poprawia rezultat względem kosztu jednokierunkowego. Materiał nie stanowi wyprowadzenia atomu ani powłok elektronowych z abstrakcyjnych relacji. Obecnie nie ustalono nowości metody względem istniejącego dopasowania wieloperspektywowego, a mała próba nie wystarcza do uogólnienia korzyści.

## Podstawa oceny

Przy zachowanym protokole 55/18/20 ponownie dopasowano dekodery na 73 rekordach rozwojowych i walidacyjnych, bez użycia 20 końcowych. Dla trzech par uzyskano 65%, 70%, 55% trafnych przypisań wzajemnych wobec 65%, 45%, 45% jednokierunkowych. Średnia wzajemna wynosi 63,33%.

## Ograniczenia

Konfiguracja elektronowa jest wejściem. Część widoków współdzieli cechy, a pojedynczy końcowy holdout ma 20 rekordów. Nie ponowiono doboru hiperparametrów, pełnego shuffle ani shell audit. Wcześniejszy prosty Ridge nie zastępuje mocnego i jednakowo starannie dostrojonego porównania.

## Następny test

Ustalić powtarzane podziały i test leave-period-out, usuwać wspólne cechy, dodawać braki oraz szum. Porównać z CCA, PLS i Ridge przy równym budżecie strojenia i podać rozrzut wyników pomiędzy podziałami.

## Ponownie wykonane kontrole

- `python3 run_checks.py` — Ponowny fit przy zamrożonych hiperparametrach i ocena końcowego holdoutu z kontrolą skrótu protokołu.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Selekcja hiperparametrów, pełne kontrole shuffle i shell oraz wcześniejszy liniowy baseline nie zostały ponowione.

## Materiały źródłowe

- [projects/atomic-multiview/audit/ASSESSMENT_PL.md](audit/ASSESSMENT_PL.md)
- [projects/atomic-multiview/source/v026d/src/core.py](source/v026d/src/core.py)
- [projects/atomic-multiview/source/v026d/config/frozen_protocol.json](source/v026d/config/frozen_protocol.json)
- [projects/atomic-multiview/verification/holdout_pairwise_identity.csv](verification/holdout_pairwise_identity.csv)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
