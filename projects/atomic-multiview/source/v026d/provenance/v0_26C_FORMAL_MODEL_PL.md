# Model formalny v0.26C

## 1. Cztery lokalne perspektywy

Dla uczestnika o lokalnym adresie `n` mamy cztery reprezentacje głębokości:

\[
X_K(n),\qquad K\in\{1,2,3,4\}.
\]

Każda głębsza reprezentacja jest przenoszona do odziedziczonego chartu `K1` przez niezależnie dopasowaną mapę ortogonalno-afiniczną:

\[
\widetilde X_K(n)=D_{K\to1}X_K(n).
\]

Adres `n` nie jest tożsamością. Jest lokalną etykietą uczestnika w jednym atlasie.

## 2. Endogeniczne odkrywanie krawędzi

Uczestnik jest reprezentowany wspólnie przez:

\[
Y(n)=\mathcal N\bigl[
\widetilde X_1(n)\oplus
\widetilde X_2(n)\oplus
\widetilde X_3(n)\oplus
\widetilde X_4(n)
\bigr].
\]

Kandydacka krawędź `i—j` istnieje, gdy uczestnicy są wzajemnymi sąsiadami `kNN` w reprezentacji `Y`.

Dla krawędzi liczymy cztery odległości perspektywiczne:

\[
d_K(i,j)=1-\langle \widetilde X_K(i),\widetilde X_K(j)\rangle.
\]

Krawędź zostaje zachowana, jeśli:

\[
\operatorname{CV}
\left(
 d_1,d_2,d_3,d_4
\right)
\leq\tau.
\]

Parametry `k` i `τ` wybiera zamrożona reguła bez dostępu do informacji atomowej. W tej bramce wybrano:

\[
\boxed{k=24,\qquad\tau=0.70.}
\]

## 3. Lokalna przestrzeń styczna

Każda perspektywa jest regularizowana do sześciowymiarowej przestrzeni PCA. W otoczeniu uczestnika `i` powstaje lokalna macierz kowariancji relacji z odkrytymi sąsiadami.

Rząd lokalnego włókna jest wybierany przez najmniejszą liczbę osi spełniającą:

\[
\operatorname{median}(EV_r)\geq0.90,
\qquad
q_{0.10}(EV_r)\geq0.80.
\]

Wynik:

\[
\boxed{r=3.}
\]

Dla każdej perspektywy i uczestnika otrzymujemy lokalną ramę:

\[
F_K(i)\in\mathbb R^{36\times3}.
\]

## 4. Transport relacyjny

Transport po krawędzi uczestników w perspektywie `K`:

\[
Q_{i\to j}^{K}
=
\operatorname{Polar}_{SO(3)}
\left[
F_K(j)^TF_K(i)
\right].
\]

Zmiana perspektywy tego samego uczestnika:

\[
A_i^{K\to L}
=
\operatorname{Polar}_{SO(3)}
\left[
F_L(i)^TF_K(i)
\right].
\]

Droga odwrotna jest sparowanym transportem transponowanym.

## 5. Plaquette dwóch uczestników i dwóch perspektyw

Zamknięta droga:

\[
(i,K)
\to(j,K)
\to(j,L)
\to(i,L)
\to(i,K)
\]

ma holonomię:

\[
\boxed{
H_{ij}^{K,L}
=
\left(A_i^{K\to L}\right)^T
\left(Q_{i\to j}^{L}\right)^T
A_j^{K\to L}
Q_{i\to j}^{K}.
}
\]

Jej klasę sprzężenia w `SO(3)` wyznacza kąt:

\[
\boxed{
\chi(H)=
\arccos
\left(
\frac{\operatorname{tr}H-1}{2}
\right).
}
\]

Kąt nie zależy od lokalnego obrotu ramy, punktu startowego pętli ani odwrócenia orientacji drogi.

## 6. Pełna pętla czterech perspektyw

Główna droga bramki:

\[
(i,K_1)
\to(j,K_1)
\to(j,K_2)
\to(j,K_3)
\to(j,K_4)
\to(i,K_4)
\to(i,K_3)
\to(i,K_2)
\to(i,K_1).
\]

Jej holonomia:

\[
H_{ij}^{1234}=E_8E_7\cdots E_2E_1.
\]

Zmiana kolejności perspektyw daje na ogół inną holonomię:

\[
H_{ij}^{1234}\neq H_{ij}^{1324}.
\]

Kolejność przejścia jest więc pamięcią relacji.

## 7. Atomopodobny niezmiennik

Dla uczestnika `i` definiujemy skończony podpis:

\[
\boxed{
\mathcal A_i=
\left(
\overline\chi_i^{12},
\overline\chi_i^{13},
\overline\chi_i^{14},
\overline\chi_i^{23},
\overline\chi_i^{24},
\overline\chi_i^{34},
\overline\chi_i^{1234}
\right),
}
\]

czyli średnie kąty zamkniętych dróg incydentnych z uczestnikiem.

`A_i` jest niezmiennikiem strukturalnym względem:

- zmiany nazw uczestników;
- lokalnych obrotów ram (`gauge`);
- wyboru punktu początkowego tej samej pętli;
- odwrócenia orientacji, które zamienia `H` na `H^{-1}`.

W tej bramce słowo „atomopodobny” oznacza wyłącznie, że jest to minimalny, rozpoznawalny token zamkniętej relacji. Nie oznacza jeszcze pierwiastka chemicznego.

## 8. Audyt fizycznej identyfikacji atomowej

Po zamrożeniu grafu, ram i holonomii wykonywane są dwa testy:

1. czy górny decyl `\overline\chi^{1234}` wyróżnia prawdziwe domknięcia:

\[
2,10,18,36,54,86,118;
\]

2. czy odkryte krawędzie wzbogacają ścieżki:

\[
Z\to Z+1\to Z+2\to\cdots.
\]

Oba testy pozostały negatywne. Dlatego strukturalny niezmiennik nie został utożsamiony z fizycznym atomem.
