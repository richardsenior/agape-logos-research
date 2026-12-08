# LOCAL_ZERO_FIBER_CONTRACT v0.9

## 1. Pytanie bramki

Czy learner, który nie otrzymuje wspólnego punktu spoczynku, pełnej mapy stanów, granic działań ani nazw wariantów, potrafi z nieprzerwanego, zaszumionego śladu własnego ruchu:

1. wyznaczyć lokalne pętle przez krzywiznę stycznej;
2. nadać każdej pętli własną sekcję zerową;
3. zbudować iloraz stanów z powrotów wewnątrz pętli;
4. autonomicznie rozszczepić jeden powierzchniowy typ relacji, jeżeli ma różne przyszłe returny;
5. odtworzyć brakujące komórki częściowego atlasu;
6. przewidzieć niewidziane przejścia bez użycia ich targetów?

## 2. Widoczne wejście

Każda próbka zawiera wyłącznie:

```text
tick
motor_position_2d
two_opaque_observer_views
source_id
```

Zakazane przed zamrożeniem modelu:

```text
action name
episode boundary
world coordinate
phase count
contextual variant
missing state list
observer equation
noise radius
holdout target
```

## 3. Lokalna sekcja zerowa

Dla dyskretnych przemieszczeń motorycznych `Δu_k` energia diagnostyczna wynosi:

\[
E_k=\|\Delta u_k\|_\infty^2.
\]

Lokalna sekcja zerowa relacji jest jedynym punktem wewnętrznym, dla którego:

\[
J^-_k=E_k-E_{k-1}>0,
\qquad
J^+_k=E_{k+1}-E_k<0.
\]

Margines:

\[
m_k=\min(J^-_k,-J^+_k)>0.
\]

To jest punkt referencyjny lokalnej ramy relacji. Nie jest zerem funkcji `ξ`, dowodem RH ani terminalną osią.

## 4. Segmentacja bez wspólnego spoczynku

Gest kończy się nie wtedy, gdy położenie wraca do wspólnego punktu, lecz gdy:

- lokalny kierunek stycznej wraca do kierunku początkowego;
- całkowity signed turning wynosi dokładnie `±8` w ośmiokierunkowym atlasie;
- wewnątrz odcinka istnieje jedna poprzeczna sekcja zerowa energii.

Przesunięcie całego śladu jest gauge'em. Odwrócenie czasu nie jest gauge'em.

## 5. Iloraz obserwatora

Odczyty wykonane podczas wnętrza jednej zamkniętej pętli dotyczą tego samego stanu świata. Z nich wyprowadzany jest maksymalny nuisance diameter `R`.

Dwie obserwacje mogą należeć do jednej klasy tylko wtedy, gdy ich odległość wieloperspektywiczna nie przekracza `R`.

Wymagany jest ścisły gap:

\[
R<D_{\rm change}.
\]

Brak gapu daje `ROUTE`.

## 6. Autonomiczne rozszczepienie włókna

Dla powierzchniowej klasy działania `a` budowana jest częściowa mapa stanów. Jeśli jej zamknięte orbity mają więcej niż jeden return period, jeden token powierzchniowy jest za gruby.

\[
\operatorname{Returns}(a)=\{n_1,n_2,\ldots\}.
\]

Jeżeli zbiór ma co najmniej dwa elementy, włókno zostaje rozdzielone na warianty przewidywania. Ukryte etykiety kontekstu nie mogą wejść do tej decyzji.

## 7. Częściowy atlas

Trzy pierwotne rodziny returnów definiują równania modularne. Atlas jest legalny tylko wtedy, gdy:

- równania mają zerową holonomię na wszystkich widocznych drogach;
- każdy widziany stan otrzymuje jedną współrzędną;
- różne klasy stanu nie zapadają się do jednej współrzędnej;
- niewidziane współrzędne pozostają jawnymi dziurami.

## 8. Observer chart

Dozwolona hierarchia jest zamrożona:

```text
order 0: stała
order 1: efekty pojedynczych osi
order 2: interakcje parami
```

Wybierany jest pierwszy rząd, który dokładnie domyka wszystkie centra treningowe. Model spoza hierarchii daje `ROUTE`.

## 9. Holdout

Przed odślepieniem zamrażane są:

- atlas kierunków;
- klasy gestów;
- iloraz stanów;
- rozszczepienie włókna;
- współrzędne atlasu;
- reguła kontekstu;
- observer chart;
- fingerprint modelu.

Holdout przechodzi tylko wtedy, gdy wszystkie nowe ślady segmentują się zamrożonym atlasem, wszystkie endpointy się dekodują, przejścia są przewidziane i brakujące centra są zgodne po jedynym dozwolonym gauge'u translacji współrzędnych.

## 10. Granica realnego sygnału

Syntetyczny `PASS` nie oznacza gotowości na sygnał mierzony. Claim realnego sygnału wymaga source-locked bajtów, niezależnego holdoutu, ground-truth lub jawnego testu predykcyjnego, baseline'ów oraz kontroli fazy i czasu.
