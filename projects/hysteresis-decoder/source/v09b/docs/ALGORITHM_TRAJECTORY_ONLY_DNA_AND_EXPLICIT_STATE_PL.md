# Algorytm: DNA trajektorii + jawny stan

## 1. Podział pętli

Dodatnie przejście wejścia przez lokalny środek definiuje granice pełnych trajektorii. Każda pętla jest opisywana osobno.

## 2. Jawny imprint ciągły

Odpowiedź w pętli rozwijana jest w realnej bazie Fouriera:

\[
y(\phi)=a_0+\sum_{k=1}^{K}\left[a_k\cos(2\pi k\phi)+b_k\sin(2\pi k\phi)\right].
\]

Współczynniki są zwykłą tablicą `float` i nigdy nie są kodowane w DNA.

## 3. Cztery twarze i DNA

Z wejścia i wyjścia powstają współrzędne:

\[
H=(u+y)/\sqrt2,\qquad V=(y-u)/\sqrt2.
\]

Kierunek stycznej przypisywany jest do jednej z czterech twarzy. Po usunięciu kolejnych powtórzeń i krótkich wizyt przejściowych każda zmiana twarzy otrzymuje kodon:

```text
entry_face / relative_turn / exit_face
```

Wszystkie trzy pozycje używają `A/C/G/T`. Kodon `entry = exit` jest zabroniony.

## 4. Jawne porty

Miękka macierz przejść `4×4`, dwanaście portów pozadiagonalnych i cztery frakcje dwell pozostają jawnymi wartościami. DNA przechowuje kolejność dyskretnych zmian, a porty przechowują ciągłą intensywność relacji.

## 5. Jawna historia

Stan jednej pętli:

\[
x_j=(c_j,d_j,p_j,w_j),
\]

gdzie `c` to współczynniki, `d` deskryptory, `p` porty, a `w` cechy trasy DNA. Projekcja SVD tworzy jawny wektor pamięci:

\[
m_j=\lambda m_{j-1}+(1-\lambda)P(x_j-\bar x).
\]

Macierz `P`, średnia `x̄` i wszystkie wagi predyktora są eksportowane w `MODEL_STATE_EXPLICIT.json`.

## 6. Predykcja

Znane przyszłe wejście dostarcza geometrię następnych pętli. Model przewiduje zmianę współczynników na podstawie jawnej historii, pamięci, portów oraz podpisu trasy DNA.

Dla niedomkniętej pętli rozwiązujemy regularizowany readback:

\[
\theta_* = \arg\min_\theta
\|B_{obs}\theta-y_{obs}\|^2+
\lambda(f)\|\theta-\theta_{prior}\|^2.
\]

## 7. Co aktualizuje się na granicy pętli

```text
rekompilowana jest trasa DNA;
aktualizowane są jawne współczynniki;
aktualizowane są jawne porty i dwell;
aktualizowana jest jawna pamięć.
```

Nie powstaje żaden pełny genom zawierający te liczby.
