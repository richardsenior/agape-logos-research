# Endogeniczna odpowiedniość wspólnych zdarzeń

## Problem

Dwa centra nie otrzymują wspólnego `event_id`. Każde ma własny zbiór:

\[
V_A,\qquad V_B,
\]

z rozłącznymi lokalnymi nazwami. Kandydat \(\sigma:V_A\to V_B\) jest tworzony wyłącznie jako izomorfizm lokalnych grafów relacyjnych.

## Dwie warstwy rozstrzygnięcia

1. **Warstwa strukturalna** zachowuje relacje `next/local` i pozostawia dwa izomorfizmy.
2. **Warstwa kompilacyjna** sprawdza, czy kandydat podtrzymuje minimalny lokalny stos dekodera, holdout i zgodność nakładek.

W głównej kampanii:

\[
2\to1.
\]

Niezależny kierunek odwrotny także daje \(2\to1\), a obie bijekcje są odwrotne.

## Odmowa przy prawdziwej symetrii

Jeżeli dwie odpowiedniości mają tę samą strukturę i obie tworzą równie prosty kompilator, decyzja brzmi:

```text
AMBIGUOUS_CORRESPONDENCE
```

Kernel nie wytwarza tożsamości zdarzenia z samej częstotliwości lub zgodności większościowej.
