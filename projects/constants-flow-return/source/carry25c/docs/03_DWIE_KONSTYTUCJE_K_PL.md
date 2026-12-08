# Dwie konstytucje wielokrotności k

## 1. Niezależny rząd predykcyjny

Jeżeli istnieje `k` niezależnych carry, stan musi mieć co najmniej `k+1` współrzędnych:

\[
(C,R_1,\ldots,R_k).
\]

Minimalny source-once LIFT FIFO:

\[
C'=C+\sum_{j=1}^{k}R_j,
\qquad
(R_1',\ldots,R_k')=(C,R_1,\ldots,R_{k-1}).
\]

Dla każdego `k`:

\[
|\det T_k|=1.
\]

LIFT jest więc automorfizmem pełnej kraty.

## 2. Skumulowana krotność jednego carry

Dwuslotowe prawo:

\[
\widetilde T_k=
\begin{pmatrix}1&k\\1&0\end{pmatrix}
\]

ma:

\[
\det\widetilde T_k=-k.
\]

Dla `k>1` jest odwracalne na własnym obrazie, lecz obraz jest podkratą indeksu `k`. Potrzebny jest warunek:

\[
C'-C\equiv0\pmod k.
\]

Bez znacznika kongruencji nie jest to automorfizm całej kraty.

## 3. Nie wolno mieszać tych przypadków

- `k` niezależnych różnic wymaga zwiększenia wymiaru pamięci;
- `k` identycznych kopii jednej różnicy może pozostać w dwóch slotach, ale tworzy podkratę;
- wiele kopii aktualnej całości odpowiada jeszcze innej rodzinie `[[a,1],[1,0]]`.

Wielokrotność, rząd i liczba kopii są trzema różnymi pojęciami.
