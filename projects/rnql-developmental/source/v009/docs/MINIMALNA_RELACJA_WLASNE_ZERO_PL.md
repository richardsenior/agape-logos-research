# Minimalna relacja, własne zero i rosnące wnętrze

## 1. Minimalna relacja

Najmniejszy obiekt bramki nie jest punktem. Jest przejściem:

\[
r:x\to y.
\]

Ma trzy nieredukowalne składniki:

\[
r^\circ=(\text{source},\text{target},\text{orientation}).
\]

To jest jego trwały rdzeń. Wszystko, co zostało doświadczone podczas kolejnych realizacji, trafia do append-only pamięci:

\[
\mathcal M_{n+1}(r)=\mathcal M_n(r)\cup\{o_{n+1}\}.
\]

## 2. Własne zero

Relacja nie wraca do jednego globalnego punktu. Jej ślad motoryczny może cały czas dryfować przez przestrzeń.

Potrzebuje więc lokalnej sekcji, w której można powiedzieć: „tu zmieniła się rola ruchu”. W v0.9 jest to miejsce maksymalnej energii lokalnego gestu, czyli przejście od narastania do opadania:

\[
J^- >0,
\qquad
J^+<0.
\]

To „zero” nie oznacza braku energii. Oznacza zero prądu zmiany energii pomiędzy dwiema orientacjami procesu.

Można je obrazowo widzieć jako środek decyzji:

```text
energia narasta  →  lokalne zero  →  energia opada
przyjmowanie     →  przełamanie   →  oddawanie
otwieranie       →  sekcja        →  domykanie
```

## 3. Jak relacja zaczyna widzieć więcej

Powierzchniowo jedna klasa ruchu ma ten sam signed curvature word. Jednak w różnych stanach świata prowadzi do innych przyszłości.

W świadku występują dwa efekty:

\[
(1,0,0)
\]

oraz:

\[
(1,1,0).
\]

Pierwszy wraca po 3 krokach. Drugi po 12. Jedna powierzchniowa relacja nie może więc pozostać jednym stanem predykcyjnym.

Rozszczepia swoje włókno:

\[
r\rightsquigarrow\{r_{3},r_{12}\}.
\]

Następnie atlas ujawnia, że wybór wariantu zależy od trzeciej współrzędnej:

\[
q_3\in\{0,1\}\Rightarrow r_3,
\]

\[
q_3\in\{2,3,4\}\Rightarrow r_{12}.
\]

To jest naturalny mechanizm powstawania „wewnętrznych generatorów” relacji: nie przez dowolne dopisywanie nowych symboli, lecz przez konieczność rozdzielenia przyszłości, których stary token nie potrafi już przewidywać jednolicie.

## 4. Trzy twarze

### Twarz topologiczna

Pokazuje signed curvature word, source, target i return.

### Twarz energetyczno-czasowa

Pokazuje czas trwania, local zero, margines i historię wykonania.

### Twarz przyczynowo-kontekstowa

Pokazuje, w jakim stanie otoczenia relacja realizuje efekt 3-krokowy, a w jakim 12-krokowy.

Pełna relacja jest zgodnością trzech twarzy, nie jedną z nich:

\[
r^*=(r_{\rm top},r_{\rm energy},r_{\rm causal},\mathcal M(r)).
\]

## 5. Czy to jest przyrodzone?

Bramka pokazuje, że autonomiczne rozszczepianie jest logicznie naturalne dla każdej reprezentacji predykcyjnej:

> jeżeli dwie realizacje jednego tokenu mają różne legalne przyszłości, token jest za gruby i musi zostać rozszczepiony albo rozszerzony o pamięć.

To jest własność formalizmu, nie jeszcze empiryczne prawo przyrody. Świat syntetyczny został zbudowany tak, aby taka różnica istniała. Realna przyrodzoność wymaga powtarzalnego wyniku na mierzonych sygnałach i niezależnych domenach.
