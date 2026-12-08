# Rozszerzenie fundamentów MRK po v0.24B

## F24B.1 — Kompilowalność filaru

Filar jest zgodny strukturalnie z MRK‑RIL, jeżeli jego adapter może zostać wygenerowany z deklaracji bez dodawania prymitywu do rdzenia i zachowuje round‑trip, typy, kolejność, `WRITE` oraz `RECHART`.

## F24B.2 — Dwa rodzaje bisymulacji

Należy rozróżnić:

\[
\text{dokładną bisymulację prawa}
\]

i

\[
\text{statystyczną zgodność operatora na danych}.
\]

Pierwsza jest relacją formalną na automatykach. Druga wymaga tolerancji, nulli i holdoutu.

## F24B.3 — Szkielet kompilatora nie jest mechanizmem

Jeżeli dwa adaptery zostają skompilowane do tego samego `V4` tylko dlatego, że kompilator kwantuje dwie współrzędne znakami, to:

\[
\text{schema bisimulation}=\text{artefakt konstrukcyjny}.
\]

Nie wolno z tego wnioskować o wspólnym nośniku fizycznym.

## F24B.4 — Null bezwładności

Każdy test wspólnego operatora przejść musi zawierać model zachowujący wyłącznie częstość pozostawania w tym samym stanie. Operator wspólny musi poprawiać predykcję ponad ten null.

## F24B.5 — Stabilny mismatch

Jeżeli:

\[
D(K_{target,cal},K_{target,hold})\ll
D(K_{source},K_{target,hold}),
\]

to brak transferu nie może zostać wyjaśniony samym dryfem celu. Jest świadkiem innego operatora w obrębie użytej reprezentacji.

W v0.24B warunek ten spełniły białka.

## F24B.6 — Proper time jako zmienna ukryta

Surowa macierz przejść miesza kolejność relacji z czasem przebywania w stanie. Dlatego wspólny operator powinien być określony modulo reparametryzację czasu albo na procesie innowacji.

## F24B.7 — Ujemny wynik jest częścią jądra

Bramka narzędziowa może mieć PASS, gdy poprawnie odrzuca hipotezę mechanistyczną. Werdykt metodologiczny i fizyczny muszą pozostać rozdzielone.

## Status

- kompilator adapterów: **SUPPORTED / TESTED**;
- formalny ewaluator bisymulacji: **EXHAUSTIVE PASS**;
- wspólny szkielet: **S4_SCHEMA PASS**;
- wspólny zamrożony operator EEG: **NOT CERTIFIED**;
- głębszy operator odporny na null: **OPEN**.
