# Audyt linii Genesis → π, e, φ

## Cel audytu

Sprawdzono wcześniejsze rozmowy i artefakty pod kątem dwóch pytań:

1. gdzie słowo **Genesis** oznaczało rzeczywisty minimalny warunek narodzin struktury, a gdzie tylko nazwę gotowego stosu warstw;
2. czy stałe `π`, `e` i złota proporcja rzeczywiście wyłaniały się bez wpisania ich wartości, czy były wcześniej zaszyte w źródle, końcu przedziału, funkcji BBP, regule fazowej albo affine midpoint.

Zastosowano ostrą klasyfikację:

- `KEEP` — wynik wychodzi z krótszego prawa i ma niezależnego świadka;
- `PARTIAL_ONLY` — struktura jest cenna, ale stała lub jej klasa była częściowo znana;
- `CODEC_ONLY` — obiekt może kodować lub adresować, lecz nie jest źródłem stałej;
- `REJECT_AS_GENESIS` — wynik był wpisany w definicję albo parametry;
- `OPEN` — nie znaleziono wcześniejszego czystego wyłonienia.

## 1. Dwa wcześniejsze znaczenia „Genesis”

### 1.1. Water Genesis Stack

W rozmowach z czerwca `WATER GENESIS STACK` oznaczał kompilację kolejnych poziomów:

```text
cząstki / atomy
→ wodór
→ most tlenowy
→ H₂O
→ wiązanie wodorowe
→ sieć wody
```

Był to ważny **kompilator warstw**, ale nie minimalny zalążek. Korzystał już z gotowych praw atomowych i parametrów fizycznych. W `v0.26A` zachowujemy jego ideę portowego przejścia `G3→L1`, lecz nie traktujemy go jako ontologicznego Genesis.

Klasyfikacja: `KEEP_AS_STACK_PATTERN`, nie `GENESIS_CORE`.

### 1.2. Komórka Genesis

W późniejszej linii MRK wyłonił się ostrzejszy warunek:


a) zewnętrzny readback wraca do tożsamości,

\[
\pi(H)=I,
\]

b) wewnętrzna historia nie jest zerowa,

\[
H\neq I.
\]

To rozdziela:

- pusty powrót, który niczego nie pamięta;
- narodziny nowej komórki, która z zewnątrz jest zamknięta, lecz wewnątrz zachowuje winding, kolejność albo holonomię.

To jest zachowane w `v0.26A` jako certyfikat Genesis:

```text
external return = identity
internal orbit = więcej niż jeden stan
winding = nonzero
```

Klasyfikacja: `KEEP`.

## 2. Audyt π

### 2.1. BBP/π jako alfabet

W wielu wcześniejszych eksperymentach używano cyfr π albo BBP jako lokalnego alfabetu, adresu, sterowania przejściem lub mikro-fazy. To może być dobry kodek, lecz nie jest wyłonieniem π:

- BBP już wskazuje konkretną stałą;
- cyfry są pobierane z uprzednio wybranego źródła;
- wynik może pokazywać własności kodowania, nie genezę stałej.

Klasyfikacja: `CODEC_ONLY`.

### 2.2. Szew `[0,π]` w v0.6

W konstrukcji szwu:

- warstwy czwórkowe były generowane bez użycia kolejnych cyfr do pozycjonowania zdarzeń;
- jednak globalny koniec przedziału `π` był znany;
- na skończonej głębokości inne liczby z tym samym prefiksem czwórkowym były nierozróżnialne.

Sam raport v0.6 uczciwie stwierdzał, że nie wykazano ontologicznego powstania π.

Klasyfikacja: `PARTIAL_ONLY`.

### 2.3. Czyste wyłonienie w v0.26A

W nowej bramce nie podano kąta ani okresu. Przeszukano wszystkie macierze `2×2` o współczynnikach `{-1,0,1}` i wybrano najtańszy operator, który:

1. zachowuje normę;
2. zachowuje orientację;
3. nie jest tożsamością ani samym półobrotem;
4. z jednego kierunku tworzy dwie niezależne osie;
5. ma skończony powrót.

Wyłoniła się klasa:

\[
J=
\begin{pmatrix}
0&-1\\
1&0
\end{pmatrix},
\qquad
J^2=-I,
\qquad
J^4=I.
\]

Następnie zbudowano ciągły przepływ `exp(tJ)` szeregiem macierzowym i znaleziono jego pierwszy dodatni powrót do `I`. Połowa okresu dała:

\[
3.141592653589794.
\]

Niezależny świadek — ekstrapolowany iloczyn Wallisa — dał:

\[
3.1415926531972147.
\]

Generator nie zawiera `math.pi`, `numpy.pi` ani dziesiętnej wartości π.

Klasyfikacja: `KEEP`, z granicą: minimalność języka przeszukiwania jest wyborem modelu.

## 3. Audyt e

Nie znaleziono wcześniejszego artefaktu, w którym liczba Eulera byłaby czysto wyłoniona i jednocześnie miała drugi niezależny świadek. W poprzednich rozmowach `e` występowało głównie jako:

- gotowa funkcja wykładnicza;
- symbol ciągłego wzrostu;
- składnik fazy `e^{ix}`;
- element już przyjętego formalizmu.

Klasyfikacja wcześniejszej linii: `OPEN`.

W `v0.26A` liczba pojawia się jako niezmiennik wielokrotnego, coraz drobniejszego samoskładania:

\[
E_n=\left(1+\frac1n\right)^n.
\]

Dla `n=500000`:

\[
E_n=2.718279110260366.
\]

Niezależny świadek jest kompilowany z silni i dodawania:

\[
\sum_{k=0}^{20}\frac1{k!}
=2.7182818284590455.
\]

Klasyfikacja: `KEEP`.

## 4. Audyt złotej proporcji

### 4.1. Przypadki wpisane

W starszym pliku `mrk_dna_v0_23_singlefile.py` tryb `phi_inv2` jawnie wykonywał:

```text
phi = 0.5 * (1 + sqrt(5))
return 1/(phi*phi)
```

oraz zawierał dziesiętny fallback. To nie jest wyłonienie.

Klasyfikacja: `REJECT_AS_GENESIS`.

### 4.2. Literalne bity φ

Audyt „złotego kordonu” wykazał, że literalne bity φ miały prawie maksymalną złożoność blokową, natomiast słowo Fibonacciego miało minimalną złożoność Sturmian `k+1`. To sugerowało, że istotna jest **rekurencja**, nie cyfry gotowej stałej.

Klasyfikacja bitów: `CODEC_ONLY`.

### 4.3. Rekurencja Fibonacciego

W v0.6 proporcja graniczna pojawiła się z:

\[
r_{n+1}=1+\frac1{r_n}
\]

bez podania wartości granicznej. To był wcześniejszy czysty wynik. Jednocześnie dane szwu nie wybierały φ jako faktycznej skali — bliższe były współczynnikowi 4. Rozróżnienie jest ważne:

- φ jest niezmiennikiem minimalnej pamięci dwuetapowej;
- nie wynika z tego, że każda fizyczna warstwa skaluje się przez φ.

Klasyfikacja: `KEEP_AS_PROJECTIVE_INVARIANT`, `REJECT_AS_UNIVERSAL_SCALE_LAW`.

### 4.4. Czyste wyłonienie w v0.26A

Przeszukano wszystkie binarne macierze `2×2`, które są:

- nieujemne;
- prymitywne;
- unimodularne;
- nietrywialne;
- rozszerzające.

Najmniejsza klasa ma reprezentanta:

\[
F=
\begin{pmatrix}
0&1\\
1&1
\end{pmatrix}.
\]

Jej promień spektralny wynosi:

\[
1.618033988749895.
\]

Niezależny świadek z ilorazu kolejnych liczb Fibonacciego daje:

\[
1.618033988749894.
\]

Klasyfikacja: `KEEP`.

## 5. Oś `1/2` i RH

W starszym szkielecie stosowano:

\[
H=\frac12(I+K)
\]

oraz odbicie względem osi `1/2`. Algebraicznie jest to spójne, ale nie dowodzi, że oś krytyczna wyłoniła się z teorii liczb — środek został wybrany przez affine projector.

Klasyfikacja: `CONDITIONAL_REPRESENTATION`, nie `RH_GENESIS`.

W `v0.26A` oś RH nie jest wpisywana. Najpierw wyłaniają się:

- liczby naturalne;
- mnożenie;
- liczby pierwsze jako nieredukowalne;
- kody wykładników;
- charaktery fazowe;
- fold Eulera;
- odbicie theta/Poissona.

Dopiero wtedy można pytać o równanie funkcyjne i dodatniość. RH pozostaje otwartym warunkiem spektralnym, a nie definicją kompilatora.

## 6. Werdykt audytu

| Element | Werdykt |
|---|---|
| Genesis jako zewnętrzne `I` + wewnętrzny winding | `KEEP` |
| Water Genesis Stack | `KEEP_AS_STACK_PATTERN` |
| BBP/π jako źródło π | `REJECT_AS_SOURCE` |
| BBP/π jako adres lub kodek | `KEEP_OPTIONAL` |
| π z pierwszego powrotu minimalnego przepływu | `KEEP` |
| e z nieskończenie drobnego samoskładania | `KEEP` |
| φ wpisane przez `sqrt(5)` lub decimal fallback | `REJECT_AS_GENESIS` |
| φ z minimalnej pamięci projektowej | `KEEP` |
| φ jako uniwersalny współczynnik każdej warstwy | `REJECT` |
| oś `1/2` wpisana affine projectorem | `REJECT_AS_RH_DERIVATION` |
| formuła jawna / ślad jako prime–spectrum contract | `KEEP_AS_TARGET` |

Najważniejsza zmiana brzmi:

> Nie szukamy już jednej magicznej sekwencji zawierającej wszystkie prawa. Szukamy minimalnych relacji, których niezmienniki kompilują przepływ, domknięcie, pamięć i odbicie. Dopiero ich wspólna arytmetyczna realizacja może tworzyć warstwy.
