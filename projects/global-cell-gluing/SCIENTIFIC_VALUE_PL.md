# Lokalne i globalne - jak części tworzą wspólną strukturę

Agape Logos · 2026-12-08 · https://www.agapelogos.pl

**Priorytet rozwoju: C — Benchmark, demonstrator lub laboratorium hipotez.**

Bardzo przejrzysty benchmark i kontrprzykład logiczny, lecz bazowe tożsamości są znane, a globalny iloczyn zadany w generatorze.

## Wartość naukowa

To jeden z najczytelniejszych pakietów do pokazania treści i granic relacji lokalne/globalne. Jego zaletą jest dokładna arytmetyka, jawna prognoza bez lokalnych danych testowych oraz kontrprzykład rozdzielający wzajemność widmową od dodatniości. Podstawowe tożsamości są znane, dlatego aktualna wartość jest głównie metodologiczna, dydaktyczna i weryfikacyjna. Potencjalnie nowy rezultat wymagałby identyfikacji reguły składania na rodzinach, w których nie jest ona z góry narzucona.

## Podstawa oceny

Ponownie wykonano 21/21 kryteriów oryginalnych i kontrolę prognozy. Wybór q=5 oraz macierzy z pierwszych czterech lokalnych zliczeń daje błędy [0,0,0] na stopniach 5–7. Niezależne potęgowanie całkowitoliczbowe odtwarza wszystkie globalne liczności. Oryginalna bramka obejmuje 32/32 kontroli bazy i ujemną metrykę dla q=5,a=5 mimo wzajemności.

## Ograniczenia

Tylko trzy wybrane krzywe nad rozszerzeniami F5. Generator definiuje globalne zliczenie jako iloczyn lokalnych. Oryginalny wybór q używał wszystkich siedmiu obserwacji; osobny test dodany do wydania usuwa tę zależność. Nie skonstruowano dodatniej globalnej polaryzacji dla klasycznej funkcji xi. Wynik nie dowodzi, że globalna struktura jest zawsze sumą lokalnych.

## Następny test

Zamrozić wybór modelu i sprawdzić na nieznanych rodzinach rozróżnianie sumy rozłącznej, iloczynu i zależności; wymagać odmowy, gdy dane nie identyfikują jednoznacznie reguły.

## Ponownie wykonane kontrole

- `python reproduce.py` — PASS: 21/21 kryteriów, q=5 z treningu, prognoza stopni 5–7 z błędami [0,0,0], zgodność niezależnych potęg macierzy.

To powtórzenie istniejących kontroli na tej wersji i danych; nie niezależna replikacja na nowych obiektach. PASS oznacza wykonanie zadanej kontroli, również gdy potwierdza ona znany błąd lub wynik negatywny.

**Archiwalne lub niepowtórzone:** Nie wykonywano dodatkowej szerokiej kampanii nowych krzywych. Ten bieg odtwarza zamrożony protokół z archiwum oraz jego osobną kontrolę treningową.

## Materiały źródłowe

- [projects/global-cell-gluing/README_PL.md](README_PL.md)
- [projects/global-cell-gluing/reproduce.py](reproduce.py)
- [projects/global-cell-gluing/source/v022/mrk_global_zeta/experiment.py](source/v022/mrk_global_zeta/experiment.py)
- [projects/global-cell-gluing/results/verification.json](results/verification.json)
- [projects/global-cell-gluing/results/original_gate.json](results/original_gate.json)
- [Rejestr aktualnego odtworzenia](verification/release-2026-12-08/INDEX.json)
