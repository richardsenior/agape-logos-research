# Warstwowy kompilator: prefiks i lokalne modyfikatory

## Konstrukcja

Bazowa sekcja:

\[
D_0(x)=Ax+b.
\]

Pierwszy residual rodzi lokalny modyfikator:

\[
S_X^{(a)}(u,v)=(u+a v^2,v),
\qquad a=1/2.
\]

\[
D_1=S_X^{(1/2)}\circ D_0.
\]

Drugi residual rodzi:

\[
S_Y^{(b)}(u,v)=(u,v+b u^2),
\qquad b=-1/3.
\]

\[
D_2=S_Y^{(-1/3)}\circ D_1.
\]

## Prefiks nie jest przepisywany

Każda warstwa zapisuje digest kompilatora przed i po rozszerzeniu. Nowa reguła może zostać dopisana po stronie `POST` albo `PRE`, ale certyfikowany prefiks pozostaje dosłownie składnikiem nowej funkcji.

## Kolejność jest pamięcią

\[
S_Y\circ S_X\neq S_X\circ S_Y.
\]

Stos nie jest zbiorem reguł. Jest uporządkowaną historią ich narodzin.

## Wersjonowanie

Zmiana współczynnika najgłębszej warstwy nie zmienia niższych digestów. Powstaje:

```text
REOPEN_MODIFIER_LAYER_VERSION
```

Stara wersja pozostaje w relacyjnym escrow.
