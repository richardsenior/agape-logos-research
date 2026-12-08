# Twierdzenie minimalnego LIFT

Niech:

\[
T_{a,b}=\begin{pmatrix}a&b\\1&0\end{pmatrix},
\qquad a,b\in\mathbb N_0.
\]

Załóżmy:

1. aktualna całość jest zachowana w nowej całości: `a≥1`;
2. poprzedni residual/carry jest zachowany: `b≥1`;
3. przejście ma dokładny readback na kracie całkowitej: `|det T|=1`;
4. spośród praw spełniających 1–3 wybieramy najmniejszą masę syntezy `a+b`.

Ponieważ:

\[
\det T_{a,b}=-b,
\]

warunek 3 wymusza:

\[
b=1.
\]

Warunek 1 daje `a≥1`, a minimalna masa syntezy daje:

\[
a=1.
\]

Zatem jedynym operatorem jest:

\[
\boxed{
T=\begin{pmatrix}1&1\\1&0\end{pmatrix}
}.
\]

Jego wielomian charakterystyczny:

\[
\lambda^2-\lambda-1=0.
\]

Dodatni pierwiastek jest nazwany przez audytora `φ`. Kernel nie potrzebuje tej nazwy ani wartości.

## Znaczenie relacyjne

\[
s_{L+1}=s_L+s_{L-1}
\]

nie jest tutaj wpisanym ciągiem liczbowym. Oznacza:

> nowa całość składa się z jednej zachowanej całości i jednego nieredukowalnego carry poprzedniej relacji.

Dla dużej głębokości:

\[
\frac{s_{L+1}}{s_L}\to\varphi,
\qquad
\frac{s_L}{s_{L+1}}\to\varphi^{-1},
\qquad
\frac{s_{L-1}}{s_{L+1}}\to\varphi^{-2}.
\]

To łączy trzy wcześniejsze lokalizacje: stosunek włókien, widmo pamięci dwuwarstwowej oraz podział preserved/residual.
