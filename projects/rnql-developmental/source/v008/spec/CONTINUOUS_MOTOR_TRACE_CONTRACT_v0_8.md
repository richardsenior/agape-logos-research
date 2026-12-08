# CONTINUOUS_MOTOR_TRACE_CONTRACT_v0.8

## 1. Wejście

Normatywne wejście zawiera wyłącznie próbki:

\[
(t,u_t,O_t^{(0)},O_t^{(1)},\text{source}).
\]

Nie może zawierać `action_id`, nazwy gestu, stanu świata, liczby generatorów ani targetu komutatorów.

## 2. Segmentacja

Punkt spoczynku jest jedynym globalnie najczęstszym punktem śladu ruchu. Epizod jest maksymalnym niepustym odejściem od punktu spoczynku i powrotem do niego.

Brak jednoznacznego punktu spoczynku daje `ROUTE`.

## 3. Sygnatura gestu

Sygnatura jest uporządkowanym słowem stycznych po:

- usunięciu translacji;
- usunięciu powtórzeń próbek;
- normalizacji długości kroku przez NWD;
- kompresji kolejnych równoległych stycznych.

Kolejność i orientacja pozostają semantyczne.

## 4. Tożsamość świata

Dla każdej indukowanej klasy gestu buduje się przedział ruchu odczytu. Dokładnie jedna najniższa składowa przedziałów, oddzielona ścisłą luką od reszty, może otrzymać rolę `IDENTITY`.

## 5. Iloraz obserwatora

Promień włókna stanu pochodzi wyłącznie z klasy `IDENTITY`. Stan jest klasą odczytów zgodnych w tym promieniu. Odczyt pasujący do więcej niż jednego włókna daje `ROUTE`.

## 6. Algebra ruchu

Odwrócenie uporządkowanego śladu musi indukować odwrotną permutację świata. W tej bramce wymagane są dwie nieidentyczne rodziny gest–odwrotność.

## 7. Generatory wewnętrzne

Dla dwóch wybranych generatorów:

\[
P_5=[P_2,P_3],
\qquad
P_7=[P_2,P_5].
\]

`PASS` wymaga:

\[
P_5\neq1,
\quad
P_7\neq1,
\]

\[
[P_3,P_5]=1,
\quad
[P_2,P_7]=[P_3,P_7]=1,
\]

oraz jednej postaci normalnej pokrywającej cały iloraz stanu.

## 8. Adresy pierwsze

`2,3,5,7` są adresami kolejnych ról odkrycia. Żadna predykcja nie może zależeć od różnicy `7-5` ani od własności bliźniaczości. Globalny relabeling codebooku musi zachować token strukturalny.

## 9. Holdout

Model jest zamrażany przed odczytem ukrytych nazw i końców słów holdoutu. Holdout używa nowych przeskalowań czasowych oraz słów złożonych, w tym komutatorów.

## 10. Statusy

- `PASS`: wszystkie wymagane mapy są jednoznaczne i certyfikowane;
- `ROUTE`: pozostaje więcej niż jedna legalna interpretacja;
- `BLOCK`: dane przeczą wymaganej strukturze albo łamią typowanie/readback.
