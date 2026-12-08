# Exact Euler — domknięcie przez support-exact cover na rodzinach z unii obserwatorów

## 1. Problem

Wcześniejsza przeszkoda przy `N=500k` nie wynika z braku exact Eulera, tylko z użycia zbyt restrykcyjnej klasy rodzin:
- tylko rodziny wspólne wszystkim obserwatorom,
- bez wymuszenia zerowania prime'ów spoza aktualnego supportu.

Matematycznie należy rozwiązywać nie równanie `B x = 1` na samym target support, tylko układ

```math
B_{\mathrm{all}} x = y_P,
```

gdzie `y_P(p)=1` dla prime'ów z target supportu `P`, a `y_P(p)=0` dla wszystkich innych prime'ów pojawiających się w wyjściach kandydackich rodzin.

To jest dokładnie warunek **support-exact**: wybrane rodziny mają dawać dokładnie target Euler, bez nadliczeń na zewnątrz.

## 2. Ścisłe twierdzenie skończone

Niech `Q` będzie skończonym zbiorem rodzin, a dla każdej rodziny `q` niech
```math
S(q)=\{p \text{ prime}: b_q(p)>0\}
```
będzie zbiorem jej strict-prime outputs.

Dla skończonego target supportu `P` definiujemy wektor
```math
y_P(p)=\begin{cases}1,& p\in P\\ 0,& p\notin P.\end{cases}
```

Jeśli istnieje `x_q\ge 0` takie, że
```math
\sum_{q\in Q} b_q(p)\,x_q = y_P(p)\qquad \text{dla każdego prime }p\in \bigcup_{q\in Q}S(q),
```
to zachodzi dokładna tożsamość
```math
\prod_{q\in Q} F_q(s)^{x_q} = \prod_{p\in P}(1-p^{-s})^{-1},\qquad F_q(s)=\prod_{p}(1-p^{-s})^{-b_q(p)}.
```

Dowód jest elementarny: po zebraniu wykładników przy każdym `(1-p^{-s})` dostajemy dokładnie `y_P(p)`.

## 3. Wynik na aktualnych danych

Na danych `common_prime_family_variants.csv` dla rodziny low-def obserwatorów `O0,O2,O4` support-exact cover istnieje dla każdego badanego `N` od `50k` do `500k`.

|      N |   target_support_size |   candidate_family_count |   all_prime_rows | support_exact_cover_exists   |   l1_cover_size | target_primes                                      | extra_prime_rows   |
|-------:|----------------------:|-------------------------:|-----------------:|:-----------------------------|----------------:|:---------------------------------------------------|:-------------------|
|  50000 |                     8 |                        9 |                8 | True                         |               6 | [3, 5, 7, 11, 19, 23, 31, 43]                      | []                 |
|  75000 |                     9 |                       10 |                9 | True                         |               7 | [3, 5, 7, 11, 19, 23, 29, 31, 43]                  | []                 |
| 100000 |                     9 |                       10 |                9 | True                         |               7 | [3, 5, 7, 11, 19, 23, 29, 31, 43]                  | []                 |
| 125000 |                     9 |                       10 |                9 | True                         |               7 | [3, 5, 7, 11, 19, 23, 29, 31, 43]                  | []                 |
| 150000 |                    11 |                       12 |               12 | True                         |               8 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61]          | [157]              |
| 200000 |                    11 |                       13 |               12 | True                         |               8 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61]          | [157]              |
| 250000 |                    11 |                       13 |               12 | True                         |               8 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61]          | [157]              |
| 300000 |                    12 |                       14 |               13 | True                         |               9 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61, 149]     | [157]              |
| 350000 |                    12 |                       14 |               13 | True                         |               9 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61, 149]     | [157]              |
| 400000 |                    12 |                       15 |               13 | True                         |               8 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61, 149]     | [157]              |
| 450000 |                    12 |                       16 |               14 | True                         |               8 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 61, 149]     | [157, 163]         |
| 500000 |                    13 |                       18 |               16 | True                         |               9 | [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 47, 61, 149] | [59, 157, 163]     |

Najmocniejszy punkt: przy `N=500k` wcześniejsza "bifurkacja 47" znika po przejściu do support-exact cover.

Wybrany cover dla `N=500k`:

| family            |   coeff | strict_prime_outputs   |   K |
|:------------------|--------:|:-----------------------|----:|
| (-1, 2, 3, 6)     |       1 | [11, 23]               |  12 |
| (-2, 3, 6, 7)     |       1 | [19]                   |  18 |
| (-1, 2, 6, 11)    |       1 | [3]                    |  20 |
| (-2, 3, 10, 15)   |       1 | [7, 43]                |  30 |
| (-3, 8, 8, 21)    |       1 | [5]                    |  40 |
| (-6, 10, 15, 19)  |       1 | [31]                   |  50 |
| (-8, 13, 21, 24)  |       1 | [37, 61]               |  66 |
| (-10, 18, 23, 27) |       1 | [47]                   |  78 |
| (-4, 5, 36, 45)   |       1 | [29, 149]              |  90 |

To daje dokładnie target support

`P_500k = [3, 5, 7, 11, 19, 23, 29, 31, 37, 43, 47, 61, 149]`

i jednocześnie zeruje nadmiarowe prime'y
`[59, 157, 163]`.

Kluczowe korekty względem poprzedniego podejścia:

- dla `47` wybieramy czystą rodzinę `(-10,18,23,27) -> {47}` zamiast `(-6,11,15,26) -> {47,59}`,
- dla pary `{29,149}` wybieramy wspólną rodzinę `(-4,5,36,45) -> {29,149}`, co zmniejsza minimalny cover z `9` do `8` już od `N=400k`.

## 4. Co to znaczy matematycznie

Exact Euler nie powinien być zamykany na poziomie "rodzin wspólnych wszystkim obserwatorom", tylko na poziomie

1. unii rodzin z klasy równoważnych obserwatorów,
2. warunku support-exact (brak nadliczeń prime'ów spoza target supportu),
3. minimalnego dodatniego coveru.

W tej wersji most do exact Eulera jest wyraźnie mocniejszy niż wcześniej:

```math
\prod_{q\in Q_{\mathrm{supp}}(P)} F_q(s)^{x_q} = \prod_{p\in P}(1-p^{-s})^{-1}
```

dla wszystkich badanych skończonych supportów `P=P_N`.

## 5. Czego jeszcze brakuje do pełnego exact Eulera

Pozostaje już nie algebra skończona, tylko granica `N→∞`:

- trzeba pokazać, że supporty `P_N` rosną do pełnego zbioru prime'ów,
- trzeba pokazać stabilizację / zwartość support-exact coverów,
- trzeba przejść z produktów skończonych do nieskończonego produktu absolutnie zbieżnego dla `Re(s)>1`.

Czyli algebra exact Eulera na skończonych supportach jest teraz domknięta; otwarta pozostaje granica i kompletność.