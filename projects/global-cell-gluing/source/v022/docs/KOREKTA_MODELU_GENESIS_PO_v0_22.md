# Korekta modelu Genesis po v0.22

Najprostszy wcześniejszy obraz:

```text
komórka A + komórka B → większa komórka
```

był zbyt płaski. Dokładniejszy obraz brzmi:

```text
pamięć A + pamięć B
        ↓ naturalne złożenie
pamięć A, pamięć B oraz pamięć relacji AB
        ↓ kolejne złożenie
pamięci lokalne + parowe + pamięć relacji relacji
        ↓ alternating determinant
globalna zeta warstwy
```

Formalnie dla dwóch rodziców nie otrzymujemy wyłącznie sumy:

\[
H(A\times B)\neq H(A)\oplus H(B).
\]

Powstają człony mieszane:

\[
H^k(A\times B)=\bigoplus_{{i+j=k}}H^i(A)\otimes H^j(B).
\]

To one są pamięcią relacji. Po skonsolidowaniu pełny wynik może zostać użyty jako wejście dokładnie tej samej reguły na następnym poziomie.

Dlatego zaktualizowana geneza MRK brzmi:

\[
\boxed{
\text{{komórka}}
=
\text{{lokalna pamięć}}
+
\text{{pamięci relacji konieczne do jej przyszłego składania}}
}
\]

A przejście skali nie sumuje poprzednich komórek. Kompiluje ich wspólne relacje do nowego obiektu, który nie mógł powstać w żadnej stronie osobno.

Granica: v0.22 pokazuje ten mechanizm dokładnie w kontrolowanym świecie arytmetycznym nad ciałem skończonym. Nie dowodzi, że każda struktura fizyczna realizuje tę samą genezę.
