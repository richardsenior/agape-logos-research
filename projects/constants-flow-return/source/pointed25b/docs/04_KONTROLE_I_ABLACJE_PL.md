# Kontrole i ablacje

## 1. Bez minimalności

Dla każdego `a≥1` operator:

\[
\begin{pmatrix}a&1\\1&0\end{pmatrix}
\]

jest całkowity i unimodularny. Bez zakazu nadmiarowych kopii nie ma wyboru złotej.

## 2. Bez poprzedniego slotu

Prawo pamięciowe zerowego rzędu widzi tylko `s_L`. Dwie historie:

```text
(s_L,s_{L-1})=(5,2)
(s_L,s_{L-1})=(5,3)
```

stają się nierozróżnialne, mimo że minimalny LIFT daje odpowiednio `7` i `8`. Poprzedni slot jest predykcyjnie konieczny.

## 3. Duplikacja źródeł

- `(2,1)` i `(4,1)` zachowują exact readback, ale kopiują aktualną całość;
- `(1,2)` kopiuje carry i ma `det=-2`, więc traci całkowity readback;
- `(0,1)` tylko zamienia sloty i nie tworzy nowej całości;
- `(1,0)` ignoruje residual.

## 4. Współczynniki ciągłe

Kontrole ciągłe mają ten sam budżet dwóch parametrów i mogą być odwracalne, ale nie zachowują dokładnej liczby atomów. Bez warunku całkowitości istnieje kontinuum arbitralnych stosunków projektowych.

## 5. Trzeci slot pamięci

Pamięć trzeciego rzędu albo zwiększa koszt, albo zawiera slot redundantny i staje się osobliwa. Nie znaleziono kontroli o koszcie mniejszym niż dwuslotowa synteza.

## 6. Premature LIFT

W jednym pełnym windingu występują cztery przecięcia zer. Emitowanie carry na każdym z nich daje czterokrotną nadprodukcję. Carry jest legalny dopiero po całym słowie powrotu.

## 7. Zmiana chartu

Zamiana slotów daje operator sprzężony:

\[
T' = PTP^{-1}.
\]

Po powrocie do pierwotnego chartu odzyskiwany jest dokładnie `T`; wynik nie zależy od nazw osi.
