# Pierwsze jako adresy operatorów

## `1`

`1` jest jednostką, nie liczbą pierwszą:

\[
1\cdot n=n.
\]

W języku pełni rolę `UNIT_ENVIRONMENT_ROOT`: neutralnego początku i tożsamości kompozycji.

## `P2`

Pierwszym nietrywialnym operatorem rejestru jest:

\[
P_2=d:C^0\to C^1.
\]

Na grafie bierze wartości na węzłach i zwraca różnice na krawędziach:

\[
(dx)_e=x_{\mathrm{head}(e)}-x_{\mathrm{tail}(e)}.
\]

Kanoniczny renderer nazywa go:

```text
różnica / gradient
```

Nazwa wynika z matematycznej sygnatury, nie z częstości słowa w korpusie.

## `P3`

Drugi operator:

\[
P_3=d^*:C^1\to C^0
\]

zbiera relacje krawędziowe z powrotem do węzłów. Jego rola to:

```text
pomiędzy / pośredniczenie / zwrot relacji
```

## `6=2·3`

Faktoryzacja przechowuje tylko inwentarz:

\[
\{P_2,P_3\}.
\]

Istnieją dwa legalne programy:

\[
P_3\circ P_2=d^*d=L_0:C^0\to C^0,
\]

oraz

\[
P_2\circ P_3=dd^*=L_1:C^1\to C^1.
\]

Dlatego nagie `6` ma `ROUTE`.

Dla jawnego programu na węzłach:

\[
\dot x=-L_0x
\]

otrzymujemy:

\[
\frac{d}{dt}\frac12\|x\|^2
=-x^TL_0x
=-\|dx\|^2\le0.
\]

Dopiero pełny pakiet:

```text
6
+ kolejność P3 po P2
+ nośnik C0
+ gradient-flow runtime
```

ma certyfikowany readback `STABILIZATION`.

## `4=2²` i `16=2⁴`

Nie wolno automatycznie czytać wykładnika jako kompozycji. `P2` kończy w `C1`, a następny `P2` oczekuje `C0`, więc zwykłe `P2∘P2` nie jest dobrze typowane.

Wykładnik może oznaczać:

```text
krotność
iterację z adapterem
harmoniczną
głębokość rafinacji
liczbę użyć w prime ledgerze
```

Dlatego `Co znaczy 16?` zwraca `ROUTE` i listę brakujących rozróżnień.

## Generalny algorytm dla liczby `n`

1. Rozłóż `n` na pierwsze.
2. Pobierz typowane operatory przypisane tym pierwszym.
3. Wygeneruj różne uporządkowania bez powtórzeń.
4. Odrzuć kompozycje źle typowane.
5. Zastosuj kontrakt nośnika, środowiska i runtime'u.
6. Oblicz certyfikaty i inwarianty.
7. Jeżeli pozostaje jeden zgodny readback — `PASS`.
8. Jeżeli pozostaje kilka — `ROUTE`.
9. Jeżeli nie pozostaje żaden — `BLOCK`.

W ten sposób nie wymyślamy ręcznie nazwy każdej liczby złożonej. Nazwa jest rendererem dobrze typowanego programu i jego skutku.
