# Model formalny v0.26D

## 1. Atom jako rodzina reprezentacji

Dla elementu fizycznego \(a\) nie przyjmujemy jednego wyróżnionego wektora. Obserwujemy cztery lokalne perspektywy:

\[
X_a^{(0)},\quad X_a^{(1)},\quad X_a^{(2)},\quad X_a^{(3)}.
\]

W bramce są to:

1. graniczny kształt konfiguracji elektronowej;
2. odpowiedź energetyczna;
3. geometria i stan skupienia;
4. odpowiedź termiczna oraz elastyczność stanów utlenienia.

Do kernela nie trafiają liczba atomowa, symbol, nazwa, grupa okresowa ani masa atomowa.

## 2. Wzajemny decoder

Na zbiorze wspólnych zdarzeń kalibracyjnych uczymy osobno oba kierunki:

\[
D_{i\to j}:X^{(i)}\to X^{(j)},
\qquad
D_{j\to i}:X^{(j)}\to X^{(i)}.
\]

Żaden kierunek nie jest wpisany jako algebraiczna odwrotność drugiego.

Dla kandydackiego dopasowania \(a\in i\), \(b\in j\) koszt wynosi:

\[
C_{ij}(a,b)=
\widetilde d_j\!\left(D_{i\to j}(X_a^{(i)}),X_b^{(j)}\right)
+
\widetilde d_i\!\left(D_{j\to i}(X_b^{(j)}),X_a^{(i)}\right),
\]

gdzie \(\widetilde d\) jest odpornie znormalizowaną odległością w lokalnym charcie.

Dopasowanie całego holdoutu jest rozwiązaniem zadania przydziału:

\[
\sigma^*=\arg\min_{\sigma\in S_n}
\sum_a C_{ij}(a,\sigma(a)).
\]

## 3. Residual zamkniętej drogi

Dla jednego elementu i pary perspektyw:

\[
\eta_{ij}(a)=\frac12\left[
\frac{\left\|D_{j\to i}D_{i\to j}(X_a^{(i)})-X_a^{(i)}\right\|}{\sqrt{d_i}}
+
\frac{\left\|D_{i\to j}D_{j\to i}(X_a^{(j)})-X_a^{(j)}\right\|}{\sqrt{d_j}}
\right].
\]

Dla pełnej kolejności perspektyw \(\gamma=(0,1,2,3,0)\):

\[
\eta_\gamma(a)=
\frac{\left\|D_{3\to0}D_{2\to3}D_{1\to2}D_{0\to1}(X_a^{(0)})-X_a^{(0)}\right\|}{\sqrt{d_0}}.
\]

Podpis atomopodobny jest rodziną:

\[
\mathcal H(a)=
\left(
\eta_{01},\eta_{02},\eta_{03},
\eta_{12},\eta_{13},\eta_{23},
\eta_{01230},\eta_{02130},\eta_{03210}
\right).
\]

Nie jest to twierdzenie, że atom *jest* tym wektorem. Jest to mierzalny podpis niespójności pozostającej po zamknięciu dróg przez kilka reprezentacji.

## 4. Niezmienniczość reprezentacji

Dla ortogonalnej zmiany chartu:

\[
X^{(i)}\mapsto X^{(i)}Q_i
\]

decoder powinien transformować się kowariantnie:

\[
D'_{i\to j}(xQ_i)=D_{i\to j}(x)Q_j.
\]

Normy residuali zamkniętych dróg pozostają wtedy niezmienione. W bramce maksymalna różnica numeryczna wyniosła około \(2.96\cdot10^{-9}\).

## 5. Audyt powłok

Po zamrożeniu modelu liczby atomowe są otwierane wyłącznie audytorowi. Elementy porządkujemy według \(Z\), a na granicy \(Z\to Z^+\) mierzymy:

\[
J_Z=\left\|\widehat{\mathcal H}(Z^+)-\widehat{\mathcal H}(Z)\right\|,
\]

gdzie daszek oznacza standaryzację na zbiorze kalibracyjnym.

Testowany jest średni skok dla:

\[
Z\in\{2,10,18,36,54,86\}
\]

wobec losowych zbiorów sześciu granic.

## 6. Znaczenie wyniku

Zaliczenie ślepego dopasowania oznacza:

\[
\boxed{
\text{ten sam atom może zostać operacyjnie rozpoznany jako zgodna klasa kilku fizycznych reprezentacji.}
}
\]

Nie oznacza:

\[
\boxed{
\text{wyprowadzenia }Z\text{ z pierwszych zasad ani utożsamienia holonomii z ontologią atomu.}
}
\]
