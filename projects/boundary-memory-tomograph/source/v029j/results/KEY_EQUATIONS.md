# Kluczowe równania — MRK v0.29J

## Nieznana inwolucja małej domeny

Dla odkrytej pary anonimowych portów \((i,j)\):

\[
J_{ij}e_i=e_j,\qquad J_{ij}e_j=e_i,\qquad J_{ij}^2=I.
\]

Dopiero po odkryciu \(J_{ij}\) rodzą się role:

\[
P_{ij}^{+}=\frac{I+J_{ij}}2,\qquad P_{ij}^{-}=\frac{I-J_{ij}}2,
\]
\[
c_{ij}=\frac{e_i+e_j}{\sqrt2},\qquad d_{ij}=\frac{e_i-e_j}{\sqrt2}.
\]

## Pojedyncza chwila ukrywa domenę

\[
\alpha^2c_{ij}c_{ij}^{*}+\alpha^2d_{ij}d_{ij}^{*}
=\alpha^2(e_ie_i^{*}+e_je_j^{*}).
\]

Wyrazy krzyżowe kasują się. Dla dalszych lagów, gdy \(r_+\ne r_-\):

\[
M_k^{(ij)}=\alpha^2r_+^{k-1}c_{ij}c_{ij}^{*}+\alpha^2r_-^{k-1}d_{ij}d_{ij}^{*},
\]
\[
(M_k^{(ij)})_{ij}=\frac{\alpha^2}{2}\left(r_+^{k-1}-r_-^{k-1}\right).
\]

Tożsamość pary jest widoczna w historii różnicy i części wspólnej, nie w pojedynczej fotografii.

## Odpowiedź brzegowa i publiczna pamięć

\[
h_{k+1}=Rh_k+B^\top u_k,\qquad y_k=Du_k+Bh_k,
\]
\[
M_0=D,\qquad M_k=BR^{k-1}B^\top\quad(k\ge1).
\]

Tomograf widzi \(M_ku\), nie macierze \(B,R,H=I-R\).

\[
\mathcal H_q=\begin{pmatrix}M_1&M_2&\cdots\\M_2&M_3&\cdots\\\vdots&\vdots&\ddots\end{pmatrix},
\qquad r_{\partial}=\operatorname{rank}\mathcal H_q.
\]

## Dziedziczenie tożsamości przez większą skalę

\[
\Delta_{2\to4}=\sum_{k=1}^{8}\operatorname{Sym}\left(M_k^{(4)}-M_k^{(2)}\right).
\]

Brak istotnego ujemnego kierunku w przyroście jest użytym certyfikatem, że większa domena rozszerza pamięć wcześniejszej zamiast ją zastępować.

## Dwie rodziny jako para pochodna

Po dodatniej diagonalnej zmianie gauge’u:

\[
\begin{pmatrix}A_{k+1}\\B_{k+1}\end{pmatrix}
\approx\begin{pmatrix}a&-b\\b&a\end{pmatrix}\begin{pmatrix}A_k\\B_k\end{pmatrix}.
\]

Dla \(z_k=A_k+iB_k\):

\[
z_{k+1}\approx(a+ib)z_k=re^{i\theta}z_k.
\]

\[
A_{k+1}-aA_k\approx-bB_k,\qquad B_{k+1}-aB_k\approx bA_k.
\]

W granicy małego kroku:

\[
\dot A=-\gamma A-\omega B,\qquad \dot B=\omega A-\gamma B.
\]

\[
A_{k+1}^2+B_{k+1}^2\approx r^2(A_k^2+B_k^2).
\]

Stabilny jest relacyjny ruch obu stron, nie bezruch jednej.

## Pochodna to więcej niż korelacja

\[
(\operatorname{tr}T)^2-4\det T<0,
\]

oraz po gauge’u:

\[
T_{11}\approx T_{22},\qquad T_{12}\approx-T_{21}.
\]

Obie rodziny muszą też mieć niezaniedbywalny udział i zachować partycję przy zmianie skali.

## Aktywne rozcinanie hipotez

\[
(8-1)!!=105,
\qquad 105\rightarrow15\rightarrow3\rightarrow1.
\]

Po czterech mikrodomenach pozostają trzy podziały \(2+2\); jeden zacisk makro wybiera \(3\to1\).

## Publiczna równoważność

Dwie prywatne realizacje są tym samym obiektem brzegowym, jeśli wszystkie legalne sondy i interwencje dają tę samą rodzinę \(\{M_{s,k}^{(J)}\}\).
