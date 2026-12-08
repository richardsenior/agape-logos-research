# Kluczowe równania — MRK BOUNDARY-ONLY ACTIVE MEMORY TOMOGRAPH v0.29I

## 1. Ukryte wnętrze, którego tomograf nie otrzymuje

Dla skali `s` prywatna realizacja liniowa ma postać

\[
h_{k+1}=R_s h_k+B_s^\top u_k,
\qquad
y_k=D_su_k+B_sh_k,
\]

przy czym \(\rho(R_s)<1\). W tej bramce \(H_s=I-R_s\), lecz ani \(B_s\), ani \(H_s\) nie są wejściem ewaluatora.

## 2. Jedyne obserwowane obiekty

Odpowiedź impulsowa portu:

\[
M_{s,0}=D_s,
\qquad
M_{s,k}=B_sR_s^{k-1}B_s^\top,\quad k\ge1.
\]

Końcowy błysk, czyli odpowiedź zerowej częstotliwości:

\[
G_s
=D_s+\sum_{k\ge1}M_{s,k}
=D_s+B_s(I-R_s)^{-1}B_s^\top
=D_s+B_sH_s^{-1}B_s^\top.
\]

Kilka różnych pamięci może mieć dokładnie ten sam \(G_s\).

## 3. Rekonstrukcja operatorów wyłącznie przez sondy brzegowe

Dla wybranego kwartetu sond

\[
U=[u_1\;u_2\;u_3\;u_4]
\]

i zmierzonych odpowiedzi

\[
Y_{s,k}=[M_{s,k}u_1\;\cdots\;M_{s,k}u_4]
\]

otrzymujemy

\[
\boxed{M_{s,k}=Y_{s,k}U^{-1}.}
\]

W bramce algorytm sam wybrał bazę

\[
\{c_A,d_A,c_B,d_B\}.
\]

## 4. Część wspólna i różnica każdej rodziny

Dla rodziny A:

\[
c_A=\frac{e_{A1}+e_{A2}}{\sqrt2},
\qquad
d_A=\frac{e_{A1}-e_{A2}}{\sqrt2}.
\]

Analogicznie dla B:

\[
c_B=\frac{e_{B1}+e_{B2}}{\sqrt2},
\qquad
d_B=\frac{e_{B1}-e_{B2}}{\sqrt2}.
\]

Pełna publiczna pamięć nie jest samą sumą kanałów wspólnych. Jest tensorem bloków

\[
\boxed{
\mathcal M_{s,k}^{\alpha\beta}
=P_\alpha M_{s,k}P_\beta,
\qquad
\alpha,\beta\in\{A_c,A_d,B_c,B_d\}.
}
\]

Usunięcie części wspólnej albo różnicowej może skleić odmienne genealogie i obniżyć obserwowany rząd pamięci.

## 5. Minimalna pamięć dostępna na brzegu

Z parametrów Markowa budujemy blokową macierz Hankela

\[
\mathcal H_s^{(q)}=
\begin{pmatrix}
M_{s,1}&M_{s,2}&\cdots&M_{s,q}\\
M_{s,2}&M_{s,3}&\cdots&M_{s,q+1}\\
\vdots&\vdots&\ddots&\vdots\\
M_{s,q}&M_{s,q+1}&\cdots&M_{s,2q-1}
\end{pmatrix}.
\]

Minimalny rząd realizacji brzegowej wynosi

\[
\boxed{r_s=\operatorname{rank}\mathcal H_s.}
\]

Profil

\[
(r_1,r_2,\ldots,r_S)
\]

jest minimalną genealogią pamięci widoczną z wielu skal. Nie jest nazwanym drzewem prywatnych gałęzi.

## 6. Równoważność końcowego błysku

Dwie genealogie są nierozróżnialne z samego błysku, gdy

\[
G_L^{(i)}=G_L^{(j)}.
\]

Mogą jednak różnić się przez

\[
M_{L,k}^{(i)}\ne M_{L,k}^{(j)},
\]

profil skali

\[
r_s^{(i)}\ne r_s^{(j)},
\]

albo odpowiedź na interwencję.

## 7. Minimalny zestaw interwencji

Niech \(Y_i(q,J)\) będzie odpowiedzią genealogii `i` na sondę `q` po interwencji `J`. Szukamy

\[
\boxed{
\mathcal J^*
=\arg\min_{\mathcal J}|\mathcal J|
}
\]

przy warunku

\[
\forall i\ne j\quad
\exists J\in\mathcal J,\;q:
\|Y_i(q,J)-Y_j(q,J)\|>\varepsilon.
\]

Interwencja jest konieczna, jeżeli należy do przecięcia wszystkich minimalnych zbiorów \(\mathcal J^*\).

## 8. Publiczna klasa równoważności

Jeśli

\[
Y_i(q,J)=Y_j(q,J)
\]

dla każdej dopuszczalnej skali, sondy, czasu i interwencji, to

\[
\boxed{i\sim_{\partial,\mathcal J}j.}
\]

Tomograf może wtedy uczciwie zwrócić tylko klasę ilorazową. Odtworzenie prywatnych nazw gałęzi byłoby nieidentyfikowalne.

## 9. Drabina obserwowalności

\[
\boxed{
\text{błysk}
\prec
\text{dynamika brzegowa}
\prec
\text{wiele skal}
\prec
\text{interwencje}
\prec
\text{klasa równoważności}.
}
\]

Każdy kolejny poziom może rozdzielić genealogie sklejone na poprzednim, ale nawet pełna rodzina dopuszczalnych interwencji nie musi odsłonić absolutnego wnętrza.
