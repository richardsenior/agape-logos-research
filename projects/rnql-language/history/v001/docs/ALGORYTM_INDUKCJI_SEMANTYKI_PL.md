# Jak automatycznie uczyć relacje słów bez wymyślania znaczeń liczb

## 1. Dane

Wbudowany świadek zawiera dokładnie 10 000 znormalizowanych słów z wiadomości użytkownika w trzynastu rozmowach projektowych. Użyto tylko wiadomości użytkownika. Fragmenty zawierające cyfry dziesiętne zostały pominięte, aby bezpośrednie zapisy `2`, `3`, `6` nie podpowiadały mapy liczb do słów.

To nie jest reprezentatywny korpus polszczyzny. Jest to source-locked próbka języka projektu.

## 2. Graf relacji tekstu

Dla zdania

```text
A B C
```

powstają skierowane krawędzie:

```text
A → B
B → C
```

Dla każdego słowa `w` przechowujemy:

\[
R(w)=
(L_w,R_w,B_w,D_w),
\]

gdzie:

- `Lw` — licznik lewych sąsiadów;
- `Rw` — licznik prawych sąsiadów;
- `Bw` — pary `(lewy,prawy)`, między którymi wystąpiło słowo;
- `Dw` — dokumenty i części korpusu, w których profil wraca.

Nie powstaje jeden wektor bez historii. Powstaje wersjonowany relacyjny token słowa.

## 3. Trzy automatyczne profile

### Kierunkowość

\[
D(w)=
\frac{\sum_c |L_w(c)-R_w(c)|}
{\sum_c L_w(c)+R_w(c)}.
\]

Wysoka wartość mówi, że słowo zajmuje asymetryczną rolę. Nie mówi jeszcze, że jest gradientem fizycznym.

### Pośredniczenie

Liczona jest liczba różnych par, które słowo rozdziela, oraz równowaga lewych i prawych kontekstów. To profil kandydatów na łączniki, granice i relacje „pomiędzy”.

### Trwałość

Porównujemy skierowane konteksty w części treningowej i holdout. Profil trwały wraca w różnych rozmowach, zamiast istnieć wyłącznie w jednym fragmencie.

Wszystkie miary są dokładnymi ułamkami z liczników. Nie ma embeddingu wytrenowanego na targetach ani progu akceptacji.

## 4. Dlaczego wynik pozostaje `ROUTE`

Nawet idealny rozkład kontekstów nie nadaje latentnej osi absolutnej nazwy. Można przestawić etykiety dwóch osi albo odwrócić ich znak bez zmiany jakości rekonstrukcji korpusu. To jest gauge semantyczny.

Dlatego działają dwa etapy:

```text
korpus → bezimienny profil relacji
operator matematyczny / eksperyment → orientacja i typ
```

Dopiero ich zgodność pozwala proponować aliasy.

## 5. Co wynikło z realnych 10 000 słów

Kod częstościowy rozpoczął się następująco:

```text
2  → to
3  → i
5  → w
7  → się
11 → jest
13 → że
17 → z
19 → na
```

To jest poprawny kod kompresji badanego korpusu. Nie jest ontologią liczb.

Słowa interesujące dla hipotezy wystąpiły:

```text
gradient      2 razy
pomiędzy     23 razy
stabilność    3 razy
równowaga     2 razy
różnica       1 raz
```

Proste rankingi relacyjne były zdominowane przez słowa funkcyjne. To rozstrzyga, że 10 000 słów tego korpusu i sama lokalna adjacencja nie odzyskują niezależnie mapy `2=gradient`.

## 6. Co jest automatyczne już teraz

Automatyczne są:

1. normalizacja tekstu;
2. budowa skierowanego grafu relacji;
3. rozkład słów na profile kontekstowe;
4. częstotliwościowy codebook pierwszych;
5. prime ledger zdania;
6. uporządkowany kod zdania;
7. rankingi kandydatów dla formalnej roli;
8. wszystkie znaczenia liczb złożonych wynikające z typowanych kompozycji i certyfikatów runtime'u.

Nieautomatyczny pozostaje wybór pierwotnego zestawu typowanych operacji. To jest obecnie właściwe miejsce dla matematyki, fizyki i eksperymentu, a nie dla samej statystyki tekstu.

## 7. Jak rozszerzyć dane

Następna wersja powinna użyć pełnego polskiego treebanku zależnościowego. Wtedy krawędzie nie będą jedynie sąsiedztwem słów, lecz relacjami typu:

```text
podmiot → orzeczenie
orzeczenie → dopełnienie
modyfikator → głowa
przyimek → argument
```

Model nadal powinien przechowywać source lock, podział dokumentowy oraz testy bez aliasów docelowych.
