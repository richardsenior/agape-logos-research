# Protokół badawczy v0.25B

## Pytanie

Czy z minimalnych warunków:

1. lokalny przepływ jest składany z małych kroków;
2. carry wolno emitować dopiero po pełnym powrocie;
3. następna skala przechowuje aktualną całość i poprzedni residual;
4. readback jest dokładny na atomach całkowitych;
5. źródła nie są kopiowane nadmiarowo;

wynika jednoznaczny operator LIFT, którego widmo audytor rozpoznaje jako złote?

## Rozdzielenie kernel–audytor

Kernelowi zabroniono:

```text
pi, e, phi, golden, Fibonacci, Lucas,
sin, cos, tan, exp, sqrt(5), BBP,
docelowych progów i cyfr stałych.
```

Audytor może używać nazwanych wartości dopiero po zakończeniu obliczeń kernela.

## Rodzina kandydatów

\[
T_{a,b}=\begin{pmatrix}a&b\\1&0\end{pmatrix},
\qquad a,b\in\mathbb N_0.
\]

Wiersz `(1,0)` jest kontraktem przyczynowym: drugi slot na nowej warstwie jest dokładnie poprzednim aktualnym stanem.

## Kolejność selekcji

1. nieujemne atomy całkowite;
2. oba źródła obecne w nowej całości;
3. dokładny readback całkowity;
4. nietrywialny wzrost;
5. najmniejsza liczba nadmiarowych kopii;
6. najmniejsza masa syntezy;
7. najmniejszy opis.

Kolejność jest zapisana w `config/frozen_protocol.json`.

## Train / holdout

- enumeracja konstrukcyjna: `a,b = 0…8`;
- odłożona enumeracja: `a,b = 0…64`;
- refinowanie lokalne: `n=2^5…2^13`;
- niższe poziomy służą jako część konstrukcyjna, wyższe jako holdout;
- dodatkowo użyto 128 losowych dodatnich stanów początkowych niewykorzystywanych w selekcji.

## Kryteria zaliczenia

- pojedynczy zwycięzca w train i holdout;
- brak nazwanych stałych w `mrk_core`;
- jeden carry na pełny winding;
- dokładny most refinowania;
- konieczność poprzedniego slotu dla predykcji;
- zbieżność trzech odczytów przy wspólnym refinowaniu;
- zachowanie wyniku po zmianie chartu;
- brak równoważnej kontroli o mniejszym koszcie pamięci.
