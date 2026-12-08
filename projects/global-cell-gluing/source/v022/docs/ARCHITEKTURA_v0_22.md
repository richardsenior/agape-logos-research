# Architektura formalna v0.22

## 1. Lokalna komórka

Dla komórki c observer kompiluje z kolejnych zliczeń relacyjny ślad:

\[
u_c(n)=q^n+1-N_c(n)=\operatorname{Tr}(F_c^n).
\]

Minimalna pamięć:

\[
\mathcal M_c=(F_c,G_c),
\quad
F_c^TG_cF_c=qG_c,
\quad G_c>0.
\]

## 2. Komórka relacyjna

Dla podzbioru rodziców S:

\[
F_S=\bigotimes_{c\in S}F_c,
\quad
G_S=\bigotimes_{c\in S}G_c.
\]

\[
\operatorname{Tr}(F_S^n)=\prod_{c\in S}\operatorname{Tr}(F_c^n).
\]

Ta pamięć nie jest sumą pamięci rodziców.

## 3. Rekurencyjny glue

Każda lokalna komórka ma warstwy:

\[
H^0=(1),\quad H^1=(F_c),\quad H^2=(q).
\]

Złożenie dwóch pamięci:

\[
H^k(A\otimes B)=\bigoplus_{i+j=k}H^i(A)\otimes H^j(B).
\]

Ten sam operator jest stosowany ponownie do wyniku.

## 4. Globalna zeta

\[
Z_X(T)=\prod_k\det(I-TF_k)^{(-1)^{k+1}}.
\]

## 5. Polaryzacja

Po normalizacji wagi k:

\[
U_k=q^{-k/2}F_k,
\qquad
U_k^TG_kU_k=G_k,
\qquad G_k>0.
\]

Dodatniość wymusza \(|\lambda(U_k)|=1\), zatem \(|\lambda(F_k)|=q^{k/2}\).

## 6. Granica klasycznej RH

Dla \(\xi(s)\) dualność jest znana, lecz kernel v0.22 nie konstruuje globalnej dodatniej formy Weila na pełnej przestrzeni funkcji testowych. Status pozostaje `NO_GLOBAL_POLARIZATION_CERTIFICATE`.
