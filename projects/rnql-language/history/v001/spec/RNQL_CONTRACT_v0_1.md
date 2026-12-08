# Kontrakt normatywny `RELATIONAL_NATIVE_QUERY_LANGUAGE_v0.1`

## 1. Cel

Język ma kompilować różne zapisy powierzchniowe do jednego typowanego `QueryIR`, a następnie zwracać `PASS`, `ROUTE` lub `BLOCK` bez zgadywania brakujących relacji.

## 2. Trzy przestrzenie znaczenia liczby

Każde pytanie o liczbę musi jawnie rozróżniać:

1. `FORMAL_OPERATORS` — liczba pierwsza jest adresem zamrożonej, typowanej operacji;
2. `CORPUS_CODEBOOK` — liczba pierwsza jest kodem kompresyjnym słowa w konkretnym korpusie;
3. `FORMAL_COMPOSITION` — rozkład na pierwsze jest inwentarzem operatorów, ale znaczenie wymaga uporządkowanego i dobrze typowanego AST.

Nagie `Co znaczy 2?` ma `ROUTE`, gdy więcej niż jedna przestrzeń daje legalny odczyt.

## 3. Jedynka

`1` nie jest liczbą pierwszą. W tym modelu może występować jako `UNIT_ENVIRONMENT_ROOT`: neutralny root i tożsamość kompozycji.

## 4. Przydział pierwszych

Zbiór prymitywów jest zamrożonym wejściem naukowym. Przypisanie liczb pierwszych jest deterministyczne:

1. sortowanie po głębokości konstrukcyjnej, zależnościach i sygnaturze typu;
2. przypisanie kolejnych liczb pierwszych;
3. nazwy naturalne nie uczestniczą w kluczu sortowania.

Kontrakt nie twierdzi, że arytmetyczna liczba `2` z natury oznacza gradient. Twierdzi, że w wersjonowanym formalnym kodeksie pierwszemu nietrywialnemu operatorowi `C0→C1` przypisano `P2` w sposób kanoniczny względem zamrożonego rejestru.

## 5. Znaczenie liczb złożonych

Dla liczby

\[
n=\prod_p p^{v_p(n)}
\]

faktoryzacja określa przemienny inwentarz. Nie określa kolejności, nośnika ani runtime'u.

`P3 ∘ P2` i `P2 ∘ P3` mają ten sam inwentarz `2·3=6`, ale działają odpowiednio na `C0` i `C1`. Nagie `6` ma zatem `ROUTE`. Dopiero jawne:

```lisp
(AS (COMPOSE P3 P2))
(ON C0_NODE_STATE)
(UNDER GRADIENT_FLOW)
```

daje certyfikowaną semantykę stabilizacji.

Potęgi, takie jak `4=2²` lub `16=2⁴`, nie otrzymują automatycznie znaczenia. Wykładnik może oznaczać krotność, iterację, harmoniczną albo głębokość rafinacji. Brak typu daje `ROUTE`.

## 6. Tekst jako relacja

Każdy tekst otrzymuje równolegle:

- `prime_inventory` — przemienny ledger częstości słów;
- `ordered_prime_code` — nieprzemienną kolejność;
- `directed_adjacency` — lokalny graf relacji;
- `codebook_id` — commitment do korpusu i reguły przydziału.

Iloczyn pierwszych nie może zastąpić AST.

## 7. Indukcja z korpusu

Korpus może wyznaczyć:

- częstości;
- lewe i prawe konteksty;
- pary mostowe;
- rozkłady dokumentowe;
- stabilność profilu między częściami korpusu;
- rankingi kandydatów dla typowanej roli.

Korpus sam nie ustala orientacji latentnej osi. Bez zewnętrznego typu, interwencji albo świadka wynik nazywania osi ma `ROUTE`.

## 8. Odpowiedzialność

`PASS` wymaga jawnej sygnatury, legalnych portów i certyfikatu. `ROUTE` oznacza wiele legalnych odczytów lub brak kontekstu. `BLOCK` oznacza brak legalnego połączenia, sprzeczność typu albo brak obowiązkowego portu.

## 9. Granica kernela

Zamrożony `RELATIONAL_KERNEL_v0.1` nie zna polskich słów, SI ani częstotliwości korpusu. Otrzymuje wyłącznie kanoniczny `QueryIR`, dokładne liczby, typy, historię i ledger.
